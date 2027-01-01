"""`first_reads`: where each counted document's path was visible before the agent read it.

Every test builds a throwaway repository under `tmp_path` and a context-mode event stream
by hand, so the rules are pinned without any real session history.
"""

from __future__ import annotations

import json
import stat
import subprocess
from datetime import datetime
from pathlib import Path

import attrs
import pytest

from sessionlib.events import CallClass, Event, Kind, Origin, Session
from sessionlib.first_reads import (
    FirstRead,
    GitError,
    counted_reads,
    floor_at_session_start,
    session_root,
    started_within,
    totals,
    write,
)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    (root / ".git").mkdir(parents=True)
    _ = (root / ".git" / "HEAD").write_text("ref: refs/heads/main\n")
    (root / "docs").mkdir()
    for name in ("a.md", "b.md", "index.md"):
        _ = (root / "docs" / name).write_text("text")
    return root


class Stream:
    """Builds a context-mode event stream with dense `seq` and paired call ids."""

    def __init__(self) -> None:
        self.events: list[Event] = []

    def _add(
        self,
        kind: Kind,
        text: str,
        *,
        origin: Origin | None = None,
        call_class: CallClass | None = None,
        doc_reads: tuple[str, ...] = (),
        call_id: str | None = None,
    ) -> Stream:
        event = Event(
            seq=len(self.events),
            kind=kind,
            text=text,
            origin=origin,
            call_class=call_class,
            doc_reads=doc_reads,
            call_id=call_id,
        )
        self.events.append(event)
        return self

    def user(self, text: str) -> Stream:
        return self._add(Kind.USER, text)

    def context(self, text: str, origin: Origin) -> Stream:
        return self._add(Kind.CONTEXT, text, origin=origin)

    def assistant(self, text: str) -> Stream:
        return self._add(Kind.ASSISTANT, text)

    def call(
        self,
        output: str,
        *,
        call_class: CallClass = CallClass.OTHER,
        reads: tuple[str, ...] = (),
        arguments: str = "{}",
    ) -> Stream:
        call_id = f"c{len(self.events)}"
        self._add(Kind.TOOL_CALL, arguments, call_class=call_class, doc_reads=reads, call_id=call_id)
        return self._add(Kind.TOOL_RESULT, output, call_id=call_id)

    def read(self, path: Path, output: str = "") -> Stream:
        return self.call(output, reads=(str(path),))

    def session(self, root: Path, harness: str = "claude", *, subagent: bool = False) -> Session:
        return Session(
            session_id="s1",
            harness=harness,
            cwd=str(root),
            raw_bytes=0,
            events=tuple(self.events),
            is_subagent=subagent,
        )


def rows(session: Session, root: Path, floor: str = "") -> list[FirstRead]:
    return list(counted_reads(session, root, lambda _root, _session: floor))


def only(session: Session, root: Path, floor: str = "") -> FirstRead:
    [row] = rows(session, root, floor)
    return row


def test_a_path_the_instruction_file_names_is_a_floor_route(repo: Path) -> None:
    row = only(Stream().read(repo / "docs/a.md").session(repo), repo, floor="See docs/a.md.")
    assert (row.last, row.seen, row.discovered) == ("floor", ("floor",), True)


def test_a_relative_link_in_an_earlier_document_is_a_doc_route(repo: Path) -> None:
    stream = Stream().read(repo / "docs/index.md", "[next](a.md)").read(repo / "docs/a.md")
    assert rows(stream.session(repo), repo)[1].last == "doc"


def test_the_latest_source_wins_over_the_floor(repo: Path) -> None:
    stream = Stream().call("docs/a.md", call_class=CallClass.SEARCH).read(repo / "docs/a.md")
    row = only(stream.session(repo), repo, floor="docs/a.md")
    assert (row.last, row.seen) == ("search", ("floor", "search"))


def test_a_search_whose_input_names_the_path_was_not_discovering_it(repo: Path) -> None:
    stream = Stream().call("docs/a.md", call_class=CallClass.SEARCH, arguments='{"pattern": "docs/a.md"}')
    row = only(stream.read(repo / "docs/a.md").session(repo), repo)
    assert (row.last, row.seen) == ("none", ())


def test_a_path_the_user_typed_is_given_not_discovered(repo: Path) -> None:
    row = only(Stream().user("read docs/a.md").read(repo / "docs/a.md").session(repo), repo)
    assert (row.last, row.discovered) == ("user", False)


def test_a_subagent_first_message_is_its_brief(repo: Path) -> None:
    session = Stream().user("read docs/a.md").read(repo / "docs/a.md").session(repo, subagent=True)
    row = only(session, repo)
    assert (row.last, row.subagent, row.discovered) == ("brief", True, False)


