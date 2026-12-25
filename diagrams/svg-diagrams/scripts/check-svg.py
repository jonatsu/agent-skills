#!/usr/bin/env python3
"""Check hand-laid SVG diagrams, or render one to a PNG at actual size for a visual review.

    check-svg.py check PATH...                       report problems in each SVG; exit 1 when any is found
    check-svg.py preview [options] SVG PNG           render SVG at its own width and height into PNG

A PATH is a `.svg` file or a folder searched recursively for `.svg` files. `check` holds each file to a static,
self-contained subset of SVG. It reports markup that does not parse; a root whose `width` and `height` are missing,
not positive, or different from its `viewBox`; a broken accessible-figure contract (`role="img"`, `aria-labelledby`
naming a `<title>` that comes first and a `<desc>`); duplicate IDs; and anything that loads, runs, or animates: a
script, an event attribute, a `foreignObject`, an animation element, `xml:base`, a DTD or entity declaration, a
processing instruction such as a stylesheet link, a CSS `@import`, `@font-face`, or escape, and a reference that is
neither a fragment (`#id`) nor a PNG, JPEG, GIF, or WebP `data:` image. Comments are ignored.

`preview` checks the SVG first, then renders the bytes it checked as an image inside a generated page, so the browser
loads nothing external and runs no script, exactly as a document that links the SVG. It runs the browser given with
`--browser`, else the `SVG_PREVIEW_BROWSER` environment variable, else the first of firefox, chromium,
chromium-browser, google-chrome, and google-chrome-stable on the path. `--engine` says whether that browser takes
Firefox or Chromium options; by default a command whose file name contains "firefox" is Firefox. The preview fails
unless the browser exits 0 and writes a complete PNG of the SVG's size, ceiling a fractional size to whole pixels.
The PNG is replaced atomically, never through a symbolic link. Uses only the Python standard library.

Exit status: 0 when every SVG passes or the preview was written, 1 when an SVG has a problem, 2 on a usage error or
when no browser can produce the preview.
"""

from __future__ import annotations

import argparse
import base64
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zlib
from dataclasses import dataclass
from pathlib import Path

SVG_NAMESPACE = "http://www.w3.org/2000/svg"
XLINK_HREF = "{http://www.w3.org/1999/xlink}href"
XML_BASE = "{http://www.w3.org/XML/1998/namespace}base"
SVG_SUFFIX = ".svg"
BROWSER_VARIABLE = "SVG_PREVIEW_BROWSER"
BROWSER_CANDIDATES = ("firefox", "chromium", "chromium-browser", "google-chrome", "google-chrome-stable")
ENGINES = ("firefox", "chromium")
DEFAULT_TIMEOUT_SECONDS = 120
FORBIDDEN_ELEMENTS = ("script", "foreignObject", "animate", "animateMotion", "animateTransform", "set", "discard")
COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
DECLARATION = re.compile(r"<!(DOCTYPE|ENTITY)", re.IGNORECASE)
PROCESSING_INSTRUCTION = re.compile(r"<\?(?!xml[\s?])", re.IGNORECASE)
CSS_URL = re.compile(r"url\(\s*(['\"]?)(.*?)\1\s*\)", re.IGNORECASE)
CSS_IMAGE_FUNCTION = re.compile(r"(?:image-set|image)\(([^()]*(?:\([^()]*\)[^()]*)*)\)", re.IGNORECASE)
CSS_STRING = re.compile(r"(['\"])(.*?)\1")
CSS_IMAGE_DESCRIPTOR = re.compile(r"[0-9.]+(?:x|dppx|dpi|dpcm)\b|type\([^)]*\)|\b(?:ltr|rtl)\b", re.IGNORECASE)
CSS_FORBIDDEN = (("@import", "uses @import"), ("@font-face", "uses @font-face"), ("\\", "uses a CSS escape"))
RASTER_DATA_URI = re.compile(r"^data:image/(png|jpeg|gif|webp)[;,]", re.IGNORECASE)
NUMBER_PATTERN = r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?"
NUMBER = re.compile(rf"^\s*({NUMBER_PATTERN})\s*(px)?\s*$")
# The SVG viewBox grammar: four numbers without units, each pair separated by whitespace, one comma, or both.
VIEW_BOX_SPACE = r"[ \t\n\r]"
VIEW_BOX_SEPARATOR = rf"(?:{VIEW_BOX_SPACE}*,{VIEW_BOX_SPACE}*|{VIEW_BOX_SPACE}+)"
VIEW_BOX = re.compile(
    VIEW_BOX_SPACE + "*" + VIEW_BOX_SEPARATOR.join(f"({NUMBER_PATTERN})" for _ in range(4)) + VIEW_BOX_SPACE + "*"
)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PNG_CHUNK_OVERHEAD = 12
EXIT_OK = 0
EXIT_DIAGRAM_PROBLEM = 1
EXIT_USAGE = 2
PAGE = (
    '<!doctype html><html><head><meta charset="utf-8"><style>html, body {{ margin: 0; padding: 0; overflow: hidden; }}'
    " img {{ display: block; }}</style></head><body>"
    '<img alt="" width="{width}" height="{height}" src="data:image/svg+xml;base64,{data}"></body></html>'
)


