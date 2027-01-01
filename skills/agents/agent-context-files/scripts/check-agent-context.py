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
import subprocess
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import NamedTuple
from urllib.parse import unquote

EXIT_OK = 0
EXIT_ERRORS = 1
EXIT_USAGE = 2

MAX_LINES = 200
NAMES = ("AGENTS.md", "CLAUDE.md")
OVERRIDE = "AGENTS.override.md"
RULE_FOLDERS = (".agents/rules", ".claude/rules")

# Instruction files in these folders are stored by the project, not followed by it.
DEFAULT_EXCLUDES = (
    "*/fixtures/*",
    "*/testdata/*",
    "*/node_modules/*",
    "*/vendor/*",
    "*/.venv/*",
    "*/.scratch/*",
)

# A fence in a list item can stand further in than three spaces.
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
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


def find_imports(text: str) -> list[str]:
    """Return the `@` imports that Claude Code follows, which are those outside code."""
    names = IMPORT.findall(CODE_SPAN.sub("", without_fences(text)))
    return list(dict.fromkeys(name.rstrip(".") for name in names))


def real_imports(document: Document) -> Iterator[tuple[str, bool]]:
    """Yield each import, and whether its file is missing. Leave out `@scope/package` and `@someone`."""
    for name in find_imports(document.text):
        in_home = name.startswith("~")
        found = not in_home and (document.path.parent / name).is_file()
        if found or name.endswith(".md"):
            yield name, not found and not in_home


def leads_to(path: Path, wanted: Path) -> bool:
    """Say whether a file is the wanted one, such as through a link, or imports it."""
    if path.samefile(wanted):
        return True
    text = path.read_text(encoding="utf-8", errors="replace")
    targets = [path.parent / name for name in find_imports(text)]
    return any(target.is_file() and target.samefile(wanted) for target in targets)


def is_excluded(relative: str, excludes: Sequence[str]) -> bool:
    return any(fnmatch.fnmatch(f"/{relative}", pattern) for pattern in excludes)


def stop_at_unreadable(error: OSError) -> None:
    raise error


def project_entries(root: Path, excludes: Sequence[str], skipped: list[str]) -> Iterator[Path]:
    """Yield files and links. Note other repositories and excluded folders in `skipped` instead of entering them."""
    for directory, folders, files in os.walk(root, onerror=stop_at_unreadable):
        base = Path(directory)
        kept: list[str] = []
        for name in sorted(folders):
            folder = base / name
            if folder.is_symlink():
                yield folder
            elif name != ".git":
                relative = f"{folder.relative_to(root).as_posix()}/"
                if os.path.lexists(folder / ".git") or is_excluded(relative, excludes):
                    skipped.append(relative)
                else:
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
    if relative.rsplit("/", 1)[-1] in (*NAMES, OVERRIDE):
        return True
    return in_rules_folder(f"{relative}/") and (relative.endswith(".md") or relative.endswith("/rules"))


def is_ignored(root: Path, name: str) -> bool:
    """Say whether Git ignores a path, which is then often missing in a fresh clone."""
    # A missing folder matches a pattern such as `.cache/` only with its last slash, which a Path would drop.
    command = ["git", "-C", str(root), "check-ignore", "-q", "--", name]
    try:
        return subprocess.run(command, check=False, capture_output=True).returncode == 0
    except OSError:  # Git is not installed.
        return False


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
        name = span.strip().removeprefix("@")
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
        if looks_like_path and not is_ignored(root, name):
            yield Finding(False, "missing-path", document.relative, f"`{name}` does not exist")


def check_imports(document: Document) -> Iterator[Finding]:
    """Check that each import leads to a file, and that no agent but Claude Code needs it."""
    for name, missing in real_imports(document):
        if missing:
            yield Finding(True, "broken-import", document.relative, f"@{name} does not exist")
        elif document.path.name == "AGENTS.md":
            detail = f"only Claude Code loads the text of @{name}, and other agents see just its path"
            yield Finding(False, "import", document.relative, detail)


def check_rule(document: Document) -> Iterator[Finding]:
    """Check what makes a rule load in every Claude Code session."""
    if not has_paths_field(document.text):
        yield Finding(False, "always-loaded", document.relative, "no `paths` field, so it loads in every session")
        return
    for name, missing in real_imports(document):
        if not missing:
            detail = f"@{name} loads in every session, although the rule has `paths`"
            yield Finding(False, "always-loaded", document.relative, detail)


def check_pair(folder: Path, relative: str) -> Iterator[Finding]:
    """Check an AGENTS.md and a CLAUDE.md that stand side by side as two files."""
    agents, claude = folder / "AGENTS.md", folder / "CLAUDE.md"
    if not (agents.is_file() and claude.is_file()) or agents.samefile(claude):
        return
    agents_text = agents.read_text(encoding="utf-8", errors="replace")
    claude_text = claude.read_text(encoding="utf-8", errors="replace")
    if leads_to(claude, agents):
        if claude_text.strip() not in ("@AGENTS.md", "@./AGENTS.md"):
            yield Finding(False, "extra-lines", relative, "only Claude Code gets its lines beside the import")
        return
    if agents_text == claude_text:
        yield Finding(False, "copy", relative, "a copy of the AGENTS.md beside it, so the two can drift apart")
    else:
        yield Finding(True, "different", relative, "differs from the AGENTS.md beside it, and agents read only one")


