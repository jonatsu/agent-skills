#!/usr/bin/env python3
"""Check hand-laid SVG diagrams, or render one to a PNG at actual size for a visual review.

    check-svg.py check PATH...                       report problems in each SVG; exit 1 when any is found
    check-svg.py preview [options] SVG PNG           render SVG at its own width and height into PNG

A PATH is a `.svg` file or a folder searched recursively for `.svg` files. `check` holds each file to a static,
self-contained subset of SVG. It reports markup that does not parse; a root whose `width` and `height` are missing,
not positive, or different from its `viewBox`; a broken accessible-figure contract (`role="img"`, `aria-labelledby`
naming a `<title>` that comes first and a `<desc>`, both in the SVG namespace); duplicate IDs; and anything that
loads, runs, or animates: a script, an event attribute, a `foreignObject`, an animation element, a CSS animation or
transition (`@keyframes`, `@starting-style`, and `animation` or `transition` properties), `xml:base`, a DTD or entity
declaration, a processing instruction such as a stylesheet link, a CSS `@import`, `@font-face`, or escape, and a
reference that is neither a fragment (`#id`) nor a PNG, JPEG, GIF, or WebP `data:` image. Comments are ignored.

`preview` checks the SVG first, then renders the bytes it checked as an image inside a generated page, so the browser
loads nothing external and runs no script, exactly as a document that links the SVG. It runs the browser given with
`--browser`, else the `SVG_PREVIEW_BROWSER` environment variable, else the first of firefox, chromium,
chromium-browser, google-chrome, and google-chrome-stable on the path. `--engine` says whether that browser takes
Firefox or Chromium options; by default a command whose file name contains "firefox" is Firefox. The preview fails
unless the browser exits 0 and writes a nonblank PNG of the SVG's size, ceiling a fractional size to whole pixels.
The output path must end in `.png` and name a different file than the SVG; the command refuses any other before it
creates a folder or starts a browser. It also refuses, before it starts a browser, a canvas whose 8-bit RGBA screenshot
would decode to more than 64 MiB. Whatever its format, the browser's PNG must have whole structure and scanline data.
The blank check reads non-interlaced, 8-bit RGB or RGBA screenshots; for any other valid PNG or a 1x1 canvas it prints a
warning to stderr and publishes the PNG without that one judgment. The PNG is replaced atomically, never through a
symbolic link. Uses only the Python standard library.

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
PNG_SUFFIX = ".png"
BROWSER_VARIABLE = "SVG_PREVIEW_BROWSER"
BROWSER_CANDIDATES = ("firefox", "chromium", "chromium-browser", "google-chrome", "google-chrome-stable")
ENGINES = ("firefox", "chromium")
DEFAULT_TIMEOUT_SECONDS = 120
MAX_PREVIEW_MIB = 64
MAX_PREVIEW_BYTES = MAX_PREVIEW_MIB * 1024 * 1024
ANIMATION_AT_RULE = re.compile(r"^@(-[a-z]+-)?keyframes$|^@starting-style$")
# `animation` and `transition` with any vendor prefix and any longhand suffix, as a CSS property name.
ANIMATION_PROPERTY = re.compile(r"^(-[a-z]+-)?(animation|transition)(-[a-z-]+)?$")
FORBIDDEN_ELEMENTS = ("script", "foreignObject", "animate", "animateMotion", "animateTransform", "set", "discard")
COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
DECLARATION = re.compile(r"<!(DOCTYPE|ENTITY)", re.IGNORECASE)
PROCESSING_INSTRUCTION = re.compile(r"<\?(?!xml[\s?])", re.IGNORECASE)
CSS_SPACE_CHARACTERS = " \t\r\n\f"
# A raw newline ends a CSS string, so an unterminated string cannot swallow the declarations after it.
CSS_STRING_PATTERN = r"""\"(?:\\.|[^"\\\n\r\f])*\"|'(?:\\.|[^'\\\n\r\f])*'"""
CSS_STRING = re.compile(CSS_STRING_PATTERN, re.DOTALL)
CSS_TOKEN = re.compile(
    r"""(?P<comment>/\*.*?(?:\*/|\Z))|(?P<space>[ \t\r\n\f]+)|"""
    rf"""(?P<string>{CSS_STRING_PATTERN})|"""
    r"""(?P<density>(?:\d+(?:\.\d*)?|\.\d+)(?:dppx|dpcm|dpi|x)(?![\w-]))|"""
    r"""(?P<name>@?[-_a-z\x80-\U0010ffff][\w-]*)|(?P<symbol>.)""",
    re.IGNORECASE | re.DOTALL,
)
CSS_IMAGE_FUNCTIONS = {"image", "image-set", "-webkit-image-set", "src"}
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
# The colour types the PNG specification defines, with the bit depths each allows and the channels the blank check reads.
PNG_COLOUR_NAMES = {0: "grayscale", 2: "RGB", 3: "palette", 4: "grayscale with alpha", 6: "RGBA"}
PNG_COLOUR_DEPTHS = {0: (1, 2, 4, 8, 16), 2: (8, 16), 3: (1, 2, 4, 8), 4: (8, 16), 6: (8, 16)}
PNG_READABLE_CHANNELS = {2: 3, 6: 4}
PNG_CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
# Adam7 passes as (first column, first row, column step, row step).
PNG_ADAM7_PASSES = ((0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2))
# The largest filter type byte a scanline may start with: None, Sub, Up, Average, and Paeth are 0 through 4.
PNG_MAX_FILTER_TYPE = 4
# A browser screenshot is 8-bit RGBA at most, so a canvas is sized by that many bytes per pixel plus a filter byte per row.
PREVIEW_BYTES_PER_PIXEL = 4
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
    # A <title> or <desc> in another namespace is not the SVG accessibility metadata, so it does not count.
    if not children or children[0].tag != f"{{{SVG_NAMESPACE}}}title":
        problems.append("<title> is not the first child of <svg>")
    labelled_by = (root.get("aria-labelledby") or "").split()
    for wanted in ("title", "desc"):
        element = next((child for child in children if child.tag == f"{{{SVG_NAMESPACE}}}{wanted}"), None)
        if element is None:
            problems.append(f"the root has no <{wanted}> child")
            continue
        if not (element.text or "").strip():
            problems.append(f"<{wanted}> is empty")
        element_id = element.get("id")
        if not element_id or element_id not in labelled_by:
            problems.append(f"aria-labelledby does not name the <{wanted}> by its id")
    return problems


