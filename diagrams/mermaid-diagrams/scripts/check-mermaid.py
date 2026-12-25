#!/usr/bin/env python3
"""Check that every Mermaid diagram in Markdown or .mmd files renders.

Each fenced ``mermaid`` block in a Markdown file, inside a blockquote too but never
quoted inside another code block, and each whole .mmd or .mermaid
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

OPENING_FENCE = re.compile(r"^(?P<indent> {0,3})(?P<fence>`{3,}|~{3,})(?P<info>.*)$")
BLOCKQUOTE_MARKER = re.compile(r"^ {0,3}> ?")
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
    return re.compile(rf"^ {{0,3}}{re.escape(fence[0])}{{{len(fence)},}}\s*$")


def strip_fence_indent(line: str, width: int) -> str:
    """Remove up to `width` leading spaces, as CommonMark does for the lines of an indented fence.

    Any indentation beyond the fence's own stays, because diagram types such as mindmap read it.
    """
    leading = len(line) - len(line.lstrip(" "))
    return line[min(width, leading) :]


def strip_blockquotes(line: str, limit: int | None = None) -> tuple[int, str]:
    """Remove up to `limit` blockquote markers from the start of a line, all of them when `limit` is None.

    Return how many were removed and the rest of the line.
    """
    depth = 0
    while limit is None or depth < limit:
        marker = BLOCKQUOTE_MARKER.match(line)
        if not marker:
            break
        line = line[marker.end() :]
        depth += 1
    return depth, line


def opening_fence(content: str) -> re.Match[str] | None:
    """Match a line that opens a fenced code block of any language, as CommonMark defines one."""
    opening = OPENING_FENCE.match(content)
    # A backtick fence's info string cannot contain a backtick; such a line is inline code, not a fence.
    if opening and opening["fence"][0] == "`" and "`" in opening["info"]:
        return None
    return opening


def markdown_diagrams(path: Path, text: str) -> list[Diagram]:
    """Return every fenced mermaid block in a Markdown text, including one inside a blockquote.

    Every fence is tracked, whatever its language, so a mermaid fence quoted inside another code block is part of
    that block and never a diagram. A fence ends at its closing line, where its blockquote ends, or at the end of
    the file, as CommonMark specifies.
    """
    diagrams: list[Diagram] = []
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        depth, content = strip_blockquotes(lines[index])
        opening = opening_fence(content)
        index += 1
        if not opening:
            continue
        indent = len(opening["indent"])
        closing = closing_fence_pattern(opening["fence"])
        start = index
        body: list[str] = []
        while index < len(lines):
            line_depth, line_content = strip_blockquotes(lines[index], depth)
            if line_depth < depth:
                break
            if closing.match(line_content):
                index += 1
                break
            body.append(strip_fence_indent(line_content, indent))
            index += 1
        if opening["info"].split()[:1] == [MERMAID_LANGUAGE]:
            # `start` indexes the first body line from 0; files number lines from 1.
            diagrams.append(Diagram(path, start + 1, "\n".join(body) + "\n"))
    return diagrams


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
