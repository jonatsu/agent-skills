"""Metric tests. Every value must derive from the whole stream, not from a selection."""

from __future__ import annotations

from sessionlib.events import Event, Kind, Session
from sessionlib.metrics import compute


def make_session(events: list[Event], harness: str = "claude") -> Session:
    return Session(session_id="s", harness=harness, cwd=None, raw_bytes=123, events=tuple(events))


def test_counts_turns_and_tools() -> None:
    session = make_session(
        [
            Event(seq=0, kind=Kind.USER, text="a"),
            Event(seq=1, kind=Kind.ASSISTANT, text="b"),
            Event(seq=2, kind=Kind.TOOL_CALL, text="", name="Bash"),
        ]
    )
    m = compute(session)
    assert m.get("turns.user") == 1
    assert m.get("turns.assistant") == 1
    assert m.get("tools.total") == 1
    assert m.get("tools.by_name.Bash") == 1


def test_skill_load_counts_as_a_tool_call() -> None:
    session = make_session([Event(seq=0, kind=Kind.SKILL_LOAD, text="", name="Skill", skill="grilling")])
    m = compute(session)
    assert m.get("tools.total") == 1
    assert m.get("skills.invoked") == ["grilling"]
    assert m.get("skills.count") == 1


def test_error_is_attributed_to_the_preceding_call() -> None:
    session = make_session(
        [
            Event(seq=0, kind=Kind.TOOL_CALL, text="", name="Bash"),
            Event(seq=1, kind=Kind.TOOL_RESULT, text="boom", is_error=True),
        ]
    )
    m = compute(session)
    assert m.get("errors.count") == 1
    assert m.get("errors.by_tool.Bash") == 1


def test_repeat_targets_are_counted_and_singles_are_not() -> None:
    session = make_session(
        [
            Event(seq=0, kind=Kind.TOOL_CALL, text="", name="Edit", target="/a"),
            Event(seq=1, kind=Kind.TOOL_CALL, text="", name="Edit", target="/a"),
            Event(seq=2, kind=Kind.TOOL_CALL, text="", name="Read", target="/b"),
        ]
    )
    m = compute(session)
    assert m.get("targets.touched") == 2
    assert m.get("targets.max_repeat") == 2
    assert m.get("targets.repeat./a") == 2
    assert m.get("targets.repeat./b") is None


def test_span_needs_two_aware_timestamps() -> None:
    session = make_session(
        [
            Event(seq=0, kind=Kind.USER, text="a", ts="2026-09-10T10:00:00Z"),
            Event(seq=1, kind=Kind.USER, text="b", ts="2026-09-10T10:01:00Z"),
        ]
    )
    assert compute(session).get("span.seconds") == 60.0


def test_naive_timestamps_do_not_produce_a_span() -> None:
    """A naive stamp would compare wrong against an offset-bearing one, so it is dropped."""
    session = make_session(
        [
            Event(seq=0, kind=Kind.USER, text="a", ts="2026-09-10T10:00:00"),
            Event(seq=1, kind=Kind.USER, text="b", ts="2026-09-10T10:01:00"),
        ]
    )
    assert compute(session).get("span.seconds") is None


def test_error_fidelity_distinguishes_the_harnesses() -> None:
    assert compute(make_session([], "claude")).error_fidelity == "flag"
    assert compute(make_session([], "omp")).error_fidelity == "flag"
    assert compute(make_session([], "codex")).error_fidelity == "inferred"