def skip_css_space(text: str, position: int) -> int:
    while position < len(text) and text[position] in CSS_SPACE_CHARACTERS:
        position += 1
    return position


def read_css_url(text: str, start: int) -> tuple[str, str, int] | None:
    """Read what follows `url(` from `start` the way CSS does, as raw text rather than as tokens.

    Return the text between the parentheses, the target it names, and the position after the closing parenthesis.
    A quoted target must be one complete string; an unquoted one runs to the first `)`, and a `/*` inside it is
    not a comment. Return None when the URL does not close.
    """
    position = skip_css_space(text, start)
    if text[position : position + 1] in {"'", '"'}:
        string = CSS_STRING.match(text, position)
        if string is None:
            return None
        closing = skip_css_space(text, string.end())
        if text[closing : closing + 1] != ")":
            return None
        return text[start:closing], string.group()[1:-1], closing + 1
    closing = text.find(")", position)
    if closing == -1:
        return None
    target = text[position:closing].rstrip(CSS_SPACE_CHARACTERS)
    return target, target, closing + 1


def next_css_character(text: str, position: int) -> str:
    """Return the next character at or after `position` that is neither CSS whitespace nor inside a comment."""
    while position < len(text):
        position = skip_css_space(text, position)
        if not text.startswith("/*", position):
            break
        end = text.find("*/", position + 2)
        position = len(text) if end == -1 else end + 2
    return text[position : position + 1]


def check_css(text: str, where: str) -> list[str]:
    problems: list[str] = []
    position = 0
    functions: list[str] = []
    unquoted: list[str] = []
    previous = ""  # the last token that was neither a comment nor whitespace

    def check_target(target: str) -> None:
        if target and not is_self_contained_reference(target):
            problems.append(f"{where} references {target!r} outside the file")

    def report_unquoted() -> None:
        if unquoted:
            target = "".join(unquoted)
            problems.append(f"{where} references the unquoted image {target!r} outside the file")
            unquoted.clear()

    while position < len(text):
        token = CSS_TOKEN.match(text, position)
        assert token is not None, "the symbol alternative matches any character"
        position = token.end()
        kind = token.lastgroup
        value = token.group()
        name = value.lower()
        starts_function = kind == "name" and text[token.end() : token.end() + 1] == "("
        image_argument = bool(functions and functions[-1] in CSS_IMAGE_FUNCTIONS)
        if kind != "comment" and "\\" in value:
            problems.append(f"{where} uses a CSS escape")
        if (
            image_argument
            and not starts_function
            and kind not in {"comment", "space", "string", "density"}
            and name not in {",", "(", ")", "ltr", "rtl"}
        ):
            unquoted.append(value)
            continue
        report_unquoted()
        if kind in {"comment", "space"}:
            continue
        if kind == "name" and name in {"@import", "@font-face"}:
            problems.append(f"{where} uses {name}")
        if kind == "name" and ANIMATION_AT_RULE.match(name):
            problems.append(f"{where} uses {name}, which animates")
        # A property name is followed by a colon; a class, an id, or a pseudo-class named alike is a selector.
        if (
            kind == "name"
            and ANIMATION_PROPERTY.match(name)
            and previous not in {".", "#", ":"}
            and next_css_character(text, position) == ":"
        ):
            problems.append(f"{where} sets {name}, which animates")
        previous = name
        if starts_function:
            position += 1  # the opening parenthesis
            if image_argument and name not in CSS_IMAGE_FUNCTIONS | {"type", "url"}:
                problems.append(f"{where} uses unsupported {name}() inside a CSS image reference")
            if name == "url":
                url = read_css_url(text, position)
                if url is None:
                    problems.append(f"{where} has an unterminated CSS URL")
                    position = len(text)
                else:
                    inside, target, position = url
                    if "\\" in inside:
                        problems.append(f"{where} uses a CSS escape")
                    check_target(target)
            else:
                functions.append(name)
        elif kind == "symbol" and value == "(":
            functions.append("")
        elif kind == "symbol" and value == ")":
            if functions:
                functions.pop()
        elif image_argument and kind == "string":
            check_target(value[1:-1])
    report_unquoted()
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


