#!/usr/bin/env python3
"""Check that every Mermaid diagram in Markdown or .mmd files renders.

Each fenced ``mermaid`` block in a Markdown file, inside a blockquote or a list item too
but never quoted inside another code block or an HTML comment, and each whole .mmd or .mermaid
file, is piped to mermaidx (https://github.com/MohammadRaziei/mermaidx), which
renders offline without a browser. A diagram that fails prints one line on
stdout, ``path:line: message``, with the line in the file where Mermaid found
the error. A summary goes to stderr.

Standard library only; mermaidx must be on PATH or named with --mermaidx. A file
larger than 8 MiB is refused, not read.

Exit status: 0 when every diagram renders, 1 when one or more fail, 2 on a usage
error, a missing, unreadable, or oversized file, or a mermaidx that is missing or
cannot be started.

Example:
    python3 check-mermaid.py docs/*.md diagrams/flow.mmd
"""

from __future__ import annotations

import argparse
import io
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

PROGRAM = "check-mermaid"
DEFAULT_RENDERER = "mermaidx"
INSTALL_HINT = "hint: install it with `pipx install mermaidx` or `mise use -g pipx:mermaidx`"
EXIT_CLEAN = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
RENDER_TIMEOUT_SECONDS = 60
MAX_STDERR_BYTES = 64 * 1024
MAX_MESSAGE_CHARS = 1000
# A diagram source is a few kilobytes, and a Markdown document with many diagrams is still far smaller than this.
# The limit keeps one mistaken argument, such as a log or a disk image, from being read whole into memory.
MAX_FILE_BYTES = 8 * 1024 * 1024
DIAGRAM_SUFFIXES = {".mmd", ".mermaid"}

# These patterns are matched at a position inside a line, after the markers of the containers that hold it.
OPENING_FENCE = re.compile(r"(?P<indent> {0,3})(?P<fence>`{3,}|~{3,})(?P<info>.*)$")
BLOCKQUOTE_MARKER = re.compile(r" {0,3}> ?")
LIST_MARKER = re.compile(r"(?P<indent> {0,3})(?P<marker>[-+*]|(?P<number>[0-9]{1,9})[.)])(?P<spaces> +|$)")
THEMATIC_BREAK = re.compile(r" {0,3}([-*_])(?: *\1){2,} *$")
ATX_HEADING = re.compile(r" {0,3}#{1,6}(?: |$)")
SETEXT_UNDERLINE = re.compile(r" {0,3}(?:=+|-+) *$")
HTML_COMMENT_START = re.compile(r" {0,3}<!--")
HTML_COMMENT_END = "-->"
NOT_A_SPACE = re.compile(r"[^ ]")
# CommonMark counts a list item's content from the first non-space character after its marker, unless five or more
# spaces follow, which make that content an indented code block.
MAX_LIST_ITEM_GAP = 4
INDENTED_CODE_SPACES = 4
# Containers nested deeper than this are not opened, which bounds the work a line of nothing but markers can cost.
MAX_NESTING = 100
MERMAID_LANGUAGE = "mermaid"
PARSE_LINE = re.compile(r"\bon line (\d+)")
FAILURE_PREFIX = re.compile(r"^.*?Mermaid rendering failed:\s*(?:Error:\s*)?")
# Quiet, diagram source on stdin, SVG on stdout. The SVG is discarded unread (stdout goes to /dev/null, so none of
# it is buffered): mermaidx needs an output to run a full render, and only a full render reaches the errors a
# parse alone would miss.
RENDER_ARGUMENTS = ("-q", "-i", "-", "-f", "svg", "-o", "-")


@dataclass(frozen=True)
class Diagram:
    """One Mermaid diagram and the file line its first source line sits on."""

    path: Path
    first_line: int
    source: str


@dataclass(frozen=True)
class Failure:
    """A diagram that did not render, located at a line of its file."""

    path: Path
    line: int
    message: str


class FileTooLarge(Exception):
    """A file is bigger than `MAX_FILE_BYTES`."""


class RendererError(Exception):
    """The renderer could not be started."""


def closing_fence_pattern(fence: str) -> re.Pattern[str]:
    """Match the line that closes a fence: the same character, at least as many times, indented up to three."""
    return re.compile(rf" {{0,3}}{re.escape(fence[0])}{{{len(fence)},}}\s*$")


def strip_fence_indent(line: str, width: int) -> str:
    """Remove up to `width` leading spaces, as CommonMark does for the lines of an indented fence.

    Any indentation beyond the fence's own stays, because diagram types such as mindmap read it.
    """
    leading = len(line) - len(line.lstrip(" "))
    return line[min(width, leading) :]


