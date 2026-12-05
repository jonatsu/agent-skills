"""Read the Rust and TOML code blocks of skill Markdown and judge their labels.

`rust_examples` proves what this module collects. A block's info string is its language followed by
comma-separated labels, such as `rust,compile_fail,E0277` or `toml,manifest`; `label_problem` says which
combinations are invalid, so a typo cannot silently skip a block.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from pathlib import Path

import attrs

from skill_checks.fences import fenced_blocks
from skill_checks.skill_tree import package_files

RUST_LABELS = frozenset({"run", "compile_fail"})
TOML_LABELS = frozenset({"manifest", "clippy-config"})
ERROR_CODE_RE = re.compile(r"^E\d{4}$")
MAIN_RE = re.compile(r"^\s*(?:pub\s+)?(?:async\s+)?fn\s+main\s*\(", re.MULTILINE)
EXPECTED_MESSAGE_RE = re.compile(r"^//\s*error:\s*(?P<message>\S.*?)\s*$")


@attrs.frozen
class Example:
    """One fenced code block the check proves."""

    path: Path
    line: int
    language: str
    labels: tuple[str, ...]
    code: str

    @property
    def expected_error(self) -> str | None:
        codes = [label for label in self.labels if ERROR_CODE_RE.match(label)]
        return codes[0] if codes else None

    @property
    def expected_message(self) -> str | None:
        first_line = self.code.split("\n", 1)[0]
        match = EXPECTED_MESSAGE_RE.match(first_line)
        return match["message"] if match else None

    @property
    def is_binary(self) -> bool:
        return MAIN_RE.search(self.code) is not None


def collect_package_examples(packages: Iterable[Path]) -> tuple[Example, ...]:
    """Return the examples of every package, adding its unlabelled TOML blocks when it has Rust examples."""
    examples: list[Example] = []
    for package in packages:
        files = sorted(path for path in package_files(package) if path.suffix == ".md")
        found = collect_examples(files, include_plain_toml=True)
        if any(example.language != "toml" for example in found):
            examples.extend(found)
        else:
            examples.extend(example for example in found if example.labels)
    return tuple(examples)


def collect_examples(markdown_files: Iterable[Path], *, include_plain_toml: bool = False) -> tuple[Example, ...]:
    """Return every Rust and checked TOML block in the files, in file and line order."""
    examples: list[Example] = []
    for path in markdown_files:
        for example in _examples_in(path, path.read_text(encoding="utf-8")):
            if example.language == "toml" and not example.labels and not include_plain_toml:
                continue
            examples.append(example)
    return tuple(examples)


def _examples_in(path: Path, text: str) -> Iterable[Example]:
    for block in fenced_blocks(text):
        example = _example_from(path, block.opening_line, block.info, list(block.body))
        if example is not None:
            yield example


def _example_from(path: Path, line: int, info: str, body: list[str]) -> Example | None:
    words = info.split()
    if not words:
        return None
    language, *labels = [part.strip() for part in words[0].split(",")]
    if language.lower() in {"rust", "rs"} or language == "toml":
        return Example(path, line, language, tuple(labels), "\n".join(body) + "\n")
    return None


def label_problem(example: Example) -> str | None:
    """Return why an example's labels are invalid, or None when they are valid."""
    if example.language == "toml":
        if len(example.labels) != 1 or example.labels[0] not in TOML_LABELS:
            return (
                f"a TOML block in a Rust skill takes exactly one of {sorted(TOML_LABELS)}; "
                "use `text` for one that is not checked"
            )
        return None
    if example.language != "rust":
        return f"write the language as `rust`, not `{example.language}`, so the block is checked"
    unknown = [label for label in example.labels if label not in RUST_LABELS and not ERROR_CODE_RE.match(label)]
    if unknown:
        return f"unknown label {', '.join(unknown)}; use `text` for a block that is not checked"
    codes = [label for label in example.labels if ERROR_CODE_RE.match(label)]
    if "compile_fail" in example.labels:
        if "run" in example.labels:
            return "compile_fail and run exclude each other"
        if len(codes) > 1:
            return "compile_fail takes at most one error code"
        if not codes and example.expected_message is None:
            return (
                "compile_fail needs an error code, such as compile_fail,E0277, or a first line "
                "`// error: <message>` for an error without a code"
            )
    elif codes:
        return "an error code needs compile_fail"
    return None
