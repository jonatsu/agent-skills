#!/usr/bin/env python3
"""Inventory every fenced code sample in a docs tree and flag the defects a pattern can decide.

Walks a documentation directory, prints one row per fenced block (path, line, language, size, execution tier),
and flags what needs no knowledge of the product: a missing language identifier, shell prompt characters,
ellipsis omissions, credential-shaped literals, insecure switches, destructive commands, a placeholder style
that differs from the policy's, trailing whitespace, and over-long blocks.

Every flag is a candidate to confirm, not a verdict: a page about credential rotation legitimately contains a
key-shaped string. Whether a symbol still exists, whether the documented output is current, and whether the
sibling-language sample does the same thing need the product, so this script leaves them to the reader.

The script only reads files. It never prints the text that matched a flag, so its output is safe to share
even when the corpus holds a leaked credential.

Contract:
    Output: tsv (default), json, or summary on stdout; read failures on stderr.
    Exit:   0 census complete, 1 a file could not be read, 2 bad invocation.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

EXIT_OK = 0
EXIT_UNREADABLE = 1
EXIT_USAGE = 2

DEFAULT_EXTENSIONS = ".md,.mdx,.markdown"
DEFAULT_MAX_LINES = 40
SKIPPED_DIRECTORIES = frozenset({"node_modules"})

FENCE_OPEN = re.compile(r"^\s*(`{3,}|~{3,})\s*([^\s`]*)\s*(.*)$")
TIER_INFO = re.compile(r"\btier\s*=\s*(compile-only|compile|run|illustrative)\b", re.IGNORECASE)

SHELL_LANGUAGES = frozenset({"bash", "sh", "shell", "zsh", "console", "terminal", "powershell", "ps", "cmd"})
# A `#` line start is a comment as often as a root prompt, so only `$` and PowerShell prompts count.
PROMPT = re.compile(r"^\s*(\$|PS[^>\s]*>)\s+\S")
OUTPUT_HINT = re.compile(r"^\s*[\[{]|^\s*(HTTP/|\w+:\s|\|)|^\s*(Error|Traceback|Exception)\b")
ELLIPSIS = re.compile(r"(^|[\s(\[{,])(\.\.\.|…)([\s)\]},]|$)|&hellip;|&#8230;")
SECRET = re.compile(
    r"(sk_live_|pk_live_|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|xox[baprs]-|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,})"
)
LONG_LITERAL = re.compile(
    r"(?i)\b(api[_-]?key|secret|token|password|passwd|client[_-]?secret)\b[\"']?\s*[:=]\s*"
    r"[\"'](?!your_|my_|example|replace|change)([A-Za-z0-9/+_-]{16,})[\"']"
)
INSECURE = re.compile(
    r"(--insecure\b|--no-check-certificate\b|verify\s*=\s*False|rejectUnauthorized\s*:\s*false|"
    r"InsecureSkipVerify\s*:\s*true|curl\s+(-k|\S*\s-k)\b|NODE_TLS_REJECT_UNAUTHORIZED)"
)
DESTRUCTIVE = re.compile(
    r"(rm\s+-[a-z]*[rf][a-z]*\s+/|\bDROP\s+(TABLE|DATABASE|SCHEMA)\b|\bTRUNCATE\s+TABLE\b|"
    r"\bDELETE\s+FROM\s+\w+\s*;|git\s+push\s+--force\b|kubectl\s+delete\s+(ns|namespace)\b|"
    r"\bmkfs\b|\bdd\s+if=.*of=/dev/)",
    re.IGNORECASE,
)
PLACEHOLDER_STYLES = {
    "angle": re.compile(r"<[A-Za-z0-9_ -]{2,40}>"),
    "brace": re.compile(r"\{\{?[A-Za-z0-9_ -]{2,40}\}?\}"),
    "upper": re.compile(r"\b(YOUR|MY|EXAMPLE)_[A-Z0-9_]{2,40}\b"),
}
TRAILING_WHITESPACE = re.compile(r"[ \t]+$")


class Block(NamedTuple):
    """One fenced block: where its opening fence sits, its language, its info string, and its body."""

    line: int
    language: str
    info: str
    body: list[str]


def fenced_blocks(text: str) -> Iterator[Block]:
    """Yield each fenced block of a Markdown text, in order."""
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        opened = FENCE_OPEN.match(lines[index])
        if not opened:
            index += 1
            continue
        marker, language, info = opened.groups()
        closer = re.compile(r"^\s*" + re.escape(marker[0]) + "{" + str(len(marker)) + r",}\s*$")
        body: list[str] = []
        cursor = index + 1
        while cursor < len(lines) and not closer.match(lines[cursor]):
            body.append(lines[cursor])
            cursor += 1
        yield Block(index + 1, language, info, body)
        index = cursor + 1


def lint(block: Block, placeholder_style: str, max_lines: int) -> tuple[str, list[str]]:
    """Return the block's execution tier (`unset` when the fence carries none) and its flags."""
    flags: list[str] = []
    text = "\n".join(block.body)
    language = block.language.lower()

    if not language:
        flags.append("no-language-id")
    if language in SHELL_LANGUAGES or not language:
        prompted = any(PROMPT.match(line) for line in block.body)
        if prompted:
            flags.append("prompt-char")
            # Output under a command in the same block is copied with the command.
            if any(OUTPUT_HINT.match(line) for line in block.body):
                flags.append("output-in-command-block")
    if ELLIPSIS.search(text):
        flags.append("ellipsis-omission")
    if SECRET.search(text) or LONG_LITERAL.search(text):
        flags.append("credential-shaped-literal")
    if INSECURE.search(text):
        flags.append("insecure-switch")
    if DESTRUCTIVE.search(text):
        flags.append("destructive-command")
    if any(TRAILING_WHITESPACE.search(line) for line in block.body):
        flags.append("trailing-whitespace")
    if len(block.body) > max_lines:
        flags.append("over-length")

    others = [
        name for name, pattern in PLACEHOLDER_STYLES.items() if name != placeholder_style and pattern.search(text)
    ]
    if others and not PLACEHOLDER_STYLES[placeholder_style].search(text):
        flags.append("placeholder-style:" + ",".join(others))

    tier = TIER_INFO.search(block.info)
    if not tier:
        return "unset", flags
    name = tier.group(1).lower()
    return ("compile-only" if name == "compile" else name), flags