def opening_fence(line: str, position: int) -> re.Match[str] | None:
    """Match a line that opens a fenced code block of any language, as CommonMark defines one, from `position` on."""
    opening = OPENING_FENCE.match(line, position)
    # A backtick fence's info string cannot contain a backtick; such a line is inline code, not a fence.
    if opening and opening["fence"][0] == "`" and "`" in opening["info"]:
        return None
    return opening


def leading_spaces(line: str, position: int) -> tuple[int, bool]:
    """Count the spaces from `position` on, and tell whether nothing but spaces follows them."""
    other = NOT_A_SPACE.search(line, position)
    if other is None:
        return len(line) - position, True
    return other.start() - position, False


def list_item(line: str, position: int, interrupting: bool) -> tuple[int, int] | None:
    """Match a list item that starts at `position`; return its content column and where its content starts.

    The content column counts from `position` and decides which later lines belong to the item: CommonMark puts it after
    the marker and the one to four spaces that follow, and one column after the marker when five or more spaces, or
    none, follow. A line that `interrupting` a paragraph starts no item when its number is not 1 or it has no content.
    """
    if THEMATIC_BREAK.match(line, position):
        return None
    marker = LIST_MARKER.match(line, position)
    if marker is None:
        return None
    empty = leading_spaces(line, marker.end())[1]
    if interrupting and (empty or (marker["number"] is not None and int(marker["number"]) != 1)):
        return None
    marker_end = marker.end("marker")
    gap = len(marker["spaces"])
    gap = 1 if empty or gap > MAX_LIST_ITEM_GAP else gap
    return marker_end - position + gap, min(marker_end + gap, len(line))


@dataclass
class OpenFence:
    """A fenced block that has opened and not yet closed."""

    closing: re.Pattern[str]
    indent: int
    mermaid: bool
    first_line: int
    body: list[str]


