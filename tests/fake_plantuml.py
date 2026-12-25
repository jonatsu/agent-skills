#!/usr/bin/env python3
"""A stand-in `plantuml` command, so the plantuml-diagrams script runs without PlantUML or a container.

It needs `--svg`, `--no-error-image`, and `--output-dir DIR`, then one or more source names that it reads from the
working directory. Without `--svg` or `--no-error-image` it exits 97 and writes nothing, so a script that drops either
option fails its tests. For each source it writes an SVG into DIR. The SVG is a function of the source text alone, with
each `!include FILE` line replaced by that file's text, so a changed source or a changed include changes the bytes.

The SVG is named `<stem>.svg`, as PlantUML names a diagram that has no name of its own. What a source does is decided by
its text:

- a first line `@startuml NAME` names the diagram, so the SVG is `NAME.svg` instead; text after `@startuml` that starts
  with `'` is a comment, not a name, so the SVG keeps the source's stem;
- text containing `NEWPAGE` also writes `<name>_001.svg`, the way a `newpage` produces a second page;
- text containing `SYNTAX_ERROR` produces no SVG, and the command exits 200 after it has handled every source, the way
  PlantUML reports a syntax error;
- text containing `FAIL_AFTER_OUTPUT` writes its SVG, then the command exits 1 after it has handled every source;
- text containing `RENDERER_CRASH` stops the command at once with exit status 125 and writes nothing for it, the way a
  container engine fails before PlantUML starts;
- any other text produces an SVG and exits 0.
"""

from __future__ import annotations

import sys
from pathlib import Path

SYNTAX_ERROR_MARKER = "SYNTAX_ERROR"
CRASH_MARKER = "RENDERER_CRASH"
NEWPAGE_MARKER = "NEWPAGE"
FAIL_AFTER_OUTPUT_MARKER = "FAIL_AFTER_OUTPUT"
INCLUDE_PREFIX = "!include "
START_PREFIX = "@startuml "
SYNTAX_ERROR_STATUS = 200
CRASH_STATUS = 125
FAIL_AFTER_OUTPUT_STATUS = 1
MISSING_OPTION_STATUS = 97
REQUIRED_OPTIONS = ("--svg", "--no-error-image")


def expand(text: str) -> str:
    """Replace each `!include FILE` line with the text of FILE, read relative to the working directory."""
    lines = []
    for line in text.splitlines():
        if line.startswith(INCLUDE_PREFIX):
            lines.append(Path(line.removeprefix(INCLUDE_PREFIX).strip()).read_text(encoding="utf-8").rstrip("\n"))
        else:
            lines.append(line)
    return "\n".join(lines)


def diagram_name(source: Path, text: str) -> str:
    """Return the name PlantUML gives the diagram: the one after `@startuml`, else the source's stem."""
    first_line = text.splitlines()[0] if text else ""
    if first_line.startswith(START_PREFIX):
        name = first_line.removeprefix(START_PREFIX).strip()
        if name and not name.startswith("'"):
            return name
    return source.stem


def main(argv: list[str]) -> int:
    if any(option not in argv for option in REQUIRED_OPTIONS):
        print(f"fake_plantuml: needs {' and '.join(REQUIRED_OPTIONS)}", file=sys.stderr)
        return MISSING_OPTION_STATUS
    output: Path | None = None
    names: list[str] = []
    arguments = iter(argv)
    for argument in arguments:
        if argument == "--output-dir":
            output = Path(next(arguments))
        elif not argument.startswith("--"):
            names.append(argument)
    if output is None or not names:
        print("fake_plantuml: need --output-dir DIR and at least one source", file=sys.stderr)
        return 1
    status = 0
    for name in names:
        source = Path(name)
        text = source.read_text(encoding="utf-8")
        if CRASH_MARKER in text:
            print(f"fake_plantuml: {name} crashed the renderer", file=sys.stderr)
            return CRASH_STATUS
        if SYNTAX_ERROR_MARKER in text:
            print(f"fake_plantuml: syntax error in {name}", file=sys.stderr)
            status = SYNTAX_ERROR_STATUS
            continue
        svg = f"<svg>\n{expand(text)}\n</svg>\n"
        diagram = diagram_name(source, text)
        _ = (output / f"{diagram}.svg").write_text(svg, encoding="utf-8")
        if NEWPAGE_MARKER in text:
            _ = (output / f"{diagram}_001.svg").write_text(svg, encoding="utf-8")
        if FAIL_AFTER_OUTPUT_MARKER in text and status == 0:
            status = FAIL_AFTER_OUTPUT_STATUS
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
