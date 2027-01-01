#!/usr/bin/env python3
"""Find mechanical faults in a project's AGENTS.md, CLAUDE.md, and rule files.

It reports broken references and files that an agent will not load. It changes
nothing, and it cannot tell whether a line is true or needed.
"""

from __future__ import annotations

import sys

if sys.version_info < (3, 9):  # noqa: UP036
    sys.exit("check-agent-context.py needs Python 3.9 or later.")

import argparse
import fnmatch
import os
import re
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import NamedTuple
from urllib.parse import unquote

EXIT_OK = 0
EXIT_ERRORS = 1
EXIT_USAGE = 2

MAX_LINES = 200
NAMES = ("AGENTS.md", "CLAUDE.md")
RULE_FOLDERS = (".agents/rules", ".claude/rules")

# Instruction files in these folders are stored by the project, not followed by it.
DEFAULT_EXCLUDES = (
    "*/fixtures/*",
    "*/testdata/*",
    "*/evaluations/*",
    "*/node_modules/*",
    "*/vendor/*",
    "*/.venv/*",
    "*/.scratch/*",
)

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
CODE_SPAN = re.compile(r"(`+)(.+?)\1(?!`)")
INLINE_LINK = re.compile(r"\]\(\s*(?:<([^>\n]+)>|([^()\s]+(?:\([^()\s]*\)[^()\s]*)*))(?:\s+[\"'][^\n]*?[\"'])?\s*\)")
LINK_DEFINITION = re.compile(r"^ {0,3}\[[^\]\n]+\]:\s*(?:<([^>\n]+)>|(\S+))", re.MULTILINE)
URL_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
PLAIN_PATH = re.compile(r"(?:\./|\.\./)*[\w.@+-]+(?:/[\w.@+-]+)*/?")
IMPORT = re.compile(r"(?:^|(?<=\s))@((?:~/|\.{0,2}/)?[\w.-][\w./-]*)", re.MULTILINE)
PATHS_FIELD = re.compile(r"^paths:", re.MULTILINE)


class Finding(NamedTuple):
    """One problem: whether it fails the run, its kind, its file, and what is wrong."""

    error: bool
    kind: str
    path: str
    detail: str


class Document(NamedTuple):
    """One instruction file that is not a symbolic link."""

    path: Path
    relative: str
    text: str
    is_rule: bool


def without_fences(text: str) -> str:
    """Remove fenced code blocks, because their paths are often examples."""
    kept: list[str] = []
    fence = ""
    for line in text.splitlines():
        match = FENCE.match(line)
        if fence:
            if match and match[1][0] == fence[0] and len(match[1]) >= len(fence) and not line[match.end() :].strip():
                fence = ""
            continue
        if match:
            fence = match[1]
            continue
        kept.append(line)
    return "\n".join(kept)


def has_paths_field(text: str) -> bool:
    """Say whether the frontmatter limits the rule to some files."""
    if not text.startswith("---\n"):
        return False
    frontmatter, separator, _ = text[4:].partition("\n---")
    return bool(separator) and PATHS_FIELD.search(frontmatter) is not None


def is_excluded(relative: str, excludes: Sequence[str]) -> bool:
    return any(fnmatch.fnmatch(f"/{relative}", pattern) for pattern in excludes)


def project_entries(root: Path, excludes: Sequence[str]) -> Iterator[Path]:
    """Yield files and links, without entering linked folders, other repositories, or excluded folders."""
    for directory, folders, files in os.walk(root):
        base = Path(directory)
        kept: list[str] = []
        for name in sorted(folders):
            folder = base / name
            if folder.is_symlink():
                yield folder
            elif (
                name != ".git"
                and not os.path.lexists(folder / ".git")
                and not is_excluded(f"{folder.relative_to(root).as_posix()}/", excludes)
            ):
                kept.append(name)
        folders[:] = kept
        for name in sorted(files):
            path = base / name
            if not is_excluded(path.relative_to(root).as_posix(), excludes):
                yield path


def in_rules_folder(relative: str) -> bool:
    return any(f"/{folder}/" in f"/{relative}" for folder in RULE_FOLDERS)


def is_instruction_entry(relative: str) -> bool:
    """Match instruction files, rule files, and the rules folder itself when it is a link."""
    if relative.rsplit("/", 1)[-1] in NAMES:
        return True
    return in_rules_folder(f"{relative}/") and (relative.endswith(".md") or relative.endswith("/rules"))


def check_references(document: Document, root: Path) -> Iterator[Finding]:
    """Check Markdown links and the paths in backticks."""
    body = without_fences(document.text)
    prose = CODE_SPAN.sub("", body)
    folder = document.path.parent
    targets: list[str] = [a or b for a, b in INLINE_LINK.findall(prose) + LINK_DEFINITION.findall(prose)]
    for target in dict.fromkeys(targets):
        name = unquote(target.split("#", 1)[0].split("?", 1)[0])
        if not name or URL_SCHEME.match(target) or target.startswith("//"):
            continue
        place = root / name.lstrip("/") if name.startswith("/") else folder / name
        if not place.exists():
            yield Finding(True, "broken-link", document.relative, f"{target} does not exist")

    for _, span in dict.fromkeys(CODE_SPAN.findall(body)):
        name = span.strip()
        if "/" not in name or not PLAIN_PATH.fullmatch(name):
            continue
        if (folder / name).exists() or (root / name).exists():
            continue
        # `origin/main` or `type/scope` is no path. A known first folder, an ending, or a last slash shows one.
        first = name.split("/", 1)[0]
        looks_like_path = (
            name.endswith("/")
            or Path(name).suffix != ""
            or first in (".", "..")
            or (root / first).is_dir()
            or (folder / first).is_dir()
        )
        if looks_like_path:
            yield Finding(False, "missing-path", document.relative, f"`{name}` does not exist")