class MarkdownScanner:
    """Walk the lines of a Markdown text, tracking the containers and the fenced block each line sits in.

    A container is a blockquote, stored as 0, or a list item, stored as its content column: a line belongs to it when
    it carries the quote marker or is indented that far, and an open fence or HTML comment ends with its container. A
    line that continues a paragraph keeps its containers open, as CommonMark's lazy continuation does. A mermaid fence
    is a diagram; a fence quoted inside another fence is part of that fence, and so is a fence inside an HTML comment
    block, which is not a diagram at all.
    """

    def __init__(self, path: Path) -> None:
        self.path = path
        self.diagrams: list[Diagram] = []
        self.containers: list[int] = []
        self.fence: OpenFence | None = None
        self.in_comment = False
        self.in_paragraph = False
        # Index of a list item that opened on the previous line with no content; a blank line next ends it.
        self.empty_item: int | None = None

    def scan(self, text: str) -> list[Diagram]:
        for number, line in enumerate(text.splitlines(), start=1):
            self.feed(number, line)
        self.close_leaf()
        return self.diagrams

    def feed(self, number: int, line: str) -> None:
        position, matched = self.match_containers(line)
        self.empty_item = None  # only the line right after an empty item can end it
        in_leaf = self.fence is not None or self.in_comment
        if matched < len(self.containers):
            if not in_leaf and self.continues_paragraph(line, position):
                return
            self.close_leaf()
            in_leaf = False
            del self.containers[matched:]
            self.in_paragraph = False
        if self.fence is not None:
            if self.fence.closing.match(line, position):
                self.close_leaf()
            else:
                self.fence.body.append(strip_fence_indent(line[position:], self.fence.indent))
        elif self.in_comment:
            self.in_comment = line.find(HTML_COMMENT_END, position) < 0
        elif not in_leaf:
            self.open_blocks(number, line, position)

    def match_containers(self, line: str) -> tuple[int, int]:
        """Return where the line's own content starts and how many open containers it continues."""
        position = 0
        for matched, width in enumerate(self.containers):
            if matched == self.empty_item and leading_spaces(line, position)[1]:
                return position, matched
            if width == 0:
                marker = BLOCKQUOTE_MARKER.match(line, position)
                if marker is None:
                    return position, matched
                position = marker.end()
                continue
            spaces, blank = leading_spaces(line, position)
            if not blank and spaces < width:
                return position, matched
            if blank and self.empty_item is None and 0 not in (remaining := self.containers[matched:]):
                # A blank line continues every list item left, so skip the loop that deep nesting would make slow.
                return position + min(spaces, sum(remaining)), len(self.containers)
            position += min(spaces, width)
        return position, len(self.containers)

    def continues_paragraph(self, line: str, position: int) -> bool:
        """Tell whether a line that left some containers is lazy paragraph text, so those containers stay open."""
        _, blank = leading_spaces(line, position)
        return self.in_paragraph and not blank and not self.starts_block(line, position, interrupting=False)

    def starts_block(self, line: str, position: int, interrupting: bool) -> bool:
        """Tell whether the line starts anything but paragraph text, as far as this scanner tells blocks apart."""
        return bool(
            BLOCKQUOTE_MARKER.match(line, position)
            or list_item(line, position, interrupting)
            or opening_fence(line, position)
            or THEMATIC_BREAK.match(line, position)
            or ATX_HEADING.match(line, position)
            or HTML_COMMENT_START.match(line, position)
        )

    def open_blocks(self, number: int, line: str, position: int) -> None:
        """Open the containers and then the leaf block that start on a line, given where its content begins."""
        if self.in_paragraph and SETEXT_UNDERLINE.match(line, position):
            self.in_paragraph = False
            return
        while len(self.containers) < MAX_NESTING:
            marker = BLOCKQUOTE_MARKER.match(line, position)
            if marker:
                self.containers.append(0)
                position = marker.end()
            else:
                item = list_item(line, position, interrupting=self.in_paragraph)
                if item is None:
                    break
                width, content = item
                self.containers.append(width)
                position = content
                if leading_spaces(line, content)[1]:
                    self.empty_item = len(self.containers) - 1
            self.in_paragraph = False
        opening = opening_fence(line, position)
        if opening:
            self.fence = OpenFence(
                closing_fence_pattern(opening["fence"]),
                len(opening["indent"]),
                opening["info"].split()[:1] == [MERMAID_LANGUAGE],
                number + 1,
                [],
            )
            self.in_paragraph = False
        elif HTML_COMMENT_START.match(line, position):
            self.in_comment = line.find(HTML_COMMENT_END, position) < 0
            self.in_paragraph = False
        else:
            spaces, blank = leading_spaces(line, position)
            indented_code = spaces >= INDENTED_CODE_SPACES and not self.in_paragraph
            heading = THEMATIC_BREAK.match(line, position) or ATX_HEADING.match(line, position)
            self.in_paragraph = not (blank or indented_code or heading)

    def close_leaf(self) -> None:
        """End the open fence, keeping it when it is a mermaid diagram, or the open HTML comment."""
        if self.fence is not None and self.fence.mermaid:
            self.diagrams.append(Diagram(self.path, self.fence.first_line, "\n".join(self.fence.body) + "\n"))
        self.fence = None
        self.in_comment = False


def markdown_diagrams(path: Path, text: str) -> list[Diagram]:
    """Return every fenced mermaid block in a Markdown text, including one inside a blockquote or a list item.

    Every fence is tracked, whatever its language, so a mermaid fence quoted inside another code block is part of
    that block and never a diagram. A fence ends at its closing line, where its blockquote or list item ends, or at
    the end of the file, as CommonMark specifies.
    """
    return MarkdownScanner(path).scan(text)


def diagrams_in(path: Path) -> list[Diagram]:
    """Return the diagrams a file holds: the whole file for .mmd, the fenced blocks otherwise."""
    with path.open("rb") as handle:
        data = handle.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise FileTooLarge(f"the file is larger than {MAX_FILE_BYTES // (1024 * 1024)} MiB")
    # Decode as read_text does, translating line endings, so a file that arrives with CRLF checks the same as before.
    text = io.TextIOWrapper(io.BytesIO(data), encoding="utf-8").read()
    if path.suffix.lower() in DIAGRAM_SUFFIXES:
        return [Diagram(path, 1, text)]
    return markdown_diagrams(path, text)


def failure_message(stderr: str) -> tuple[str, int | None]:
    """Reduce mermaidx's error output to one line, and the diagram line it names.

    On a parse error mermaidx prints a Python traceback ending in
    `RuntimeError: Mermaid rendering failed: Error: Parse error on line N:`, then an excerpt of the source with a
    caret, then `Expecting ..., got ...`. N counts from 1 within the diagram source, not the file. The message keeps
    the error line and the first `Expecting` line; the excerpt does not fit on one line.
    """
    lines = [line.strip() for line in stderr.splitlines() if line.strip()]
    for position, line in enumerate(lines):
        if "Mermaid rendering failed" in line:
            message = FAILURE_PREFIX.sub("", line)
            expecting = next(
                (candidate for candidate in lines[position + 1 :] if candidate.startswith("Expecting")),
                None,
            )
            if expecting:
                message = f"{message} {expecting}"
            parse_line_match = PARSE_LINE.search(message)
            return message, int(parse_line_match.group(1)) if parse_line_match else None
    # Without the marker, the last line of output is the best one-line summary there is.
    return (lines[-1] if lines else "mermaidx failed with no message"), None


