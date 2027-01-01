"""Extract-artifact tests. The contract is that the output carries evidence and no verdict."""

from __future__ import annotations

import json
import os
from pathlib import Path

import attrs

from sessionlib.events import Event, Kind, Session
from sessionlib.extract import ExtractConfig, render_excerpt, session_document, write
from sessionlib.selection import select


def make_session(events: list[Event], harness: str = "claude") -> Session:
    return Session(session_id="s1", harness=harness, cwd="/w", raw_bytes=10, events=tuple(events))


def _all_keys(value: object) -> set[str]:
    """Every mapping key at any depth, so a verdict nested in a section is found too."""
    if isinstance(value, dict):
        return set(value) | {key for item in value.values() for key in _all_keys(item)}
    if isinstance(value, list):
        return {key for item in value for key in _all_keys(item)}
    return set()


def test_document_carries_metrics_and_no_score(tmp_path: Path) -> None:
    document = session_document(make_session([Event(seq=0, kind=Kind.USER, text="hi")]), "repo", ExtractConfig())
    index = json.loads(write([document], tmp_path / "out", ExtractConfig()).read_text())
    assert document["metrics"]
    for output in (document, index):
        assert _all_keys(output).isdisjoint({"score", "grade", "label", "suggestions", "verdict"})


def test_excerpt_lines_carry_their_seq() -> None:
    """Every line is checkable against the source file, which is the grounding contract."""
    session = make_session([Event(seq=0, kind=Kind.USER, text="hi")])
    lines = render_excerpt(select(session, window=0, repeat_threshold=3))
    assert lines[0].startswith("[0] user: hi")


def test_gap_marker_appears_between_kept_events_in_order() -> None:
    events = [
        Event(seq=0, kind=Kind.USER, text="a"),
        *[Event(seq=i, kind=Kind.TOOL_CALL, text="x", name="Bash") for i in range(1, 6)],
        Event(seq=6, kind=Kind.USER, text="b"),
    ]
    lines = render_excerpt(select(make_session(events), window=0, repeat_threshold=99))
    assert lines[0].startswith("[0] user")
    assert lines[1].startswith("[gap:")
    assert lines[2].startswith("[6] user")


def test_error_events_are_marked_in_the_excerpt() -> None:
    session = make_session([Event(seq=0, kind=Kind.TOOL_RESULT, text="boom", is_error=True)])
    lines = render_excerpt(select(session, window=0, repeat_threshold=3))
    assert "(error)" in lines[0]


def test_write_produces_an_index_and_per_session_files(tmp_path: Path) -> None:
    documents = [session_document(make_session([Event(seq=0, kind=Kind.USER, text="hi")]), "repo", ExtractConfig())]
    index_path = write(documents, tmp_path / "out", ExtractConfig())
    index = json.loads(index_path.read_text())
    assert index["sessions"] == 1
    assert index["by_repo"] == {"repo": 1}
    assert (tmp_path / "out" / "sessions" / "s1.json").is_file()


def test_artifacts_are_owner_readable_only(tmp_path: Path) -> None:
    """Derived from the most sensitive material on the machine, so not left to the umask."""
    documents = [
        session_document(
            attrs.evolve(make_session([Event(seq=0, kind=Kind.USER, text="hi")]), session_id=sid),
            "repo",
            ExtractConfig(),
        )
        for sid in ("s1", "s2")
    ]
    # An open umask makes any file or directory left to the process default readable by others.
    previous_umask = os.umask(0)
    try:
        write(documents, tmp_path / "out", ExtractConfig())
    finally:
        os.umask(previous_umask)

    out = tmp_path / "out"
    artifacts = [out, *sorted(out.rglob("*"))]
    # The output directory, `sessions/`, two session files and the index: a walk that found
    # fewer would check fewer than everything written.
    assert len(artifacts) == 5
    for path in artifacts:
        expected = 0o700 if path.is_dir() else 0o600
        assert path.stat().st_mode & 0o777 == expected, path


def test_error_fidelity_travels_with_each_session(tmp_path: Path) -> None:
    """Per-harness provenance is what stops the two error measurements being averaged."""
    documents = [
        session_document(make_session([], "claude"), "r", ExtractConfig()),
        session_document(make_session([], "codex"), "r", ExtractConfig()),
    ]
    index = json.loads(write(documents, tmp_path / "out", ExtractConfig()).read_text())
    fidelities = {e["harness"]: e["error_fidelity"] for e in index["entries"]}
    assert fidelities == {"claude": "flag", "codex": "inferred"}


def test_skill_load_is_labelled_by_skill_not_by_tool() -> None:
    """On Codex a skill load is an ordinary exec; the tool name would hide it."""
    session = make_session([Event(seq=0, kind=Kind.SKILL_LOAD, text="cat x", name="exec", skill="grilling")])
    lines = render_excerpt(select(session, window=0, repeat_threshold=3))
    assert lines[0].startswith("[0] skill:grilling")
