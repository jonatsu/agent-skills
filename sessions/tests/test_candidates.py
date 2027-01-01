"""Ranking sessions for a human to label.

The ranking never decides whether a skill should have fired — it decides reading order. So
these tests pin the properties that make the order trustworthy: a session where the skill
already fired is not a question, a session with no signal is still eligible, and the
evidence that selected a candidate travels with it.
"""

from __future__ import annotations

from sessionlib import candidates
from sessionlib.events import Event, Kind, Session
from sessionlib.skillref import (
    Delivery,
    Fidelity,
    Operation,
    Outcome,
    RootKind,
    SkillObservation,
)


def session(
    session_id: str,
    opening: str,
    targets: tuple[str, ...] = (),
    user_turns: int = 1,
    fired: str | None = None,
) -> Session:
    events: list[Event] = [Event(seq=0, kind=Kind.USER, text=opening)]
    for extra in range(1, user_turns):
        events.append(Event(seq=len(events), kind=Kind.USER, text=f"turn {extra}"))
    for target in targets:
        events.append(Event(seq=len(events), kind=Kind.TOOL_CALL, text="", name="Read", target=target))
    observations: tuple[SkillObservation, ...] = ()
    if fired:
        observations = (
            SkillObservation(
                skill=fired,
                operation=Operation.INVOCATION,
                delivery=Delivery.DELIVERED,
                outcome=Outcome.SUCCEEDED,
                fidelity=Fidelity.STRUCTURED,
                seq=0,
                root_kind=RootKind.DEPLOYED,
            ),
        )
    return Session(
        session_id=session_id,
        harness="claude",
        cwd=None,
        raw_bytes=0,
        events=tuple(events),
        skill_observations=observations,
    )


def test_a_session_where_the_skill_fired_is_not_a_question() -> None:
    """Asking whether it should have fired, where it did, wastes the labeller's attention."""
    answered = session("s1", "fix the types", fired="python-typing")
    assert candidates.already_fired(answered, "python-typing", {})
    assert not candidates.already_fired(answered, "posix-shell-scripting", {})


def test_a_skill_that_fired_under_its_former_name_is_not_a_question() -> None:
    answered = session("s1", "fix the types", fired="old-typing")
    assert candidates.already_fired(answered, "python-typing", {"old-typing": "python-typing"})


def test_a_matching_signal_outranks_a_longer_session() -> None:
    """Domain match dominates volume: a long unrelated session is a worse question."""
    matching = session("match", "tidy the annotations", targets=("src/thing.py",), user_turns=2)
    longer = session("longer", "do other work", targets=("notes.md",), user_turns=40)
    ranked = candidates.rank("python-typing", [(matching, "r"), (longer, "r")], limit=2)
    assert [c.session_id for c in ranked] == ["match", "longer"]


def test_a_session_with_no_signal_is_still_eligible() -> None:
    """Plenty of Python work never names a `.py` file.

    Absence of a signal is not evidence of irrelevance, so an unmatched session ranks lower
    rather than being dropped — dropping it would quietly narrow what a human ever sees.
    """
    plain = session("plain", "help me think about typing", user_turns=5)
    ranked = candidates.rank("python-typing", [(plain, "r")], limit=3)
    assert [c.session_id for c in ranked] == ["plain"]
    assert ranked[0].matched_signals == ()


def test_the_evidence_that_selected_a_candidate_travels_with_it() -> None:
    """A wrong pick must be visible. A bare session id would make it mysterious."""
    picked = session("s1", "update deps", targets=("pyproject.toml",), user_turns=3)
    ranked = candidates.rank("python-project-tooling", [(picked, "example-repo")], limit=1)
    candidate = ranked[0]
    assert candidate.matched_signals == ("pyproject.toml",)
    assert candidate.opening_request == "update deps"
    assert candidate.repo == "example-repo"
    assert candidate.user_turns == 3


def test_ranking_is_stable_for_equal_scores() -> None:
    """Two runs must offer the same reading order, or labels cannot be reconciled."""
    a = session("bbb", "x", user_turns=2)
    b = session("aaa", "y", user_turns=2)
    ranked = candidates.rank("posix-shell-scripting", [(a, "r"), (b, "r")], limit=2)
    assert [c.session_id for c in ranked] == ["aaa", "bbb"]