class UsageError(Exception):
    """The command line or the environment cannot support a run."""


class DiagramProblem(Exception):
    """The SVG itself fails the check, so no preview is made."""

    problems: list[str]

    def __init__(self, problems: list[str]) -> None:
        super().__init__("\n".join(problems))
        self.problems = problems


@dataclass(frozen=True)
class CanvasSize:
    """The pixel size an SVG declares on its root."""

    width: int
    height: int


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def is_self_contained_reference(value: str) -> bool:
    reference = value.strip()
    return reference.startswith("#") or RASTER_DATA_URI.match(reference) is not None


def parse_number(value: str | None) -> float | None:
    if value is None:
        return None
    match = NUMBER.match(value)
    if not match:
        return None
    number = float(match.group(1))
    return number if math.isfinite(number) else None


def parse_view_box(value: str) -> list[float] | None:
    """Return the four numbers of a viewBox, or None when it breaks the grammar or holds a non-finite number."""
    match = VIEW_BOX.fullmatch(value)
    if not match:
        return None
    numbers = [float(group) for group in match.groups()]
    return numbers if all(math.isfinite(number) for number in numbers) else None


def check_root_size(root: ET.Element) -> list[str]:
    view_box = root.get("viewBox")
    if view_box is None:
        return ["the root has no viewBox"]
    numbers = parse_view_box(view_box)
    if numbers is None:
        return [f"the viewBox {view_box!r} is not four finite numbers separated by whitespace or a comma"]
    problems: list[str] = []
    for attribute, expected in (("width", numbers[2]), ("height", numbers[3])):
        length = parse_number(root.get(attribute))
        if expected <= 0:
            problems.append(f"the viewBox {attribute} is not positive")
        elif length is None:
            problems.append(f"the root has no {attribute} in pixels")
        elif length != expected:
            problems.append(f"the root {attribute} {length:g} differs from the viewBox {attribute} {expected:g}")
    return problems


def check_accessible_figure(root: ET.Element) -> list[str]:
    problems: list[str] = []
    if root.get("role") != "img":
        problems.append('the root lacks role="img"')
    children = list(root)
    if not children or local_name(children[0].tag) != "title":
        problems.append("<title> is not the first child of <svg>")
    labelled_by = (root.get("aria-labelledby") or "").split()
    for wanted in ("title", "desc"):
        element = next((child for child in children if local_name(child.tag) == wanted), None)
        if element is None:
            problems.append(f"the root has no <{wanted}> child")
            continue
        if not (element.text or "").strip():
            problems.append(f"<{wanted}> is empty")
        element_id = element.get("id")
        if not element_id or element_id not in labelled_by:
            problems.append(f"aria-labelledby does not name the <{wanted}> by its id")
    return problems


def check_css(text: str, where: str) -> list[str]:
    problems: list[str] = []
    lowered = text.lower()
    for token, message in CSS_FORBIDDEN:
        if token in lowered:
            problems.append(f"{where} {message}")
    targets = [match.group(2) for match in CSS_URL.finditer(text)]
    for function in CSS_IMAGE_FUNCTION.finditer(text):
        arguments = CSS_IMAGE_DESCRIPTOR.sub("", function.group(1))
        targets.extend(match.group(2) for match in CSS_STRING.finditer(arguments))
        leftover = CSS_IMAGE_DESCRIPTOR.sub("", CSS_STRING.sub("", CSS_URL.sub("", arguments)))
        unquoted = leftover.strip(" ,\t\n")
        if unquoted:
            problems.append(f"{where} references the unquoted image {unquoted!r} outside the file")
    for target in targets:
        if target and not is_self_contained_reference(target):
            problems.append(f"{where} references {target!r} outside the file")
    return problems


