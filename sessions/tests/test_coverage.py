"""Coverage tests, plus two properties of the detector that coverage depends on."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from sessionlib.coverage import build
from sessionlib.events import Event, Kind, Session
from sessionlib.skillref import (
    RootKind,
    Roots,
    deployed_prefixes,
    observe_arguments,
)

DEPLOYED = Roots(deployed=deployed_prefixes([Path("/home/u/.claude/skills")]))


def session(skills: list[str], harness: str = "claude") -> Session:
    events = [Event(seq=i, kind=Kind.SKILL_LOAD, text="", name="Skill", skill=name) for i, name in enumerate(skills)]
    return Session(session_id="s", harness=harness, cwd=None, raw_bytes=0, events=tuple(events))


def test_counts_a_skill_once_per_session() -> None:
    """The question is whether a skill fires, not how chatty the conversation was."""
    report = build([(session(["a", "a", "a"]), "r")], frozenset({"a"}))
    assert report.used[0].sessions == 1


def test_silent_lists_installed_skills_with_no_use() -> None:
    report = build([(session(["a"]), "r")], frozenset({"a", "b"}))
    assert [s.name for s in report.silent] == ["b"]


def test_a_skill_used_but_not_installed_is_reported_not_dropped() -> None:
    """Usually an archived or renamed skill. Filtering it would hide history."""
    report = build([(session(["gone"]), "r")], frozenset({"a"}))
    assert report.fired_but_not_installed == ("gone",)


def test_per_repo_counts_sessions_with_and_without_skills() -> None:
    sessions = [(session(["a"]), "r1"), (session([]), "r1"), (session(["a"]), "r2")]
    report = build(sessions, frozenset({"a"}))
    by_repo = {r.repo: (r.sessions_with_skill, r.sessions) for r in report.by_repo}
    assert by_repo == {"r1": (1, 2), "r2": (1, 1)}


def test_harness_split_is_kept_separate() -> None:
    sessions = [(session(["a"], "claude"), "r"), (session(["a"], "codex"), "r")]
    report = build(sessions, frozenset({"a"}))
    assert report.used[0].by_harness == {"claude": 1, "codex": 1}


def test_repo_source_path_is_not_skill_use() -> None:
    """Grepping a skill's source is working on the skill, not using it.

    Counting it would inflate the figure for the repository where the skills are written.
    """
    arguments = '{"command": "rg -n x skills/shared/technical-writing/writing-readmes/SKILL.md"}'
    found = observe_arguments(arguments, frozenset({"writing-readmes"}), DEPLOYED, seq=0)
    assert found == ()


def test_deployed_path_is_skill_use() -> None:
    arguments = '{"command": "cat /home/u/.claude/skills/writing-readmes/SKILL.md"}'
    found = observe_arguments(arguments, frozenset({"writing-readmes"}), DEPLOYED, seq=0)
    assert [o.skill for o in found] == ["writing-readmes"]
    assert found[0].root_kind is RootKind.DEPLOYED


def test_every_matched_skill_is_reported_not_just_the_longest() -> None:
    """A command touching two skills used to report one.

    Longest-name-first made that loss deterministic without making it correct. Under-
    reporting is tolerable for coverage and unacceptable for a contamination check, where
    the concealed match is the one that invalidates the run.
    """
    arguments = (
        '{"command": "cat /home/u/.claude/skills/python-testing-patterns/SKILL.md '
        '/home/u/.claude/skills/grilling/SKILL.md"}'
    )
    names = frozenset({"python-testing-patterns", "grilling"})
    found = observe_arguments(arguments, names, DEPLOYED, seq=0)
    assert sorted(o.skill for o in found) == ["grilling", "python-testing-patterns"]


def test_attribution_is_deterministic_and_prefers_the_longest_name() -> None:
    """Two runs over the same history must agree.

    Set order varies per process, so iterating a set of names directly would label a command
    that touches a prefix-sharing pair differently in each run.
    """
    arguments = '{"command": "cat /home/u/.claude/skills/python-testing-patterns/SKILL.md"}'
    names = frozenset({"python-testing", "python-testing-patterns"})
    results = {tuple(o.skill for o in observe_arguments(arguments, names, DEPLOYED, seq=0)) for _ in range(20)}
    assert results == {("python-testing-patterns",)}


def test_no_configured_root_means_no_path_detection() -> None:
    """Conservative when crediting coverage, and *not* sufficient for clearing contamination.

    With no roots the detector reports nothing, which is right for counting use and wrong as
    a clean bill of health: "nothing forbidden happened" and "the detector was not
    configured" look identical. `configured` travels with the result so a consumer needing a
    negative verdict can tell them apart.
    """
    arguments = '{"command": "cat /anywhere/skills/a/SKILL.md"}'
    assert observe_arguments(arguments, frozenset({"a"}), Roots(), seq=0) == ()
    assert Roots().configured is False
    assert DEPLOYED.configured is True


def test_a_skill_changed_after_every_session_had_no_opportunity() -> None:
    """The recency case: rewritten after the corpus, so the corpus proves nothing."""
    s = Session(
        session_id="s",
        harness="claude",
        cwd=None,
        raw_bytes=0,
        events=(Event(seq=0, kind=Kind.USER, text="x", ts="2026-09-01T10:00:00Z"),),
    )
    changed = {"fresh": datetime(2026, 9, 5, tzinfo=UTC).timestamp()}
    report = build([(s, "r")], frozenset({"fresh"}), changed)
    assert report.silent[0].opportunities == 0
    assert report.unexercised(1) == report.silent
    assert report.genuinely_unused(1) == ()


def test_a_skill_older_than_the_corpus_had_every_session_as_an_opportunity() -> None:
    s = Session(
        session_id="s",
        harness="claude",
        cwd=None,
        raw_bytes=0,
        events=(Event(seq=0, kind=Kind.USER, text="x", ts="2026-09-10T10:00:00Z"),),
    )
    changed = {"old": datetime(2026, 1, 1, tzinfo=UTC).timestamp()}
    report = build([(s, "r")], frozenset({"old"}), changed)
    assert report.silent[0].opportunities == 1


def test_opportunity_count_is_not_evidence_of_relevance() -> None:
    """Guards the report's own caveat: opportunities counts sessions, not relevant ones.

    A skill for one domain gets an opportunity credited for every session in an unrelated
    one. The number is honest about what it measures and must not be read as "had a fair
    chance"; nothing here can tell those apart.
    """
    sessions = [
        (
            Session(
                session_id=f"s{i}",
                harness="claude",
                cwd=None,
                raw_bytes=0,
                events=(Event(seq=0, kind=Kind.USER, text="x", ts="2026-09-10T10:00:00Z"),),
            ),
            "unrelated-repo",
        )
        for i in range(5)
    ]
    changed = {"nix-flakes": datetime(2026, 1, 1, tzinfo=UTC).timestamp()}
    report = build(sessions, frozenset({"nix-flakes"}), changed)
    assert report.silent[0].opportunities == 5


@pytest.mark.parametrize(
    "used",
    [[["old"]], [["old", "new"], ["new"]]],
    ids=["former-name-only", "both-names"],
)
def test_uses_under_a_former_name_count_once_under_the_current_one(
    used: list[list[str]],
) -> None:
    sessions = [(session(names), "r") for names in used]
    report = build(sessions, frozenset({"new"}), renames={"old": "new"})
    assert [(u.name, u.sessions, u.former_names) for u in report.used] == [("new", len(used), ("old",))]
    assert report.silent == ()
