#!/usr/bin/env python3
"""Report instruction files that lost their evidence, or grew past budget.

Instruction files load on every session, so their size is a recurring cost and
their oldest rules are the first a model stops reading. The always-loaded instruction file is the `AGENTS.md`
or `CLAUDE.md` an agent loads in every session. Accretion is invisible to any
per-addition test, because every passage was justified on the day it arrived. This measures the file rather than the edit. The size ceiling is a
non-blocking advisory: instruction quality outweighs brevity, so an oversize
file is reported as a warning and never fails the run. So is the area check,
which asks an over-budget root file to hand text about its largest top-level
directories to their own instruction files. The evidence checks (dangling links,
orphaned findings) are what fail it.

Stdlib only, so the skill stays portable: no package manager, no repository
commands, and no assumption that the tree is a Git checkout.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import sys
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import NamedTuple

DEFAULT_BUDGET = 2000
DEFAULT_EVIDENCE_DIR = "docs/findings"
DEFAULT_NAMES = ("AGENTS.md", "CLAUDE.md")

# Filenames treated as the evidence directory's own index, covering both common
# conventions. Only a file directly inside the evidence directory qualifies.
INDEX_NAMES = ("README.md", "index.md")

# Directories whose instruction files are payloads the repository stores rather
# than context it obeys. Evaluation transcripts and test fixtures both contain
# realistic AGENTS.md files that must not be measured. The scratch directory
# holds task artefacts and cloned repositories, so it grows instruction files
# the repository never obeys; it is untracked, which is why walking the
# filesystem sees what a git-aware scan would not.
DEFAULT_EXCLUDES = (
    "*/fixtures/*",
    "*/testdata/*",
    "*/evaluations/*",
    "*/node_modules/*",
    "*/vendor/*",
    "*/.git/*",
    "*/.scratch/*",
)

# A path inside a directory: the directory name, a slash, then more path. A leading
# `./` is allowed; `../`, URLs, and deeper segments are not the root's own areas.
AREA_PATH = re.compile(r"(?<![\w./~-])(?:\./)?([A-Za-z0-9_][\w.-]*)/(?=[\w{<*])")
AREA_LINE_THRESHOLD = 3

ISO_DATE = re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")
DATED_HINT = "A dated line is fine when it records a decision; move a measurement or incident to the evidence file."

EXIT_OK = 0
EXIT_FINDINGS = 1
EXIT_USAGE = 2


class Config(NamedTuple):
    """Resolved options for one run.

    Attributes:
        root: Repository root the scan is relative to.
        budget: Word ceiling applied to any file without an override.
        budget_for: Per-file ceilings, keyed by root-relative POSIX path.
        evidence_dir: Root-relative directory holding the evidence files.
        names: Instruction filenames to treat as context.
        excludes: Glob patterns matched against "/<root-relative path>".
    """

    root: Path
    budget: int
    budget_for: dict[str, int]
    evidence_dir: str
    names: tuple[str, ...]
    excludes: tuple[str, ...]


class Finding(NamedTuple):
    """One reported problem.

    Attributes:
        kind: Machine-readable category, also the first output column.
        path: Root-relative path the finding belongs to.
        detail: Human-readable specifics.
    """

    kind: str
    path: str
    detail: str


REFERENCE_DEFINITION = re.compile(r"^ {0,3}\[([^\]\n]+)\]:\s*(?:<([^>\n]+)>|(\S+))")
REFERENCE_LINK = re.compile(r"(?<!!)\[([^\[\]\n]+)\](?:[ \t]*\[([^\[\]\n]*)\])?")
CODE_SPAN = re.compile(r"(`+)(.*?)\1(?!`)")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def _reference_label(label: str) -> str:
    """Apply Markdown's case-insensitive, whitespace-normalized label matching."""
    return " ".join(label.split()).casefold()


