"""Where an agent could have learned each in-repository Markdown path before it read it.

For every read of a Markdown document inside the session's repository, this module collects
each earlier piece of context that names the document's path, and records the kind of the
latest one as `SourceKind`. Every read becomes a row; `FirstRead.first_read` marks the first
read of a document in its session, which is the one the totals count. The module reports
counts only: whether a session followed its instruction files well is a judgement this tree
does not make.

It needs a session read in context mode, and it reads the repository tree itself: whether a
document exists, where its work tree is, and which instruction file the repository holds.
`just sessions-first-reads` runs it over the whole history. The rules where the two harnesses differ are in
`HARNESS_RULES`, and the totals carry them as provenance.
"""

from __future__ import annotations

import enum
import functools
import json
import os
import subprocess
from collections import Counter
from collections.abc import Callable, Iterable, Iterator
from datetime import datetime
from pathlib import Path

import attrs

from sessionlib.discovery import work_tree_root
from sessionlib.events import CallClass, Event, Kind, Origin, Session
from sessionlib.private_files import make_private_dir, write_private_text

FLOOR_NAMES = ("AGENTS.md", "CLAUDE.md")
# Text a client generated rather than a person typed, beyond what the readers already flag.
MACHINE_TEXT_PREFIXES = ("<", "Base directory")

# Reads the instruction file a session saw for a repository root, or "" when it has none.
FloorText = Callable[[Path, Session], str]


class SourceKind(enum.StrEnum):
    """Where a document's path was visible before the read."""

    # The repository's AGENTS.md or CLAUDE.md, which counts as the earliest source, or a
    # harness's own injected copy of it.
    FLOOR = "floor"
    # The output of an earlier read of another Markdown file.
    DOC = "doc"
    # The output of a search or listing call that was not already looking for the path.
    SEARCH = "search"
    # The output of a version-control command, where the reader distinguishes one.
    VCS = "vcs"
    # Text a person typed, and a subagent's first instruction. A path either one named is
    # given to the agent, not discovered by it.
    USER = "user"
    BRIEF = "brief"
    INJECTED = "injected"
    SUMMARY = "summary"
    ASSISTANT = "assistant"
    OTHER = "other"
    # No earlier context named the path.
    NONE = "none"


GIVEN_KINDS = frozenset({SourceKind.USER, SourceKind.BRIEF})
_CALL_SOURCE = {
    CallClass.SEARCH: SourceKind.SEARCH,
    CallClass.VCS: SourceKind.VCS,
    CallClass.OTHER: SourceKind.OTHER,
}
_ORIGIN_SOURCE = {
    Origin.SUMMARY: SourceKind.SUMMARY,
    Origin.INSTRUCTIONS: SourceKind.FLOOR,
    Origin.INJECTED: SourceKind.INJECTED,
}


@attrs.frozen
class HarnessRules:
    """The rules that differ by harness.

    `assistant_is_source`: Codex narrates its next command in assistant messages that can name
    a path; Claude Code's are not counted. `brief_skips_injected`: a
    Codex subagent's first message is often injected environment text, so its brief is the
    first message a person or parent wrote, while Claude Code's brief is its first message.
    `reads_from_shell_arguments`: a Claude Code read is one tool operand, an absolute path that
    counts while its directory exists, and any Markdown read's output is a document. A Codex
    read is a path found in shell arguments: it is resolved against the session's directory,
    must exist, and its call's output counts as a document only when it read a counted one.
    `excluded_dirs`: top-level directories whose documents are not counted. Codex's
    `.agents` also drops repository rules that Claude Code's count keeps, so the two totals are
    not comparable there. Changing a rule breaks comparison with totals from before.
    """

    assistant_is_source: bool
    brief_skips_injected: bool
    reads_from_shell_arguments: bool
    excluded_dirs: frozenset[str]


HARNESS_RULES = {
    "claude": HarnessRules(
        assistant_is_source=False,
        brief_skips_injected=False,
        reads_from_shell_arguments=False,
        excluded_dirs=frozenset({".scratch", ".git", "node_modules"}),
    ),
    "codex": HarnessRules(
        assistant_is_source=True,
        brief_skips_injected=True,
        reads_from_shell_arguments=True,
        excluded_dirs=frozenset({".scratch", ".git", ".agents"}),
    ),
}