def check_canvas_fits(size: CanvasSize) -> None:
    """Refuse a canvas whose screenshot could not be decoded within MAX_PREVIEW_BYTES.

    Each screenshot row takes a filter byte and at most PREVIEW_BYTES_PER_PIXEL bytes per pixel, so one bound on
    their total also bounds the width, the height, and the pixel count.
    """
    if size.height * (1 + size.width * PREVIEW_BYTES_PER_PIXEL) > MAX_PREVIEW_BYTES:
        raise UsageError(
            f"the {size.width}x{size.height} canvas is too large to preview: "
            + f"decoding its screenshot would exceed the {MAX_PREVIEW_MIB} MiB preview size limit"
        )


def checked_snapshot(path: Path) -> tuple[bytes, CanvasSize]:
    data, problems = read_svg(path)
    if problems:
        raise DiagramProblem([f"{path}: {problem}" for problem in problems])
    root = ET.fromstring(data.decode("utf-8"))
    width = parse_number(root.get("width"))
    height = parse_number(root.get("height"))
    assert width is not None and height is not None, "checked by read_svg"
    size = CanvasSize(math.ceil(width), math.ceil(height))
    check_canvas_fits(size)
    return data, size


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


@dataclass(frozen=True)
class Screenshot:
    """The dimensions, pixel format and compressed scanlines of a browser screenshot.

    `scanlines` holds one (bytes per row including its filter byte, rows) pair for each pass of the image, a single
    pair unless the image is interlaced. `format_name` is set when the PNG is valid but in a format the blank check
    cannot read, such as "16-bit RGB".
    """

    size: CanvasSize
    channels: int
    compressed: bytes
    scanlines: tuple[tuple[int, int], ...]
    format_name: str | None = None


class BlankCheckSkipped(Exception):
    """The screenshot cannot be tested for blankness, so the preview goes ahead without that test."""


