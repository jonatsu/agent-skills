"""Find fenced code blocks in Markdown by CommonMark's fence rules.

A block opens with a run of at least three backticks or tildes. It closes at the first later line that
repeats the same character in a run at least as long as the opener, with nothing after the run. A shorter run,
the other character, or a run followed by an info string is body text, so a three-backtick example inside a
four-backtick block stays inside it. A block with no closing line runs to the end of the text.

A fence may sit inside block quotes and be indented with spaces or tabs, as in a list item; the body loses the
quote markers and up to the opener's indent.
"""

from __future__ import annotations

import re
from collections.abc import Iterator

import attrs

FENCE_RE = re.compile(r"^(?P<quote>(?:[ \t]*>)*)(?P<indent>[ \t]*)(?P<fence>`{3,}|~{3,})(?P<info>.*)$")
QUOTE_MARKER_RE = re.compile(r"^[ \t]*> ?")


@attrs.frozen
class FencedBlock:
    """One fenced code block: where it sits and what it holds."""

    opening_line: int
    closing_line: int
    info: str
    body: tuple[str, ...]


def fenced_blocks(text: str) -> Iterator[FencedBlock]:
    """Yield each fenced block of `text` in order, with 1-based line numbers.

    `closing_line` is the last line of the text when the block never closes.
    """
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        opening = FENCE_RE.match(lines[index])
        if opening is None:
            index += 1
            continue
        opening_index = index
        fence = opening["fence"]
        depth = opening["quote"].count(">")
        indent = len(opening["indent"])
        body: list[str] = []
        index += 1
        while index < len(lines):
            line = _dedent(_unquote(lines[index], depth), indent)
            if _closes(line, fence):
                break
            body.append(line)
            index += 1
        closing_line = min(index + 1, len(lines))
        index += 1
        yield FencedBlock(opening_index + 1, closing_line, opening["info"].strip(), tuple(body))


def unfenced_lines(text: str) -> list[tuple[int, str]]:
    """Return the numbered lines of `text` outside every fenced block; the fence lines themselves are left out."""
    fenced: set[int] = set()
    for block in fenced_blocks(text):
        fenced.update(range(block.opening_line, block.closing_line + 1))
    return [(number, line) for number, line in enumerate(text.splitlines(), start=1) if number not in fenced]


def _unquote(line: str, depth: int) -> str:
    for _ in range(depth):
        line = QUOTE_MARKER_RE.sub("", line, count=1)
    return line


def _closes(line: str, fence: str) -> bool:
    stripped = line.strip()
    return len(stripped) >= len(fence) and set(stripped) == {fence[0]}


def _dedent(line: str, indent: int) -> str:
    removable = len(line) - len(line.lstrip(" \t"))
    return line[min(indent, removable) :]