@attrs.frozen
class FirstRead:
    """One read of an in-repository Markdown document, and where its path was visible before."""

    session: str
    harness: str
    project: str
    doc: str
    seen: tuple[SourceKind, ...]
    last: SourceKind
    first_read: bool
    subagent: bool
    started: str | None

    @property
    def discovered(self) -> bool:
        """A first read whose path no person or brief had named."""
        return self.first_read and not GIVEN_KINDS.intersection(self.seen)


@attrs.frozen
class CountedDoc:
    """A read document this module counts, and the work tree it belongs to."""

    path: Path
    root: Path


@attrs.frozen
class _Source:
    """One piece of earlier context: an event's text, with what is known about where it came from.

    `doc` is the document a read call returned, against which relative links resolve.
    `call_input` is the text of the call that produced the output, which tells a search that
    was looking for a path from one that turned it up.
    """

    kind: SourceKind
    text: str
    doc: Path | None = None
    call_input: str = ""


def _rules(harness: str) -> HarnessRules:
    try:
        return HARNESS_RULES[harness]
    except KeyError:
        known = ", ".join(sorted(HARNESS_RULES))
        raise ValueError(f"no first-read rules for harness {harness!r}; known: {known}") from None


def _started(session: Session) -> str | None:
    return next((event.ts for event in session.events if event.ts), None)


def session_root(session: Session, excludes: Iterable[str] = ()) -> Path | None:
    """The repository a session worked in, or None when it is excluded or has no repository.

    A session started in the home directory is skipped even when the home directory is a
    repository: its reads belong to no single project.
    """
    if not session.cwd or any(fragment in session.cwd for fragment in excludes):
        return None
    root = work_tree_root(Path(session.cwd))
    if root is None or root == Path.home():
        return None
    return root


def current_floor(root: Path, _session: Session) -> str:
    """The instruction file the repository holds now."""
    for name in FLOOR_NAMES:
        candidate = root / name
        if candidate.exists():
            return candidate.read_text(encoding="utf-8", errors="replace")
    return ""


def floor_at_session_start(root: Path, session: Session) -> str:
    """The instruction file as committed when the session started, for a before/after count.

    Uncommitted edits are invisible here, and a session with no timestamp falls back to
    today's file, because no commit can be chosen for it.
    """
    started = _started(session)
    if started is None:
        return current_floor(root, session)
    return _committed_floor(root, started)


_SYMLINK_MODE = "120000"


class GitError(RuntimeError):
    """A git command failed for a reason other than a missing commit or file."""


@functools.cache
def _committed_floor(root: Path, started: str) -> str:
    """The first instruction file committed at the last commit before `started`.

    A repository with no commits, or none before the session, has no instruction file to
    compare. A committed symlink is followed one hop inside the repository, as reading the
    checked-out file would follow it.
    """
    if not _git_succeeds(root, "rev-parse", "--quiet", "--verify", "HEAD"):
        return ""
    revision = _git(root, "log", "-1", f"--before={started}", "--format=%H").strip()
    if not revision:
        return ""
    for name in FLOOR_NAMES:
        entry = _git(root, "ls-tree", revision, "--", name).split()
        if not entry:
            continue
        path = name
        if entry[0] == _SYMLINK_MODE:
            target = _git(root, "show", f"{revision}:{name}").strip()
            path = os.path.normpath(target)
            if path.startswith("..") or not _git(root, "ls-tree", revision, "--", path):
                continue
        return _git(root, "show", f"{revision}:{path}")
    return ""


def _git_succeeds(root: Path, *args: str) -> bool:
    return _run_git(root, *args).returncode == 0


def _git(root: Path, *args: str) -> str:
    """A git command's output, raising `GitError` with git's own message when it fails."""
    result = _run_git(root, *args)
    if result.returncode != 0:
        raise GitError(f"git {' '.join(args)} failed in {root}: {result.stderr.strip()}")
    return result.stdout