@pytest.mark.parametrize(
    ("harness", "lasts"),
    [("claude", ["brief", "user"]), ("codex", ["injected", "brief"])],
)
def test_a_tagged_first_message_is_a_brief_for_claude_only(repo: Path, harness: str, lasts: list[str]) -> None:
    """Codex opens a subagent with injected environment text; its brief is what comes next."""
    stream = (
        Stream()
        .user("<environment>docs/a.md</environment>")
        .user("read docs/b.md")
        .read(repo / "docs/a.md")
        .read(repo / "docs/b.md")
    )
    session = stream.session(repo, harness, subagent=True)
    assert [row.last for row in rows(session, repo)] == lasts


def test_text_starting_with_a_tag_is_injected_not_typed(repo: Path) -> None:
    stream = Stream().user("<task-notification>docs/a.md</task-notification>")
    row = only(stream.read(repo / "docs/a.md").session(repo), repo)
    assert (row.last, row.discovered) == ("injected", True)


@pytest.mark.parametrize(("origin", "kind"), [(Origin.SUMMARY, "summary"), (Origin.INSTRUCTIONS, "floor")])
def test_context_events_keep_their_origin(repo: Path, origin: Origin, kind: str) -> None:
    stream = Stream().context("docs/a.md", origin).read(repo / "docs/a.md")
    assert only(stream.session(repo), repo).last == kind


@pytest.mark.parametrize(("harness", "last"), [("codex", "assistant"), ("claude", "none")])
def test_assistant_text_is_a_source_for_codex_only(repo: Path, harness: str, last: str) -> None:
    stream = Stream().assistant("next I read docs/a.md").read(repo / "docs/a.md")
    assert only(stream.session(repo, harness), repo).last == last


def test_a_second_read_is_not_a_first_read(repo: Path) -> None:
    stream = Stream().read(repo / "docs/a.md").read(repo / "docs/a.md")
    assert [row.first_read for row in rows(stream.session(repo), repo)] == [True, False]


@pytest.mark.parametrize(
    "relative",
    ["AGENTS.md", ".scratch/notes.md", "skills/x/SKILL.md", "skills/x/references/r.md"],
    ids=["instruction-file", "scratch", "skill-entry", "skill-reference"],
)
def test_instruction_scratch_and_skill_files_are_not_counted(repo: Path, relative: str) -> None:
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text("text")
    if relative.startswith("skills/"):
        _ = (repo / "skills/x/SKILL.md").write_text("skill")
    assert rows(Stream().read(path).session(repo), repo) == []


def test_a_document_outside_the_repository_is_not_counted(repo: Path, tmp_path: Path) -> None:
    outside = tmp_path / "elsewhere.md"
    _ = outside.write_text("text")
    assert rows(Stream().read(outside).session(repo), repo) == []


def test_codex_reads_resolve_against_the_session_directory(repo: Path) -> None:
    session = Stream().read(Path("docs/a.md")).session(repo, "codex")
    assert only(session, repo).doc == "docs/a.md"


def test_codex_does_not_count_a_document_that_no_longer_exists(repo: Path) -> None:
    session = Stream().read(repo / "docs/gone.md").session(repo, "codex")
    assert rows(session, repo) == []


def test_claude_counts_a_moved_document_while_its_directory_exists(repo: Path) -> None:
    session = Stream().read(repo / "docs/gone.md").session(repo, "claude")
    assert only(session, repo).doc == "docs/gone.md"


def test_session_root_skips_excluded_and_rootless_sessions(repo: Path, tmp_path: Path) -> None:
    session = Stream().session(repo)
    assert session_root(session) == repo
    assert session_root(session, excludes=["repo"]) is None
    assert session_root(Stream().session(tmp_path)) is None


def test_totals_count_discovered_reads_per_harness(repo: Path) -> None:
    stream = Stream().read(repo / "docs/a.md").user("docs/b.md").read(repo / "docs/b.md")
    summary = totals(rows(stream.session(repo), repo, floor="docs/a.md"))["claude"]
    assert (summary["reads"], summary["discovered"], summary["discovered_by_last"]) == (
        2,
        1,
        {"floor": 1},
    )
    assert summary["floor_listed_by_last"] == {"floor": 1}
    assert summary["rules"] == {
        "assistant_is_source": False,
        "brief_skips_injected": False,
        "reads_from_shell_arguments": False,
        "excluded_dirs": [".git", ".scratch", "node_modules"],
    }


@pytest.mark.parametrize(("harness", "last"), [("claude", "doc"), ("codex", "other")])
def test_an_uncounted_read_is_a_doc_source_for_claude_only(repo: Path, tmp_path: Path, harness: str, last: str) -> None:
    """A Codex shell call's output is a document only when it read one this module counts."""
    outside = tmp_path / "notes.md"
    _ = outside.write_text("text")
    stream = Stream().read(outside, "see docs/a.md").read(repo / "docs/a.md")
    assert only(stream.session(repo, harness), repo).last == last


