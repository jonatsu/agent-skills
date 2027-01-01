"""Selection tests. The load-bearing property is that a gap declares what it hid."""

from __future__ import annotations

from sessionlib.events import Event, Kind, Session
from sessionlib.selection import USER_TEXT_FLOOR, select


def make_session(events: list[Event]) -> Session:
    return Session(
        session_id="s",
        harness="claude",
        cwd=None,
        raw_bytes=0,
        events=tuple(events),
    )


def filler(start: int, count: int, name: str = "Bash") -> list[Event]:
    return [Event(seq=start + i, kind=Kind.TOOL_CALL, text="x", name=name) for i in range(count)]


def test_user_turns_always_survive() -> None:
    events = [Event(seq=0, kind=Kind.USER, text="ask"), *filler(1, 50)]
    excerpt = select(make_session(events), window=0, repeat_threshold=99)
    assert [e.kind for e in excerpt.events] == [Kind.USER]


def test_gap_reports_the_events_it_replaced() -> None:
    events = [
        Event(seq=0, kind=Kind.USER, text="ask"),
        *filler(1, 5),
        Event(seq=6, kind=Kind.USER, text="again"),
    ]
    excerpt = select(make_session(events), window=0, repeat_threshold=99)
    assert len(excerpt.gaps) == 1
    gap = excerpt.gaps[0]
    assert gap.count == 5
    assert gap.tools == {"Bash": 5}
    assert (gap.start_seq, gap.end_seq) == (1, 5)


def test_gap_never_hides_an_error_or_a_user_turn() -> None:
    """The invariant behind the quiet census fields.

    Errors and user turns are anchors, so no gap can contain one. The Gap type counts them
    anyway; this test is what makes that redundancy a guard rather than dead weight. If
    anchoring ever changes so one slips into a gap, this fails instead of the omission
    going unnoticed.
    """
    events = [
        Event(seq=0, kind=Kind.ASSISTANT, text="a"),
        Event(seq=1, kind=Kind.TOOL_RESULT, text="bad", is_error=True),
        Event(seq=2, kind=Kind.USER, text="fix it"),
        *filler(3, 20),
        Event(seq=23, kind=Kind.TOOL_RESULT, text="boom", is_error=True),
    ]
    excerpt = select(make_session(events), window=0, repeat_threshold=99)
    assert excerpt.gaps, "expected at least one gap, or the test proves nothing"
    assert all(gap.errors == 0 for gap in excerpt.gaps)
    assert all(gap.user_turns == 0 for gap in excerpt.gaps)


def test_gap_render_omits_zero_counts_but_keeps_tools() -> None:
    events = [
        Event(seq=0, kind=Kind.USER, text="a"),
        *filler(1, 3),
        Event(seq=4, kind=Kind.USER, text="b"),
    ]
    rendered = select(make_session(events), window=0, repeat_threshold=99).gaps[0].render()
    assert "Bash 3" in rendered
    assert "errors" not in rendered


def test_error_result_is_an_anchor() -> None:
    events = [*filler(0, 10), Event(seq=10, kind=Kind.TOOL_RESULT, text="boom", is_error=True)]
    excerpt = select(make_session(events), window=0, repeat_threshold=99)
    assert [e.seq for e in excerpt.events] == [10]


def test_window_pulls_in_neighbours() -> None:
    events = [*filler(0, 5), Event(seq=5, kind=Kind.USER, text="ask"), *filler(6, 5)]
    excerpt = select(make_session(events), window=2, repeat_threshold=99)
    assert [e.seq for e in excerpt.events] == [3, 4, 5, 6, 7]


def test_repeat_touch_anchors_every_touch_after_the_first() -> None:
    events = [
        Event(seq=0, kind=Kind.TOOL_CALL, text="", name="Edit", target="/a"),
        Event(seq=1, kind=Kind.TOOL_CALL, text="", name="Edit", target="/a"),
        Event(seq=2, kind=Kind.TOOL_CALL, text="", name="Edit", target="/a"),
    ]
    excerpt = select(make_session(events), window=0, repeat_threshold=3)
    assert [e.seq for e in excerpt.events] == [1, 2]