def _run_git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    # Committed text is UTF-8 by convention but not by guarantee; one bad byte must not cost
    # the run, as `current_floor` already decides for the checked-out file.
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def _mentions(text: str, target: Path, root: Path, source_doc: Path | None) -> bool:
    """Whether `text` names `target` by root-relative or absolute path, or by a relative link."""
    if not text or root not in target.parents:
        return False
    if str(target.relative_to(root)) in text or str(target) in text:
        return True
    if source_doc is None:
        return False
    link = os.path.relpath(target, source_doc.parent)
    return f"({link})" in text or f"]({link}#" in text or f"`{link}`" in text


def _is_skill_file(path: Path, root: Path) -> bool:
    """A skill package's own files are reached through the skill, not through routes."""
    return path.name == "SKILL.md" or any(
        (parent / "SKILL.md").exists() for parent in path.parents if root in parent.parents
    )


def _counted_doc(raw: str, cwd: Path, root: Path, rules: HarnessRules) -> CountedDoc | None:
    """The document a read of `raw` names, when it is one this module counts."""
    path = Path(raw)
    if rules.reads_from_shell_arguments:
        path = (path if path.is_absolute() else cwd / path).resolve()
        if not path.exists():
            return None
    elif not path.parent.exists():
        return None
    if path.name in FLOOR_NAMES:
        return None
    doc_root = work_tree_root(path.parent)
    if doc_root is None or not (doc_root == root or root in doc_root.parents):
        return None
    top = path.relative_to(doc_root).parts[0]
    if top in rules.excluded_dirs or _is_skill_file(path, doc_root):
        return None
    return CountedDoc(path=path, root=doc_root)


def _text_kind(event: Event, rules: HarnessRules, *, brief_pending: bool) -> SourceKind:
    """The kind of a USER or CONTEXT event's text.

    `brief_pending` is true until a subagent's brief has been seen. Claude Code's brief is the
    subagent's first message whatever it says; Codex's is its first message a person or
    parent wrote, after any injected environment text (`HarnessRules.brief_skips_injected`).
    """
    if event.origin in (Origin.SUMMARY, Origin.INSTRUCTIONS):
        return _ORIGIN_SOURCE[event.origin]
    if brief_pending and not rules.brief_skips_injected:
        return SourceKind.BRIEF
    if event.origin is Origin.INJECTED or event.text.startswith(MACHINE_TEXT_PREFIXES):
        return SourceKind.INJECTED
    return SourceKind.BRIEF if brief_pending else SourceKind.USER


def counted_reads(session: Session, root: Path, floor_text: FloorText = current_floor) -> Iterator[FirstRead]:
    """Every counted Markdown read in one context-mode session, in order, repeats included.

    Args:
        session: A session read with `context=True`.
        root: The session's repository root, which may contain the read document's own root.
        floor_text: The instruction file the session saw for a root; today's by default.

    Raises:
        ValueError: The session's harness has no rules here.
    """
    rules = _rules(session.harness)
    cwd = Path(session.cwd or root)
    started = _started(session)
    sources: list[_Source] = []
    pending: dict[str, _Source] = {}
    already_read: set[Path] = set()
    brief_pending = session.is_subagent
    for event in session.events:
        if event.kind in (Kind.USER, Kind.CONTEXT):
            kind = _text_kind(event, rules, brief_pending=brief_pending)
            # Claude's brief window closes on the first message; Codex's on the first given one.
            if not rules.brief_skips_injected or kind in GIVEN_KINDS:
                brief_pending = False
            sources.append(_Source(kind, event.text))
        elif event.kind is Kind.ASSISTANT:
            if rules.assistant_is_source:
                sources.append(_Source(SourceKind.ASSISTANT, event.text))
        elif event.kind in (Kind.TOOL_CALL, Kind.SKILL_LOAD):
            counted = [doc for raw in event.doc_reads if (doc := _counted_doc(raw, cwd, root, rules))]
            for doc in counted:
                seen, last = _visibility(doc, root, sources, floor_text(doc.root, session))
                yield FirstRead(
                    session=session.session_id,
                    harness=session.harness,
                    project=root.name,
                    doc=str(doc.path.relative_to(doc.root)),
                    seen=seen,
                    last=last,
                    first_read=doc.path not in already_read,
                    subagent=session.is_subagent,
                    started=started,
                )
                already_read.add(doc.path)
            if event.call_id is not None:
                pending[event.call_id] = _pending_source(event, cwd, counted, rules)
        elif event.kind is Kind.TOOL_RESULT:
            template = pending.pop(event.call_id or "", None) or _Source(SourceKind.OTHER, "")
            sources.append(attrs.evolve(template, text=event.text))