def scanline_layout(width: int, height: int, bits_per_pixel: int, interlaced: bool) -> tuple[tuple[int, int], ...]:
    """Return the (bytes per row including its filter byte, rows) pair of each pass the PNG data holds."""
    passes = PNG_ADAM7_PASSES if interlaced else ((0, 0, 1, 1),)
    layout: list[tuple[int, int]] = []
    for first_column, first_row, column_step, row_step in passes:
        pass_width = -(-(width - first_column) // column_step)
        pass_height = -(-(height - first_row) // row_step)
        if pass_width > 0 and pass_height > 0:
            layout.append((1 + -(-pass_width * bits_per_pixel // 8), pass_height))
    return tuple(layout)


def parse_png(data: bytes) -> Screenshot | None:
    """Read the browser's PNG header and data, checking each chunk's CRC; None means the PNG is malformed."""
    if not data.startswith(PNG_SIGNATURE):
        return None
    position = len(PNG_SIGNATURE)
    size: CanvasSize | None = None
    channels = 0
    scanlines: tuple[tuple[int, int], ...] = ()
    format_name: str | None = None
    compressed = bytearray()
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
            if kind != b"IHDR" or length != 13:
                return None
            width, height, depth, colour, compression, filtering, interlace = struct.unpack(">IIBBBBB", body)
            if not width or not height or (compression, filtering) != (0, 0) or interlace not in {0, 1}:
                return None
            if depth not in PNG_COLOUR_DEPTHS.get(colour, ()):
                return None
            channels = PNG_READABLE_CHANNELS.get(colour, 0) if (depth, interlace) == (8, 0) else 0
            if not channels:
                format_name = f"{depth}-bit {PNG_COLOUR_NAMES[colour]}{', interlaced' if interlace else ''}"
            size = CanvasSize(width, height)
            scanlines = scanline_layout(width, height, depth * PNG_CHANNELS[colour], bool(interlace))
        elif kind == b"IDAT":
            compressed.extend(body)
        if kind == b"IEND":
            if length == 0 and compressed and position + PNG_CHUNK_OVERHEAD == len(data):
                return Screenshot(size, channels, bytes(compressed), scanlines, format_name)
            return None
        position += PNG_CHUNK_OVERHEAD + length
    return None


def decode_scanlines(screenshot: Screenshot) -> bytes:
    """Return the screenshot's decompressed scanlines, after checking that they are whole and well formed.

    Raise UsageError when they would exceed MAX_PREVIEW_BYTES, or when the data is short, long, unfinished, or has a
    filter type byte PNG does not define. This holds for every PNG format, whether or not the blank check can read it.
    """
    length = sum(row_bytes * rows for row_bytes, rows in screenshot.scanlines)
    if length > MAX_PREVIEW_BYTES:
        raise UsageError(f"decoding the screenshot would exceed the {MAX_PREVIEW_MIB} MiB preview size limit")
    decoder = zlib.decompressobj()
    try:
        rows = decoder.decompress(screenshot.compressed, length + 1)
    except zlib.error as error:
        raise UsageError("browser wrote an incomplete or invalid PNG") from error
    if len(rows) != length or not decoder.eof or decoder.unused_data:
        raise UsageError("browser wrote an incomplete or invalid PNG")
    offset = 0
    for row_bytes, row_count in screenshot.scanlines:
        end = offset + row_bytes * row_count
        if any(mode > PNG_MAX_FILTER_TYPE for mode in rows[offset:end:row_bytes]):
            raise UsageError("browser wrote an incomplete or invalid PNG")
        offset = end
    return rows


def has_pixel_variation(screenshot: Screenshot, rows: bytes) -> bool:
    """Check decoded scanlines against the filtered representation of a uniform image.

    Raise BlankCheckSkipped when the check cannot give an answer.
    """
    width, height = screenshot.size.width, screenshot.size.height
    if screenshot.format_name:
        raise BlankCheckSkipped(
            f"the screenshot is in the unsupported PNG format {screenshot.format_name}, "
            + "and the check reads only 8-bit non-interlaced RGB or RGBA"
        )
    if width == 1 and height == 1:
        raise BlankCheckSkipped("a 1x1 screenshot has no pixels to compare")
    channels = screenshot.channels
    stride = 1 + width * channels
    length = stride * height

    # Every filter leaves the first pixel's channels unchanged on the first row.
    pixel = rows[1 : 1 + channels]
    solid = pixel * width
    zeros = bytes(width * channels)
    sub = pixel + zeros[channels:]
    half = bytes(value - value // 2 for value in pixel)
    # Filter modes 0 through 4 are None, Sub, Up, Average and Paeth.
    first = (solid, sub, solid, pixel + half * (width - 1), sub)
    later = (solid, sub, zeros, half + zeros[channels:], zeros)
    if rows[1:stride] != first[rows[0]]:
        return True
    return any(rows[offset + 1 : offset + stride] != later[rows[offset]] for offset in range(stride, length, stride))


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
    if png.suffix.lower() != PNG_SUFFIX:
        raise UsageError(f"{arguments.png}: the preview file must end in {PNG_SUFFIX}")
    if png.resolve() == svg.resolve():
        raise UsageError(f"{arguments.png}: the preview would overwrite the SVG {arguments.svg}")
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
            with output.open("rb") as png_file:
                image = png_file.read(MAX_PREVIEW_BYTES + 1)
        except OSError as error:
            raise UsageError(f"cannot read the image {browser} wrote: {error}") from error
        if len(image) > MAX_PREVIEW_BYTES:
            raise UsageError("browser wrote a PNG larger than the 64 MiB preview limit")
        screenshot = parse_png(image)
        if screenshot is None:
            raise UsageError(f"{browser} wrote an incomplete or invalid PNG")
        actual = screenshot.size
        if actual != size:
            raise UsageError(
                f"{browser} wrote an image of {actual.width}x{actual.height}, expected {size.width}x{size.height}"
            )
        rows = decode_scanlines(screenshot)
        try:
            has_variation = has_pixel_variation(screenshot, rows)
        except BlankCheckSkipped as skipped:
            print(f"check-svg: warning: {skipped}; the blank check was skipped", file=sys.stderr)
        else:
            if not has_variation:
                raise UsageError(f"{browser} wrote a blank PNG with uniform pixels")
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