def check_elements(root: ET.Element) -> list[str]:
    problems: list[str] = []
    seen_ids: set[str] = set()
    for element in root.iter():
        name = local_name(element.tag)
        if name in FORBIDDEN_ELEMENTS:
            problems.append(f"contains a <{name}> element")
        if name == "style" and element.text:
            problems.extend(check_css(element.text, "a <style> block"))
        for attribute, value in element.attrib.items():
            attribute_name = local_name(attribute)
            if attribute == XML_BASE:
                problems.append(f"<{name}> sets xml:base")
            elif attribute_name.lower().startswith("on"):
                problems.append(f"<{name}> has the event attribute {attribute_name}")
            elif attribute == XLINK_HREF or attribute_name == "href":
                if not is_self_contained_reference(value):
                    problems.append(f"<{name}> references {value!r} outside the file")
            elif attribute_name == "style" or "(" in value:
                problems.extend(check_css(value, f"<{name}> {attribute_name}"))
        element_id = element.get("id")
        if element_id is not None:
            if element_id in seen_ids:
                problems.append(f"the id {element_id!r} appears more than once")
            seen_ids.add(element_id)
    return problems


def problems_in_text(text: str) -> list[str]:
    markup = COMMENT.sub("", text)
    if DECLARATION.search(markup):
        return ["declares a DTD or an entity"]
    if PROCESSING_INSTRUCTION.search(markup):
        return ["contains a processing instruction, such as a stylesheet link"]
    try:
        root = ET.fromstring(text)
    except ET.ParseError as error:
        return [f"does not parse: {error}"]
    if root.tag != f"{{{SVG_NAMESPACE}}}svg":
        return [f"the root element is {root.tag!r}, not an <svg> in the SVG namespace"]
    return check_root_size(root) + check_accessible_figure(root) + check_elements(root)


def read_svg(path: Path) -> tuple[bytes, list[str]]:
    try:
        data = path.read_bytes()
    except OSError as error:
        return b"", [f"cannot be read: {error}"]
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as error:
        return data, [f"is not UTF-8: {error}"]
    return data, problems_in_text(text)


def collect_svgs(paths: list[str]) -> list[Path]:
    found: list[Path] = []
    for raw in paths:
        path = Path(raw)
        if path.is_dir():
            found.extend(sorted(p for p in path.rglob(f"*{SVG_SUFFIX}") if p.is_file()))
        elif path.is_file():
            found.append(path)
        else:
            raise UsageError(f"{raw}: no such file or folder")
    if not found:
        raise UsageError("no .svg files found under the given paths")
    return found


def run_check(paths: list[str]) -> int:
    files = collect_svgs(paths)
    problem_count = 0
    for path in files:
        for problem in read_svg(path)[1]:
            print(f"{path}: {problem}")
            problem_count += 1
    print(f"{len(files)} checked, {problem_count} problems", file=sys.stderr)
    return EXIT_DIAGRAM_PROBLEM if problem_count else EXIT_OK


def checked_snapshot(path: Path) -> tuple[bytes, CanvasSize]:
    data, problems = read_svg(path)
    if problems:
        raise DiagramProblem([f"{path}: {problem}" for problem in problems])
    root = ET.fromstring(data.decode("utf-8"))
    width = parse_number(root.get("width"))
    height = parse_number(root.get("height"))
    assert width is not None and height is not None, "checked by read_svg"
    return data, CanvasSize(math.ceil(width), math.ceil(height))


def find_browser(requested: str | None) -> str:
    name = requested or os.environ.get(BROWSER_VARIABLE)
    candidates = (name,) if name else BROWSER_CANDIDATES
    for candidate in candidates:
        resolved = shutil.which(candidate)
        if resolved:
            return resolved
    if name:
        raise UsageError(f"browser {name!r} not found")
    raise UsageError(
        "no browser found: install Firefox or a Chromium-family browser, "
        + f"or name one with --browser or {BROWSER_VARIABLE}"
    )


def browser_engine(browser: str, requested: str | None) -> str:
    if requested:
        return requested
    return "firefox" if "firefox" in Path(browser).name.lower() else "chromium"


def browser_command(browser: str, engine: str, profile: Path, size: CanvasSize, page: Path, png: Path) -> list[str]:
    url = page.resolve().as_uri()
    window = f"{size.width},{size.height}"
    if engine == "firefox":
        return [
            browser, "--headless", "--no-remote", "--profile", str(profile),
            "--screenshot", str(png), f"--window-size={window}", url,
        ]  # fmt: skip
    return [
        browser, "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={profile}",
        f"--window-size={window}", f"--screenshot={png}", url,
    ]  # fmt: skip