def check_rule(document: Document) -> Iterator[Finding]:
    """Check what makes a rule load in every Claude Code session."""
    if not has_paths_field(document.text):
        yield Finding(False, "always-loaded", document.relative, "no `paths` field, so it loads in every session")
        return
    for name in dict.fromkeys(IMPORT.findall(CODE_SPAN.sub("", without_fences(document.text)))):
        if "/" in name or name.endswith(".md"):
            detail = f"@{name} loads in every session, although the rule has `paths`"
            yield Finding(False, "always-loaded", document.relative, detail)


def check_pair(folder: Path, relative: str) -> Iterator[Finding]:
    """Check an AGENTS.md and a CLAUDE.md that stand side by side as two files."""
    agents, claude = folder / "AGENTS.md", folder / "CLAUDE.md"
    if not (agents.is_file() and claude.is_file()) or agents.samefile(claude):
        return
    agents_text = agents.read_text(encoding="utf-8", errors="replace")
    claude_text = claude.read_text(encoding="utf-8", errors="replace")
    if "AGENTS.md" in {name.replace("./", "", 1) for name in IMPORT.findall(claude_text)}:
        return
    if agents_text == claude_text:
        yield Finding(False, "copy", relative, "a copy of the AGENTS.md beside it, so the two can drift apart")
    else:
        yield Finding(True, "different", relative, "differs from the AGENTS.md beside it, and agents read only one")


def check_loading(documents: Sequence[Document], root: Path) -> Iterator[Finding]:
    """Check that Claude Code and Codex get the files."""
    claude_at_root = any((root / name).is_file() for name in ("CLAUDE.md", ".claude/CLAUDE.md", "CLAUDE.local.md"))
    entry = root / "AGENTS.md" if (root / "AGENTS.md").is_file() else root / "CLAUDE.md"
    entry_text = entry.read_text(encoding="utf-8", errors="replace") if entry.is_file() else ""
    if entry.name == "CLAUDE.md" and entry.is_file():
        yield Finding(False, "not-loaded", "CLAUDE.md", "no AGENTS.md beside it, so Codex gets no instructions")

    for document in documents:
        folder = document.path.parent
        if document.is_rule:
            if ".agents/rules/" in document.relative:
                before, _, name = document.relative.rpartition(".agents/rules/")
                linked = root / f"{before}.claude/rules/{name}"
                if not linked.is_file():
                    detail = f"Claude Code does not load it, because {before}.claude/rules does not lead to it"
                    yield Finding(True, "not-loaded", document.relative, detail)
        elif folder == root:
            continue
        elif document.path.name == "AGENTS.md" and claude_at_root and not (folder / "CLAUDE.md").exists():
            detail = "Claude Code does not load it, because the root has a CLAUDE.md and this folder has none"
            yield Finding(True, "not-loaded", document.relative, detail)
        if document.path.name == "CLAUDE.md" and (folder / "AGENTS.md").is_file():
            continue
        if document.relative not in entry_text:
            detail = f"the root {entry.name} does not name it, so an agent that loads only the root file misses it"
            yield Finding(False, "not-named", document.relative, detail)


def check(root: Path, excludes: Sequence[str]) -> tuple[int, list[Finding]]:
    """Return the number of instruction files and everything that is wrong with them."""
    findings: list[Finding] = []
    documents: list[Document] = []
    pair_folders: set[Path] = set()
    for path in project_entries(root, excludes):
        relative = path.relative_to(root).as_posix()
        if not is_instruction_entry(relative):
            continue
        if path.name in NAMES:
            pair_folders.add(path.parent)
        if path.is_symlink():
            if not path.exists():
                findings.append(
                    Finding(True, "broken-symlink", relative, f"leads to {os.readlink(path)}, which is missing")
                )
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        documents.append(Document(path, relative, text, in_rules_folder(relative)))

    for folder in sorted(pair_folders):
        findings += check_pair(folder, (folder / "CLAUDE.md").relative_to(root).as_posix())
    findings += check_loading(documents, root)
    for document in documents:
        findings += check_references(document, root)
        if document.is_rule:
            findings += check_rule(document)
        lines = len(document.text.splitlines())
        if lines > MAX_LINES:
            findings.append(Finding(False, "long", document.relative, f"{lines} lines, more than {MAX_LINES}"))
    return len(documents), sorted(findings, key=lambda finding: (not finding.error, finding.path, finding.kind))


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="check-agent-context.py",
        allow_abbrev=False,
        description="Find broken references in AGENTS.md, CLAUDE.md, and rule files, and files that agents do not load.",
        epilog="Changes nothing. Ends with 0 without errors, 1 with errors, and 2 if it was called wrongly."
        " Warnings never fail the run.",
    )
    parser.add_argument("root", nargs="?", default=".", type=Path, help="root of the project (default: .)")
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        metavar="GLOB",
        help="skip matching paths, such as '*/old/*'; repeatable",
    )
    options = parser.parse_args(arguments)
    if not options.root.is_dir():
        parser.error(f"{options.root} is not a folder")

    count, findings = check(options.root.resolve(), (*DEFAULT_EXCLUDES, *options.exclude))
    for finding in findings:
        print(f"{'error' if finding.error else 'warning'}: {finding.path}: {finding.kind}: {finding.detail}")
    errors = sum(finding.error for finding in findings)
    if count:
        print(f"Checked {count} instruction files: {errors} errors, {len(findings) - errors} warnings.")
    else:
        print("Found no AGENTS.md, CLAUDE.md, or rule file.")
    return EXIT_ERRORS if errors else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