def file_line(diagram: Diagram, diagram_line: int | None) -> int:
    """Turn a line number within the diagram source into a line of its file; without one, use the diagram's start."""
    if diagram_line is None:
        return diagram.first_line
    return diagram.first_line + diagram_line - 1


def render(diagram: Diagram, mermaidx: str) -> Failure | None:
    """Render one diagram, returning its failure or None when it renders."""
    command = [mermaidx, *RENDER_ARGUMENTS]
    try:
        with tempfile.TemporaryFile() as source:
            source.write(diagram.source.encode("utf-8"))
            source.seek(0)
            status, diagnostic = run_renderer(command, source)
    except subprocess.TimeoutExpired:
        return Failure(
            diagram.path,
            diagram.first_line,
            f"rendering timed out after {RENDER_TIMEOUT_SECONDS} s",
        )
    except OSError as error:
        raise RendererError(f"cannot run {mermaidx}: {error}") from error
    if status == 0:
        return None
    message, diagram_line = failure_message(diagnostic)
    if len(message) > MAX_MESSAGE_CHARS:
        message = message[:MAX_MESSAGE_CHARS] + " (truncated)"
    return Failure(diagram.path, file_line(diagram, diagram_line), message)


def run_renderer(command: list[str], source: BinaryIO) -> tuple[int, str]:
    """Drain stderr while rendering and retain only the last diagnostic bytes."""
    tail = bytearray()
    deadline = time.monotonic() + RENDER_TIMEOUT_SECONDS
    with subprocess.Popen(
        command, stdin=source, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, bufsize=0
    ) as process:
        stream = process.stderr
        assert stream is not None

        def drain() -> None:
            try:
                while chunk := stream.read(8192):
                    tail.extend(chunk)
                    del tail[:-MAX_STDERR_BYTES]
            except ValueError:
                # The renderer timed out and the parent closed the pipe.
                if not stream.closed:
                    raise

        reader = threading.Thread(target=drain, daemon=True)
        reader.start()
        try:
            status = process.wait(timeout=RENDER_TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired:
            process.kill()
            raise
        reader.join(timeout=max(0, deadline - time.monotonic()))
        if reader.is_alive():
            # A child inherited the pipe. End the check so subsequent diagrams cannot accumulate readers.
            raise RendererError("the renderer exited without closing its diagnostic stream")
    return status, tail.decode("utf-8", errors="replace")


def parse_arguments(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog=f"{PROGRAM}.py",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    _ = parser.add_argument("files", nargs="+", type=Path, metavar="FILE", help="Markdown, .mmd, or .mermaid file")
    _ = parser.add_argument(
        "--mermaidx",
        default=DEFAULT_RENDERER,
        metavar="PATH",
        help=f"mermaidx executable (default: {DEFAULT_RENDERER})",
    )
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    arguments = parse_arguments(argv)
    files: list[Path] = arguments.files
    requested: str = arguments.mermaidx
    mermaidx = shutil.which(requested)
    if mermaidx is None:
        print(
            f"{PROGRAM}: error: mermaidx not found: {requested}\n{INSTALL_HINT}",
            file=sys.stderr,
        )
        return EXIT_USAGE
    diagrams: list[Diagram] = []
    for path in files:
        try:
            diagrams.extend(diagrams_in(path))
        except (OSError, UnicodeDecodeError, FileTooLarge) as error:
            print(f"{PROGRAM}: error: cannot read {path}: {error}", file=sys.stderr)
            return EXIT_USAGE
    try:
        failures = [failure for diagram in diagrams if (failure := render(diagram, mermaidx))]
    except RendererError as error:
        print(f"{PROGRAM}: error: {error}", file=sys.stderr)
        return EXIT_USAGE
    for failure in failures:
        print(f"{failure.path}:{failure.line}: {failure.message}")
    print(f"{PROGRAM}: {len(diagrams)} diagram(s) checked, {len(failures)} failed", file=sys.stderr)
    return EXIT_FAILED if failures else EXIT_CLEAN


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