def _pending_source(event: Event, cwd: Path, counted: list[CountedDoc], rules: HarnessRules) -> _Source:
    """The source a call's result will be, before its text arrives."""
    if counted:
        return _Source(SourceKind.DOC, "", doc=counted[0].path, call_input=event.text)
    if event.doc_reads and not rules.reads_from_shell_arguments:
        raw = Path(event.doc_reads[0])
        doc = raw if raw.is_absolute() else cwd / raw
        return _Source(SourceKind.DOC, "", doc=doc, call_input=event.text)
    kind = _CALL_SOURCE[event.call_class] if event.call_class is not None else SourceKind.OTHER
    return _Source(kind, "", call_input=event.text)


def _visibility(
    doc: CountedDoc, root: Path, sources: list[_Source], floor: str
) -> tuple[tuple[SourceKind, ...], SourceKind]:
    """Every kind of earlier source that named the document, and the latest one.

    The instruction file counts as the earliest source. A search whose own input already
    named the path was looking for it, so it does not count as having shown it.
    """
    seen: set[SourceKind] = set()
    last = SourceKind.NONE
    if _mentions(floor, doc.path, doc.root, doc.root / "AGENTS.md"):
        seen.add(SourceKind.FLOOR)
        last = SourceKind.FLOOR
    for source in sources:
        if not any(_mentions(source.text, doc.path, base, source.doc) for base in (doc.root, root)):
            continue
        if source.kind is SourceKind.SEARCH and any(
            _mentions(source.call_input, doc.path, base, None) for base in (doc.root, root)
        ):
            continue
        seen.add(source.kind)
        last = source.kind
    return tuple(sorted(seen)), last


def totals(rows: Iterable[FirstRead]) -> dict[str, dict[str, object]]:
    """Per-harness counts: reads, first reads, sessions, and discovered first reads by kind."""
    by_harness: dict[str, list[FirstRead]] = {}
    for row in rows:
        by_harness.setdefault(row.harness, []).append(row)
    out: dict[str, dict[str, object]] = {}
    for harness, harness_rows in sorted(by_harness.items()):
        discovered = [row for row in harness_rows if row.discovered]
        rules = _rules(harness)
        out[harness] = {
            "reads": len(harness_rows),
            "first_reads": sum(row.first_read for row in harness_rows),
            "sessions": len({row.session for row in harness_rows}),
            "discovered": len(discovered),
            "discovered_by_last": dict(Counter(row.last for row in discovered).most_common()),
            "floor_listed_by_last": dict(
                Counter(row.last for row in discovered if SourceKind.FLOOR in row.seen).most_common()
            ),
            "rules": {**attrs.asdict(rules), "excluded_dirs": sorted(rules.excluded_dirs)},
        }
    return out


def started_within(session: Session, since: datetime | None, until: datetime | None) -> bool:
    """Whether the session's first timestamp falls in `[since, until)`; unbounded sides pass.

    A session whose first timestamp is missing, unparseable, or has no UTC offset falls
    outside any bounded window: its moment is unknown, and guessing a zone would misplace it.
    """
    if since is None and until is None:
        return True
    started = _started(session)
    if started is None:
        return False
    try:
        moment = datetime.fromisoformat(started)
    except ValueError:
        return False
    if moment.utcoffset() is None:
        return False
    return (since is None or moment >= since) and (until is None or moment < until)


def write(rows: list[FirstRead], out_dir: Path) -> dict[str, dict[str, object]]:
    """Write every row and the per-harness totals under `out_dir`, owner-readable only.

    The rows name documents and sessions in every repository the history covers, so the
    permissions are set here rather than left to the process umask.

    Returns:
        The totals, which name no document and are safe to print.
    """
    make_private_dir(out_dir)
    rows_path = out_dir / "first-reads.jsonl"
    lines = (json.dumps({**attrs.asdict(row), "discovered": row.discovered}) for row in rows)
    write_private_text(rows_path, "".join(line + "\n" for line in lines))
    summary = totals(rows)
    totals_path = out_dir / "totals.json"
    write_private_text(totals_path, json.dumps(summary, indent=2) + "\n")
    return summary