def test_target_below_threshold_is_not_anchored() -> None:
    events = [
        Event(seq=0, kind=Kind.TOOL_CALL, text="", name="Edit", target="/a"),
        Event(seq=1, kind=Kind.TOOL_CALL, text="", name="Edit", target="/a"),
    ]
    excerpt = select(make_session(events), window=0, repeat_threshold=5)
    assert excerpt.events == ()


def test_every_event_is_either_kept_or_counted_in_a_gap() -> None:
    """The conservation property: selection may hide an event, never lose it."""
    events = [
        Event(seq=0, kind=Kind.USER, text="ask"),
        *filler(1, 9),
        Event(seq=10, kind=Kind.TOOL_RESULT, text="boom", is_error=True),
        *filler(11, 9),
    ]
    session = make_session(events)
    excerpt = select(session, window=1, repeat_threshold=99)
    accounted = len(excerpt.events) + sum(gap.count for gap in excerpt.gaps)
    assert accounted == len(session.events)


def test_gap_render_names_its_range() -> None:
    events = [
        Event(seq=0, kind=Kind.USER, text="a"),
        *filler(1, 3),
        Event(seq=4, kind=Kind.USER, text="b"),
    ]
    excerpt = select(make_session(events), window=0, repeat_threshold=99)
    assert "seq 1-3" in excerpt.gaps[0].render()


def test_tool_arguments_are_capped_and_the_cut_is_counted() -> None:
    """Uncapped tool arguments would fill half of an excerpt, mostly with file bodies."""
    big = Event(seq=0, kind=Kind.TOOL_CALL, text="x" * 5000, name="Write", target="/a")
    events = [big, Event(seq=1, kind=Kind.USER, text="ask")]
    excerpt = select(make_session(events), window=1, repeat_threshold=99, tool_text_cap=200)
    written = next(e for e in excerpt.events if e.kind is Kind.TOOL_CALL)
    assert len(written.text) < 250
    assert written.text.endswith("[truncated]")
    assert excerpt.truncated_events == 1


def test_user_text_is_never_capped() -> None:
    """User turns are the highest-signal content; the cap is for machine payloads only."""
    events = [Event(seq=0, kind=Kind.USER, text="y" * 5000)]
    excerpt = select(make_session(events), window=0, repeat_threshold=99, tool_text_cap=200)
    assert len(excerpt.events[0].text) == 5000
    assert excerpt.truncated_events == 0


def test_the_budget_shrinks_the_window_before_cutting_any_text() -> None:
    """Rung 1. Dropping neighbour context is cheaper than losing a word anyone wrote."""
    events = tuple(
        Event(seq=i, kind=Kind.USER if i % 10 == 0 else Kind.TOOL_CALL, text="x" * 300, name="Bash") for i in range(60)
    )
    session = make_session(list(events))
    wide = select(session, window=3, repeat_threshold=99)
    tight = select(session, window=3, repeat_threshold=99, budget_bytes=wide.text_bytes() // 2)
    assert tight.degradation is not None
    assert tight.degradation.window_used < 3
    assert tight.degradation.assistant_cap is None
    assert tight.degradation.user_cap is None


def test_user_text_is_never_cut_below_the_floor() -> None:
    """Rung 4, and its stop. Past the floor the excerpt goes over budget instead.

    A correction the judge cannot read cannot be weighed, so an impossible budget must not be
    satisfied by deleting what the person said.
    """
    events = tuple(Event(seq=i, kind=Kind.USER, text="u" * 50_000) for i in range(4))
    session = make_session(list(events))
    excerpt = select(session, window=0, repeat_threshold=99, budget_bytes=100)
    assert excerpt.degradation is not None
    assert excerpt.degradation.exceeded
    assert excerpt.text_bytes() > 100
    for event in excerpt.events:
        assert len(event.text) >= USER_TEXT_FLOOR


def test_no_budget_leaves_the_excerpt_exactly_as_before() -> None:
    """The historical path stays reachable, and records no degradation to cite."""
    events = tuple(Event(seq=i, kind=Kind.USER, text="u" * 9000) for i in range(3))
    session = make_session(list(events))
    excerpt = select(session, window=1, repeat_threshold=99)
    assert excerpt.degradation is None
    assert excerpt.text_bytes() == sum(len(e.text.encode()) for e in events)