def png_size(data: bytes) -> CanvasSize | None:
    """Return the size of a complete PNG whose chunks all pass their CRC, or None."""
    if not data.startswith(PNG_SIGNATURE):
        return None
    position = len(PNG_SIGNATURE)
    size: CanvasSize | None = None
    seen_data = False
    while position + PNG_CHUNK_OVERHEAD <= len(data):
        (length,) = struct.unpack(">I", data[position : position + 4])
        kind = data[position + 4 : position + 8]
        body = data[position + 8 : position + 8 + length]
        crc_bytes = data[position + 8 + length : position + 12 + length]
        if len(body) != length or len(crc_bytes) != 4:
            return None
        if struct.unpack(">I", crc_bytes)[0] != zlib.crc32(kind + body):
            return None
        if size is None:
            if kind != b"IHDR" or length < 8:
                return None
            size = CanvasSize(*struct.unpack(">II", body[:8]))
        seen_data = seen_data or kind == b"IDAT"
        if kind == b"IEND":
            return size if seen_data else None
        position += PNG_CHUNK_OVERHEAD + length
    return None


def publish(data: bytes, target: Path) -> None:
    descriptor, staged_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent)
    staged = Path(staged_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
        os.replace(staged, target)
    except OSError:
        staged.unlink(missing_ok=True)
        raise


def run_preview(arguments: argparse.Namespace) -> int:
    svg = Path(arguments.svg)
    png = Path(arguments.png)
    if not svg.is_file():
        raise UsageError(f"{arguments.svg}: no such file")
    try:
        png.parent.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        raise UsageError(f"{png.parent}: cannot create the folder for the preview: {error.strerror}") from error
    if png.is_symlink():
        raise UsageError(f"{arguments.png}: refusing to replace a symbolic link")
    data, size = checked_snapshot(svg)
    browser = find_browser(arguments.browser)
    engine = browser_engine(browser, arguments.engine)
    timeout = arguments.timeout
    with tempfile.TemporaryDirectory(prefix="svg-preview-") as scratch:
        scratch_path = Path(scratch)
        profile = scratch_path / "profile"
        profile.mkdir()
        page = scratch_path / "preview.html"
        encoded = base64.b64encode(data).decode("ascii")
        page.write_text(PAGE.format(width=size.width, height=size.height, data=encoded), encoding="utf-8")
        output = scratch_path / "preview.png"
        command = browser_command(browser, engine, profile, size, page, output)
        try:
            result = subprocess.run(
                command, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout, check=False
            )
        except subprocess.TimeoutExpired as error:
            raise UsageError(f"{browser} did not finish within {timeout} seconds") from error
        except OSError as error:
            raise UsageError(f"cannot run {browser}: {error}") from error
        detail = (result.stderr or result.stdout).strip()[-500:]
        if result.returncode != 0:
            raise UsageError(f"{browser} exited {result.returncode}: {detail}")
        if not output.is_file():
            raise UsageError(f"{browser} wrote no image: {detail}")
        try:
            image = output.read_bytes()
        except OSError as error:
            raise UsageError(f"cannot read the image {browser} wrote: {error}") from error
        actual = png_size(image)
        if actual is None:
            raise UsageError(f"{browser} wrote an incomplete or invalid PNG")
        if actual != size:
            raise UsageError(
                f"{browser} wrote an image of {actual.width}x{actual.height}, expected {size.width}x{size.height}"
            )
        try:
            publish(image, png)
        except OSError as error:
            raise UsageError(f"cannot write {png}: {error}") from error
    print(f"{png}: {size.width}x{size.height} preview of {svg}", file=sys.stderr)
    return EXIT_OK


def parse_arguments(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n", 1)[0])
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="report problems in each SVG")
    _ = check.add_argument("paths", nargs="+", metavar="PATH")
    preview = commands.add_parser("preview", help="render one SVG to a PNG at actual size")
    _ = preview.add_argument("svg", metavar="SVG")
    _ = preview.add_argument("png", metavar="PNG")
    _ = preview.add_argument("--browser", help=f"browser command; default ${BROWSER_VARIABLE} or the first found")
    _ = preview.add_argument("--engine", choices=ENGINES, help="the options the browser takes; default by its name")
    _ = preview.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SECONDS, help="seconds to wait for it")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    arguments = parse_arguments(sys.argv[1:] if argv is None else argv)
    try:
        if arguments.command == "check":
            return run_check(arguments.paths)
        return run_preview(arguments)
    except DiagramProblem as problem:
        for line in problem.problems:
            print(line)
        return EXIT_DIAGRAM_PROBLEM
    except UsageError as error:
        print(f"check-svg: {error}", file=sys.stderr)
        return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