def _routing_text(text: str) -> str:
    """Expand used reference links while keeping code and definitions out of routes."""
    lines: list[str] = []
    fence = ""
    for line in text.splitlines():
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence):
                fence = ""
            lines.append("")
        elif marker:
            fence = marker[1]
            lines.append("")
        else:
            lines.append(line)
    definitions: dict[str, str] = {}
    for line in lines:
        if match := REFERENCE_DEFINITION.match(line):
            definitions.setdefault(_reference_label(match[1]), match[2] or match[3])

    def expand(match: re.Match[str]) -> str:
        if match.string[match.end() :].startswith("("):
            return match[0]
        label = match[1] if match[2] in (None, "") else match[2]
        destination = definitions.get(_reference_label(label))
        return f"[{match[1]}]({destination})" if destination else match[0]

    prepared: list[str] = []
    for line in lines:
        if REFERENCE_DEFINITION.match(line):
            prepared.append("")
            continue
        pieces: list[str] = []
        start = 0
        for code in CODE_SPAN.finditer(line):
            pieces.append(REFERENCE_LINK.sub(expand, line[start : code.start()]))
            # Routing tables also deliberately accept a lone backticked document path.
            literal = code[0] if re.fullmatch(r"`[^`\s]+\.md`", code[0]) else " " * len(code[0])
            pieces.append(literal)
            start = code.end()
        pieces.append(REFERENCE_LINK.sub(expand, line[start:]))
        prepared.append("".join(pieces))
    return "\n".join(prepared)


def _inside_nested_repository(path: Path, root: Path) -> bool:
    """Keep a chosen repository separate from nested checkouts and linked worktrees."""
    current = path.resolve()
    root = root.resolve()
    if not current.is_relative_to(root):
        return False
    while current != root:
        if os.path.lexists(current / ".git"):
            return True
        current = current.parent
    return False


def _repository_files(root: Path, excludes: tuple[str, ...]) -> Iterator[Path]:
    """Walk owned files without entering excluded directories or nested repositories."""
    for directory, names, filenames in os.walk(root):
        base = Path(directory)
        names[:] = [
            name
            for name in names
            if name != ".git"
            and not os.path.lexists(base / name / ".git")
            and not any(
                fnmatch.fnmatch(f"/{(base / name).relative_to(root).as_posix()}/", pattern) for pattern in excludes
            )
        ]
        for name in filenames:
            path = base / name
            relative = path.relative_to(root).as_posix()
            if not any(fnmatch.fnmatch(f"/{relative}", pattern) for pattern in excludes):
                yield path


def iter_context_files(config: Config) -> Iterator[tuple[str, Path]]:
    """Yield (root-relative path, path) for each instruction file to measure.

    Files are discovered rather than listed, so a new nested instruction file
    is covered the day it appears. Symlinks are skipped: the CLAUDE.md beside an
    AGENTS.md is usually a link to it, and counting both would double its cost.
    """
    for path in sorted(_repository_files(config.root, config.excludes)):
        if path.name not in config.names:
            continue
        if path.is_symlink() or not path.is_file():
            continue
        relative = path.relative_to(config.root).as_posix()
        if any(fnmatch.fnmatch(f"/{relative}", pattern) for pattern in config.excludes):
            continue
        yield relative, path


def evidence_links(text: str, evidence_dir: str) -> list[str]:
    """Return each distinct reference to an evidence file, in source order.

    Matches prose links and index-table cells alike, because both break the same
    way. A leading `../` run is kept so the reference resolves against the
    referring file's own directory. The single-file form, such as
    `docs/findings.md` beside a `docs/findings/` default, counts too, because the
    templates route to it before the evidence outgrows one file.
    """
    pattern = re.compile(rf"((?:\.\./)*{re.escape(evidence_dir)}(?:/[\w.\-]+\.md|\.md(?![\w-])))")
    seen: dict[str, None] = {}
    for match in pattern.findall(_routing_text(text)):
        seen.setdefault(match, None)
    return list(seen)


MARKDOWN_LINK_DESTINATION = re.compile(r"\]\(<?([^)\s>#]+\.md)(?:#[^)\s>]*)?>?(?:\s[^)]*)?\)")


def folder_relative_evidence_links(text: str, path: Path, config: Config) -> list[str]:
    """Return Markdown links that reach the evidence from the file's own folder without naming its path.

    A nested instruction file links the way it renders, so `docs/AGENTS.md` writes `findings/thing.md` for
    `docs/findings/thing.md`. The textual match in `evidence_links` cannot see that form.
    """
    evidence_root = (config.root / config.evidence_dir).resolve()
    single_file = evidence_root.with_suffix(".md")
    seen: dict[str, None] = {}
    for match in MARKDOWN_LINK_DESTINATION.finditer(_routing_text(text)):
        destination: str = match[1]
        if "://" in destination:
            continue
        target = (path.parent / destination).resolve()
        if target == single_file or target.is_relative_to(evidence_root):
            seen.setdefault(destination, None)
    return list(seen)


