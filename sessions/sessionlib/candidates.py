"""Picking the sessions worth asking a human about.

A silent skill with 90 opportunities cannot be labelled by reading 90 sessions. This ranks
them so the strongest few are asked about first, and says why each was picked so a wrong
pick is visible rather than mysterious.

**The ranking is a convenience, not a judgment.** It orders what a human reads; it never
decides whether a skill should have fired. Getting the order wrong wastes attention. Getting
it *silently* wrong would waste attention while looking thorough, which is why every
candidate carries the signals that selected it.
"""

from __future__ import annotations

from collections.abc import Mapping

import attrs

from sessionlib.events import Kind, Session

# Path fragments that suggest a session was an occasion for a skill. Deliberately data
# rather than logic: these are guesses about domains, they will be wrong somewhere, and a
# wrong guess must be correctable without touching the ranking.
#
# Absence of a signal is not evidence a skill was irrelevant — plenty of Python work never
# names a `.py` file — so a session with no matching signal is still eligible, just ranked
# below one that matched.
# A matched domain signal outranks any amount of session volume, so the weight exceeds the
# largest contribution volume can make. Volume only breaks ties between equally-matched
# sessions, and is capped because past a few dozen turns "longer" stops meaning "better
# question".
SIGNAL_WEIGHT = 100
MAX_VOLUME_CONTRIBUTION = 50

# How much of a tool call's arguments to search for a domain signal. A path appears early or
# not at all; reading whole payloads would match a skill name quoted in passing.
ARGUMENT_SCAN_CHARS = 400

DOMAIN_SIGNALS: dict[str, tuple[str, ...]] = {
    "python-typing": (".py", "pyproject.toml", "mypy"),
    "python-project-tooling": ("pyproject.toml", "uv.lock", "mise.toml", "requirements"),
    "posix-shell-scripting": (".sh", "bin/", "shellcheck"),
    "just-task-runner": ("justfile", "Justfile", ".just"),
    "context-compression": (".jsonl", "transcript", "context"),
}


@attrs.frozen
class Candidate:
    """One session offered for labelling, with the evidence that selected it."""

    skill: str
    session_id: str
    harness: str
    repo: str
    opening_request: str
    matched_signals: tuple[str, ...]
    files_touched: int
    user_turns: int
    score: int


def _opening_request(session: Session) -> str:
    """The first human turn — what the session was actually asked to do.

    Injected preambles and compaction summaries are already excluded by the readers, so the
    first USER event is a person speaking.
    """
    for event in session.events:
        if event.kind is Kind.USER and event.text.strip():
            return event.text.strip()
    return ""


def _signals(session: Session, patterns: tuple[str, ...]) -> tuple[str, ...]:
    matched: set[str] = set()
    for event in session.events:
        haystack = f"{event.target or ''} {event.text[:ARGUMENT_SCAN_CHARS]}"
        for pattern in patterns:
            if pattern in haystack:
                matched.add(pattern)
    return tuple(sorted(matched))


def rank(
    skill: str,
    sessions: list[tuple[Session, str]],
    *,
    limit: int = 3,
) -> list[Candidate]:
    """The `limit` sessions most worth asking about for one silent skill.

    Args:
        skill: Name the candidates are being selected for; also selects the signal set.
        sessions: Candidate sessions paired with the repository each ran in.
        limit: How many to return, highest-ranked first.

    Returns:
        Up to `limit` candidates, ordered by matched domain signals and then by session
        volume. Sessions with no human turn are excluded, since there is no request to
        judge relevance against.
    """
    patterns = DOMAIN_SIGNALS.get(skill, ())
    scored: list[Candidate] = []
    for session, repo in sessions:
        opening = _opening_request(session)
        if not opening:
            continue
        matched = _signals(session, patterns) if patterns else ()
        files = len({e.target for e in session.events if e.target})
        turns = sum(1 for e in session.events if e.kind is Kind.USER)
        scored.append(
            Candidate(
                skill=skill,
                session_id=session.session_id,
                harness=session.harness,
                repo=repo,
                opening_request=opening,
                matched_signals=matched,
                files_touched=files,
                user_turns=turns,
                score=len(matched) * SIGNAL_WEIGHT + min(turns, MAX_VOLUME_CONTRIBUTION),
            )
        )
    scored.sort(key=lambda c: (-c.score, c.session_id))
    return scored[:limit]


def already_fired(session: Session, skill: str, renames: Mapping[str, str]) -> bool:
    """Whether this skill fired here — such a session is not a question worth asking.

    Uses the optimistic reading deliberately. Offering a session where the skill plausibly
    loaded wastes the labeller's attention just as surely as one where it certainly did, and
    here a false negative costs more than a false positive. `renames` maps former skill names to
    current ones, so a load recorded under an old name still counts.
    """
    return any(renames.get(o.skill, o.skill) == skill and o.attempted_use for o in session.skill_observations)