def stamped(ts: str | None) -> Session:
    return attrs.evolve(
        Stream().user("hi").session(Path("/")),
        events=(Event(seq=0, kind=Kind.USER, text="hi", ts=ts),),
    )


@pytest.mark.parametrize(
    ("ts", "inside"),
    [
        ("2026-11-18T14:19:59Z", False),
        ("2026-11-18T14:20:00Z", True),
        ("2026-11-18T23:59:59Z", True),
        ("2026-11-19T00:00:00Z", False),
        (None, False),
        ("yesterday", False),
        ("2026-11-18T16:30:00", False),
    ],
    ids=["before", "at-since", "inside", "at-until", "no-timestamp", "unparseable", "no-offset"],
)
def test_the_window_is_half_open_on_the_session_start(ts: str | None, *, inside: bool) -> None:
    since = datetime.fromisoformat("2026-11-18T16:20+02:00")
    until = datetime.fromisoformat("2026-11-19T00:00Z")
    assert started_within(stamped(ts), since, until) is inside


def test_an_unbounded_window_admits_a_session_without_timestamps() -> None:
    assert started_within(stamped(None), None, None)


def git(root: Path, *args: str, when: str | None = None) -> None:
    env = {"GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when} if when else {}
    subprocess.run(
        ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
        check=True,
        capture_output=True,
        env={"PATH": "/usr/bin:/bin", "HOME": str(root), **env},
    )


def test_as_of_session_reads_the_instruction_file_committed_before_the_start(
    tmp_path: Path,
) -> None:
    root = tmp_path / "history"
    root.mkdir()
    git(root, "init", "-q")
    _ = (root / "AGENTS.md").write_text("old")
    git(root, "add", "AGENTS.md")
    git(root, "commit", "-qm", "old", when="2026-11-01T00:00:00Z")
    _ = (root / "AGENTS.md").write_text("new")
    git(root, "commit", "-qam", "new", when="2026-11-10T00:00:00Z")
    assert floor_at_session_start(root, stamped("2026-11-05T00:00:00Z")) == "old"
    assert floor_at_session_start(root, stamped("2026-11-12T00:00:00Z")) == "new"
    assert floor_at_session_start(root, stamped("2026-10-01T00:00:00Z")) == ""


def committed_repo(tmp_path: Path, files: dict[str, bytes], links: dict[str, str]) -> Path:
    root = tmp_path / "history"
    root.mkdir()
    git(root, "init", "-q")
    for name, content in files.items():
        _ = (root / name).write_bytes(content)
    for name, target in links.items():
        (root / name).symlink_to(target)
    git(root, "add", "-A")
    git(root, "commit", "-qm", "c", when="2026-11-01T00:00:00Z")
    return root


AFTER = "2026-11-02T00:00:00Z"


def test_as_of_session_follows_a_committed_symlink(tmp_path: Path) -> None:
    """`git show` of a symlink prints its target's name, not the file the link reads as."""
    root = committed_repo(tmp_path, {"CLAUDE.md": b"See docs/a.md."}, {"AGENTS.md": "CLAUDE.md"})
    assert floor_at_session_start(root, stamped(AFTER)) == "See docs/a.md."


def test_as_of_session_keeps_a_non_utf8_instruction_file(tmp_path: Path) -> None:
    root = committed_repo(tmp_path, {"AGENTS.md": b"caf\xe9 docs/a.md"}, {})
    assert "docs/a.md" in floor_at_session_start(root, stamped(AFTER))


def test_as_of_session_reports_a_broken_repository(tmp_path: Path) -> None:
    root = committed_repo(tmp_path, {"AGENTS.md": b"text"}, {})
    blob = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD:AGENTS.md"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    (root / ".git" / "objects" / blob[:2] / blob[2:]).unlink()
    with pytest.raises(GitError, match="AGENTS.md"):
        floor_at_session_start(root, stamped(AFTER))


def test_write_keeps_rows_owner_readable_and_returns_the_totals(repo: Path, tmp_path: Path) -> None:
    out = tmp_path / "run"
    summary = write(rows(Stream().read(repo / "docs/a.md").session(repo), repo), out)
    assert summary["claude"]["reads"] == 1
    assert stat.S_IMODE(out.stat().st_mode) == 0o700
    for name in ("first-reads.jsonl", "totals.json"):
        assert stat.S_IMODE((out / name).stat().st_mode) == 0o600
    [row] = [json.loads(line) for line in (out / "first-reads.jsonl").read_text().splitlines()]
    assert (row["doc"], row["discovered"]) == ("docs/a.md", True)