def check_links(relative: str, path: Path, text: str, config: Config, referenced: set[str]) -> list[Finding]:
    """Resolve every evidence reference in one file, recording what it points at."""
    findings: list[Finding] = []
    references = dict.fromkeys(evidence_links(text, config.evidence_dir))
    references.update(dict.fromkeys(folder_relative_evidence_links(text, path, config)))
    for reference in references:
        target = (path.parent / reference).resolve()
        try:
            resolved = target.relative_to(config.root.resolve()).as_posix()
        except ValueError:
            findings.append(Finding("escapes", relative, f"{reference} resolves outside the root"))
            continue
        if _inside_nested_repository(target, config.root):
            continue
        referenced.add(resolved)
        if not target.is_file():
            findings.append(Finding("dangling", relative, reference))
    return findings


def check_budget(relative: str, text: str, config: Config) -> list[Finding]:
    """Compare a file's word count against its ceiling.

    `str.split` counts markup and fenced code too, so this is a proxy. It is
    monotonic in the quantity that matters, which is enough for a ceiling.
    """
    words = len(text.split())
    limit = config.budget_for.get(relative, config.budget)
    if words > limit:
        return [Finding("oversize", relative, f"{words} words, budget {limit}")]
    return []


def check_dates(relative: str, text: str) -> list[Finding]:
    """Report ISO dates, which usually mark a measurement that belongs elsewhere.

    Deliberately has no allowlist. A date fixing a rule's origin is legitimate, a
    date recording a measurement is not, and no regex separates them. An inert
    allowlist nobody prunes would be worse than a warning somebody reads.
    """
    return [
        Finding("dated", relative, str(number))
        for number, line in enumerate(text.splitlines(), 1)
        if ISO_DATE.search(line)
    ]


def check_areas(relative: str, text: str, config: Config) -> list[Finding]:
    """Report the top-level directories an over-budget root file describes on several lines.

    A root file within its budget keeps its area text: a few lines do not earn a
    file of their own. Past the budget, the largest areas move first, so the
    warnings are ordered by line count. A directory counts when it exists, is not excluded or
    hidden, and at least `AREA_LINE_THRESHOLD` lines of the root file name a
    path inside it. A path to an instruction file is a link, not area text, so
    it does not count. The area's own instruction file does not silence the
    warning: the lines still cost every session until they move into it. Only
    the root file is measured: a nested file naming paths is already scoped.

    Args:
        relative: Root-relative path of the file being measured.
        text: The file's content.
        config: Resolved options for this run.
    """
    if "/" in relative or len(text.split()) <= config.budget_for.get(relative, config.budget):
        return []
    instruction_path = re.compile(r"[\w./-]*/(?:" + "|".join(re.escape(name) for name in config.names) + r")(?![\w.-])")
    lines_per_area: dict[str, int] = {}
    for line in text.splitlines():
        for area in set(AREA_PATH.findall(instruction_path.sub(" ", line))):
            lines_per_area[area] = lines_per_area.get(area, 0) + 1
    findings: list[Finding] = []
    for area, count in sorted(lines_per_area.items(), key=lambda item: (-item[1], item[0])):
        directory = config.root / area
        if count < AREA_LINE_THRESHOLD or not directory.is_dir():
            continue
        if any(fnmatch.fnmatch(f"/{area}/", pattern) for pattern in config.excludes):
            continue
        if any(os.path.lexists(directory / name) for name in config.names):
            move = f"move them into {area}/AGENTS.md"
        else:
            move = f"move them to {area}/AGENTS.md with a CLAUDE.md symlink"
        findings.append(
            Finding(
                "area",
                relative,
                f"`{area}/` is described in {count} lines of {relative}; {move}, and link it from the root.",
            )
        )
    return findings


def index_links(text: str) -> list[tuple[str, bool]]:
    """Return each distinct reference in an index, in source order, marked literal or not.

    An index sits beside what it lists, so it names its entries relatively:
    `[thing.md](thing.md)` rather than the full root-relative path an instruction
    file must use. Markdown links and backticked paths are collected alike,
    because an index table commonly uses either; the flag says which it was.
    """
    pattern = re.compile(r"\[[^\]]*\]\(([^)#\s]+\.md)(?:#[^)]*)?\)|`([^`\s]+\.md)`")
    seen: dict[tuple[str, bool], None] = {}
    for link, literal in pattern.findall(_routing_text(text)):
        seen.setdefault((link, False) if link else (literal, True), None)
    return list(seen)