def markdown_files(root: Path, extensions: tuple[str, ...]) -> Iterator[Path]:
    """Yield the matching regular files under root in a stable order, skipping hidden and vendored directories."""
    for directory, subdirectories, names in os.walk(root):
        subdirectories[:] = sorted(
            name for name in subdirectories if not name.startswith(".") and name not in SKIPPED_DIRECTORIES
        )
        for name in sorted(names):
            path = Path(directory) / name
            if name.endswith(extensions) and not path.is_symlink():
                yield path


def inventory(
    root: Path, extensions: tuple[str, ...], placeholder_style: str, max_lines: int
) -> tuple[list[dict[str, object]], list[str]]:
    """Return one row per non-empty fenced block, and a message for each file that could not be read."""
    rows: list[dict[str, object]] = []
    unreadable: list[str] = []
    for path in markdown_files(root, extensions):
        relative = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as error:
            unreadable.append(f"{relative}: {error.strerror or error}")
            continue
        for block in fenced_blocks(text):
            if not block.body:
                continue
            tier, flags = lint(block, placeholder_style, max_lines)
            rows.append(
                {
                    "path": relative,
                    "line": block.line,
                    "lang": block.language,
                    "lines": len(block.body),
                    "chars": sum(len(line) for line in block.body),
                    "tier": tier,
                    "flags": flags,
                }
            )
    return rows, unreadable


def print_tsv(rows: list[dict[str, object]]) -> None:
    print("path\tline\tlang\tlines\tchars\ttier\tflags")
    for row in rows:
        flags = ",".join(row["flags"]) or "-"  # type: ignore[arg-type]
        print("\t".join([str(row[key]) for key in ("path", "line", "lang", "lines", "chars", "tier")] + [flags]))


def print_summary(rows: list[dict[str, object]]) -> None:
    flag_counts: Counter[str] = Counter()
    for row in rows:
        for flag in row["flags"] or ["clean"]:  # type: ignore[attr-defined]
            flag_counts[str(flag).split(":")[0]] += 1
    languages = Counter(str(row["lang"]) or "(none)" for row in rows)
    tiers = Counter(str(row["tier"]) for row in rows)
    print(f"samples: {len(rows)}  files: {len({row['path'] for row in rows})}")
    print("languages: " + ", ".join(f"{name}={count}" for name, count in languages.most_common()))
    print("tiers: " + ", ".join(f"{name}={count}" for name, count in sorted(tiers.items())))
    print("flags:")
    for flag, count in flag_counts.most_common():
        print(f"  {flag}: {count}")


def main(argv: list[str] | None = None) -> int:
    """Entry point. See the module docstring for the contract."""
    parser = argparse.ArgumentParser(
        description=(__doc__ or "").splitlines()[0],
        epilog="Exit status: 0 census complete, 1 a file could not be read, 2 invalid invocation.",
    )
    parser.add_argument("docs_dir", type=Path, help="documentation directory to scan")
    parser.add_argument("--format", choices=["tsv", "json", "summary"], default="tsv")
    parser.add_argument("--ext", default=DEFAULT_EXTENSIONS, help="comma-separated file extensions to scan")
    parser.add_argument("--max-lines", type=int, default=DEFAULT_MAX_LINES, help="longest block before over-length")
    parser.add_argument(
        "--placeholder-style",
        choices=sorted(PLACEHOLDER_STYLES),
        default="angle",
        help="the policy's placeholder style; a block using only another style is flagged",
    )
    args = parser.parse_args(argv)

    if not args.docs_dir.is_dir():
        parser.error(f"not a directory: {args.docs_dir}")
    if args.max_lines < 1:
        parser.error("--max-lines must be at least 1")

    extensions = tuple(
        item if item.startswith(".") else "." + item for item in (part.strip() for part in args.ext.split(",")) if item
    )
    rows, unreadable = inventory(args.docs_dir, extensions, args.placeholder_style, args.max_lines)

    if args.format == "json":
        json.dump(rows, sys.stdout, indent=2)
        sys.stdout.write("\n")
    elif args.format == "summary":
        print_summary(rows)
    else:
        print_tsv(rows)

    for message in unreadable:
        print(f"cannot read {message}", file=sys.stderr)
    return EXIT_UNREADABLE if unreadable else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