def check_loading(documents: Sequence[Document], root: Path) -> Iterator[Finding]:
    """Check that Claude Code and Codex get the files."""
    claude_files = [root / name for name in ("CLAUDE.md", ".claude/CLAUDE.md", "CLAUDE.local.md")]
    claude_files = [path for path in claude_files if path.is_file()]
    agents = root / "AGENTS.md"
    hidden = agents.is_file() and claude_files and not (root / "CLAUDE.md").is_file()
    if hidden and not any(leads_to(path, agents) for path in claude_files):
        hiding = claude_files[0].relative_to(root).as_posix()
        yield Finding(True, "not-loaded", "AGENTS.md", f"Claude Code skips it, because {hiding} exists")
    entry = root / "AGENTS.md" if (root / "AGENTS.md").is_file() else root / "CLAUDE.md"
    entry_text = entry.read_text(encoding="utf-8", errors="replace") if entry.is_file() else ""
    first = claude_files[0].relative_to(root).as_posix() if claude_files else ""
    if first and first != "CLAUDE.local.md" and not agents.is_file():
        yield Finding(False, "not-loaded", first, "the root has no AGENTS.md, so Codex gets no instructions")

    for document in documents:
        folder = document.path.parent
        if document.is_rule:
            if ".agents/rules/" in document.relative:
                before, _, name = document.relative.rpartition(".agents/rules/")
                linked = root / f"{before}.claude/rules/{name}"
                if not linked.is_file():
                    detail = f"Claude Code does not load it, because {before}.claude/rules does not lead to it"
                    yield Finding(True, "not-loaded", document.relative, detail)
                elif not leads_to(linked, document.path) and linked.read_bytes() != document.path.read_bytes():
                    detail = f"differs from {before}.claude/rules/{name}, which Claude Code loads instead"
                    yield Finding(True, "different", document.relative, detail)
        elif folder in (root, root / ".claude"):
            continue
        elif document.path.name == "AGENTS.md" and claude_files and not (folder / "CLAUDE.md").exists():
            detail = "Claude Code does not load it, because the root has a CLAUDE.md and this folder has none"
            yield Finding(True, "not-loaded", document.relative, detail)
        if document.path.name == "CLAUDE.md" and (folder / "AGENTS.md").is_file():
            continue
        if document.relative not in entry_text:
            detail = f"the root {entry.name} does not name it, so an agent that loads only the root file misses it"
            yield Finding(False, "not-named", document.relative, detail)


def check(root: Path, excludes: Sequence[str]) -> tuple[int, list[Finding], list[str]]:
    """Return the number of instruction files, everything that is wrong with them, and the skipped folders."""
    skipped: list[str] = []
    findings: list[Finding] = []
    documents: list[Document] = []
    pair_folders: set[Path] = set()
    for path in project_entries(root, excludes, skipped):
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
            elif root not in path.resolve().parents:
                detail = "leads out of the project, so an edit changes it for other projects too"
                findings.append(Finding(False, "outside", relative, detail))
            continue
        if path.name == OVERRIDE:
            detail = "Codex reads it instead of the AGENTS.md in the same folder"
            findings.append(Finding(False, "override", relative, detail))
        text = path.read_text(encoding="utf-8", errors="replace")
        documents.append(Document(path, relative, text, in_rules_folder(relative)))

    for folder in sorted(pair_folders):
        findings += check_pair(folder, (folder / "CLAUDE.md").relative_to(root).as_posix())
    findings += check_loading(documents, root)
    for document in documents:
        findings += check_references(document, root)
        findings += check_imports(document)
        if document.is_rule:
            findings += check_rule(document)
        lines = len(document.text.splitlines())
        if lines > MAX_LINES:
            findings.append(Finding(False, "long", document.relative, f"{lines} lines, more than {MAX_LINES}"))
    findings.sort(key=lambda finding: (not finding.error, finding.path, finding.kind))
    return len(documents), findings, skipped


def describe_skipped(skipped: Sequence[str]) -> str:
    """Name each skipped folder, or only the shared name of several, such as `fixtures/`."""
    by_name: dict[str, list[str]] = {}
    for folder in skipped:
        by_name.setdefault(f"{Path(folder).name}/", []).append(folder)
    return ", ".join(
        folders[0] if len(folders) == 1 else f"{len(folders)} folders {name}"
        for name, folders in sorted(by_name.items())
    )


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="check-agent-context.py",
        allow_abbrev=False,
        description="Find broken references in AGENTS.md, CLAUDE.md, and rule files, and files that agents do not load.",
        epilog="Changes nothing. Ends with 0 without errors, 1 with errors, and 2 if it could not run."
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

    try:
        count, findings, skipped = check(options.root.resolve(), (*DEFAULT_EXCLUDES, *options.exclude))
    except OSError as error:
        print(f"check-agent-context.py: cannot read {error.filename}: {error.strerror}", file=sys.stderr)
        return EXIT_USAGE
    for finding in findings:
        print(f"{'error' if finding.error else 'warning'}: {finding.path}: {finding.kind}: {finding.detail}")
    if skipped:
        print(f"Skipped, so not checked: {describe_skipped(skipped)}")
    errors = sum(finding.error for finding in findings)
    if count or findings:
        print(f"Checked {count} instruction files: {errors} errors, {len(findings) - errors} warnings.")
    else:
        print("Found no AGENTS.md, CLAUDE.md, or rule file.")
    return EXIT_ERRORS if errors else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