def resolve_index_reference(reference: str, literal: bool, path: Path, config: Config) -> Path:
    """Resolve one index entry the way its reader would.

    A Markdown link resolves from the index, as it renders, so a link that only
    works from the root is broken and reported. A backticked path is not a link,
    and writing the root-relative path there is the obvious alternative, so it
    may resolve from either place. The index-relative reading wins, and is what a
    dangling report names.
    """
    candidate = (path.parent / reference).resolve()
    if candidate.is_file() or not literal:
        return candidate
    fallback = (config.root / reference).resolve()
    return fallback if fallback.is_file() else candidate


def check_index(relative: str, path: Path, text: str, config: Config, referenced: set[str]) -> list[Finding]:
    """Resolve one index's entries, recording the evidence files it reaches.

    Only references landing inside the evidence directory count. An index may
    cite anything it likes; only its evidence entries make a file reachable.
    """
    findings: list[Finding] = []
    evidence_root = (config.root / config.evidence_dir).resolve()
    for reference, literal in index_links(text):
        target = resolve_index_reference(reference, literal, path, config)
        if _inside_nested_repository(target, config.root):
            continue
        if evidence_root not in target.parents:
            continue
        resolved = target.relative_to(config.root.resolve()).as_posix()
        referenced.add(resolved)
        if not target.is_file():
            findings.append(Finding("dangling", relative, reference))
    return findings


def iter_index_files(config: Config) -> Iterator[tuple[str, Path]]:
    """Yield (root-relative path, path) for the evidence directory's own index."""
    evidence_root = config.root / config.evidence_dir
    if _inside_nested_repository(evidence_root, config.root):
        return
    for name in INDEX_NAMES:
        path = evidence_root / name
        if path.is_file():
            yield path.relative_to(config.root).as_posix(), path


def follow_index_hop(config: Config, referenced: set[str]) -> list[Finding]:
    """Extend `referenced` with what a routed evidence index points at.

    An instruction file arrives without being asked for; an index does not, so
    allowing a hop through one trades guaranteed presence for a followed link.
    Exactly one hop is allowed, and only from an index an instruction file
    already routes to, which keeps the weakening self-correcting: delete that
    route and everything the index carried reverts to orphaned.

    The always-loaded file should therefore keep symptoms an agent meets while
    already in trouble, and leave the ones it looks up deliberately to the index.

    Args:
        config: Resolved options for this run.
        referenced: Evidence paths seen so far; extended in place.

    Returns:
        Findings raised by the index's own links, attributed to the index.
    """
    findings: list[Finding] = []
    # Snapshot the instruction files' own routes, so an index another index
    # names never becomes a second hop.
    routed = frozenset(referenced)
    for relative, path in iter_index_files(config):
        if relative not in routed:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            findings.append(Finding("unreadable", relative, str(error)))
            continue
        findings.extend(check_index(relative, path, text, config, referenced))
    return findings


def check_orphans(config: Config, referenced: set[str]) -> list[Finding]:
    """Report evidence files nothing reaches.

    Reachable means named by an instruction file, or by an evidence index that an
    instruction file itself names. An unindexed file is unreachable at need
    regardless of how good its contents are.
    """
    evidence_root = config.root / config.evidence_dir
    if not evidence_root.is_dir() or _inside_nested_repository(evidence_root, config.root):
        return []
    findings: list[Finding] = []
    for path in sorted(evidence_root.glob("*.md")):
        relative = path.relative_to(config.root).as_posix()
        if relative not in referenced:
            findings.append(Finding("orphaned", relative, "no instruction file or index reaches it"))
    return findings


def run_checks(config: Config) -> tuple[list[Finding], list[Finding], int]:
    """Scan the tree.

    Returns:
        Failing findings, advisory warnings (oversize, dated lines, and area text in the root), and the
        number of files measured.
    """
    findings: list[Finding] = []
    warnings: list[Finding] = []
    referenced: set[str] = set()
    checked = 0

    for relative, path in iter_context_files(config):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            findings.append(Finding("unreadable", relative, str(error)))
            continue
        checked += 1
        findings.extend(check_links(relative, path, text, config, referenced))
        warnings.extend(check_budget(relative, text, config))
        warnings.extend(check_dates(relative, text))
        warnings.extend(check_areas(relative, text, config))

    findings.extend(follow_index_hop(config, referenced))
    findings.extend(check_orphans(config, referenced))
    return findings, warnings, checked


def parse_budget_override(value: str) -> tuple[str, int]:
    """Parse one `PATH=N` override, rejecting anything ambiguous."""
    path, separator, count = value.partition("=")
    if not separator or not path:
        raise argparse.ArgumentTypeError(f"expected PATH=N, got {value!r}; for example AGENTS.md=2400")
    try:
        return path, int(count)
    except ValueError:
        raise argparse.ArgumentTypeError(f"budget for {path!r} must be an integer, got {count!r}") from None


def build_parser() -> argparse.ArgumentParser:
    """Construct the command-line interface."""
    parser = argparse.ArgumentParser(
        prog="check-agent-context.py",
        description=("Report instruction files that lost their evidence, or grew past budget."),
        epilog=(
            "Findings: dangling (an evidence link that does not resolve), "
            "orphaned (an evidence file nothing reaches), "
            "escapes (a link leaving the root), unreadable. An evidence file "
            "counts as reached when an instruction file names it, or when "
            f"{' or '.join(INDEX_NAMES)} in the evidence directory does and an "
            "instruction file names that index. Oversize files, dated lines, and "
            f"area text in the root file (area: {AREA_LINE_THRESHOLD} or more lines naming paths "
            "inside one top-level directory, links to instruction files excluded) "
            "are reported as warnings and never fail the run; area text is reported only when the root file is "
            "over its budget, largest area first. "
            f"{DATED_HINT} "
            "Exit 0 clean, 1 findings, 2 bad invocation. "
            "Example: check-agent-context.py . --budget-for AGENTS.md=2400"
        ),
    )
    parser.add_argument("root", nargs="?", default=".", help="repository root (default: .)")
    parser.add_argument(
        "--budget",
        type=int,
        default=DEFAULT_BUDGET,
        help=f"word ceiling per instruction file (default: {DEFAULT_BUDGET})",
    )
    parser.add_argument(
        "--budget-for",
        action="append",
        default=[],
        metavar="PATH=N",
        type=parse_budget_override,
        help="ceiling for one file; repeatable",
    )
    parser.add_argument(
        "--evidence-dir",
        default=DEFAULT_EVIDENCE_DIR,
        help=f"directory holding evidence files (default: {DEFAULT_EVIDENCE_DIR})",
    )
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        metavar="GLOB",
        help="skip matching paths, in addition to the built-in defaults; repeatable",
    )
    parser.add_argument(
        "--names",
        default=",".join(DEFAULT_NAMES),
        help=f"instruction filenames (default: {','.join(DEFAULT_NAMES)})",
    )
    parser.add_argument("--json", action="store_true", help="emit machine-readable output on stdout")
    return parser


def report_text(findings: Sequence[Finding], warnings: Sequence[Finding], checked: int) -> None:
    """Write the human-readable report to stdout."""
    for finding in findings:
        print(f"{finding.kind:<10} {finding.path}: {finding.detail}")
    for warning in warnings:
        print(f"{warning.kind:<10} {warning.path}:{warning.detail}")
    if any(warning.kind == "dated" for warning in warnings):
        print(DATED_HINT)
    print(
        f"\n{checked} instruction file(s) checked, {len(findings)} finding(s), "
        f"{len(warnings)} advisory warning(s) to review"
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point. See module docstring for the contract."""
    args = build_parser().parse_args(argv)

    root = Path(args.root)
    if not root.is_dir():
        print(f"error: not a directory: {args.root}", file=sys.stderr)
        return EXIT_USAGE

    config = Config(
        root=root,
        budget=args.budget,
        budget_for=dict(args.budget_for),
        evidence_dir=args.evidence_dir.strip("/"),
        names=tuple(n.strip() for n in args.names.split(",") if n.strip()),
        excludes=DEFAULT_EXCLUDES + tuple(args.exclude),
    )
    if not config.names:
        print("error: --names resolved to nothing", file=sys.stderr)
        return EXIT_USAGE

    findings, warnings, checked = run_checks(config)

    if args.json:
        print(
            json.dumps(
                {
                    "checked": checked,
                    "findings": [f._asdict() for f in findings],
                    "warnings": [w._asdict() for w in warnings],
                },
                indent=2,
            )
        )
    else:
        report_text(findings, warnings, checked)

    if findings:
        print(
            "Relocate evidence into the evidence directory and index it by symptom, then re-run.",
            file=sys.stderr,
        )
        return EXIT_FINDINGS
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
