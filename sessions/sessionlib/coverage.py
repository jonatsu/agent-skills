"""Which installed skills actually fire, counted over whole sessions.

This is the one answer in the tool that is not a judgment. `skills.invoked` comes from an
explicit `Skill` tool call or a tool call that opened a `SKILL.md`; both are facts about what
happened, verifiable against the session file. No model is involved and nothing here can be
inflated by a fluent explanation.

**A skill that never fired is not thereby a defective skill.** It may be irrelevant to the
work in the window, newly installed, or deliberately reserved for explicit invocation. This
module reports the count and refuses to name the cause; deciding which of those it is
requires reading the sessions, and that is a judgment belonging to a later step.
"""

from __future__ import annotations

import bisect
from collections import Counter
from collections.abc import Mapping
from datetime import datetime

import attrs

from sessionlib.events import Kind, Session


@attrs.frozen
class SkillUse:
    """One skill's firing record across the scanned corpus."""

    name: str
    sessions: int
    by_harness: dict[str, int]
    installed: bool
    # The older names some of these sessions recorded.
    former_names: tuple[str, ...] = ()


@attrs.frozen
class RepoCoverage:
    repo: str
    sessions: int
    sessions_with_skill: int

    @property
    def share(self) -> float:
        return self.sessions_with_skill / self.sessions if self.sessions else 0.0


@attrs.frozen
class Silent:
    """An installed skill with no recorded use, and how much chance it had.

    `opportunities` is the number of scanned sessions that ran *after* the skill last
    changed. Zero means the corpus contains no evidence either way — the skill was rewritten
    after every session in it — and reporting that as "never fired" alongside a skill that
    sat unused through two hundred sessions would put a recency artefact and a real signal
    in the same list.
    """

    name: str
    opportunities: int


@attrs.frozen
class CoverageReport:
    sessions_scanned: int
    sessions_by_harness: dict[str, int]
    sessions_with_any_skill: dict[str, int]
    used: tuple[SkillUse, ...]
    silent: tuple[Silent, ...]
    fired_but_not_installed: tuple[str, ...]
    by_repo: tuple[RepoCoverage, ...]

    @property
    def installed_count(self) -> int:
        return len([u for u in self.used if u.installed]) + len(self.silent)

    def unexercised(self, floor: int) -> tuple[Silent, ...]:
        """Silent skills with too few post-change sessions to conclude anything."""
        return tuple(s for s in self.silent if s.opportunities < floor)

    def genuinely_unused(self, floor: int) -> tuple[Silent, ...]:
        """Silent skills that had a real chance and still did not fire."""
        return tuple(s for s in self.silent if s.opportunities >= floor)


def _session_end(session: Session) -> float | None:
    """The last timestamp in a session, for comparing against a skill's change time."""
    stamps = [e.ts for e in session.events if e.ts]
    if not stamps:
        return None
    latest = max(stamps)
    try:
        return datetime.fromisoformat(latest).timestamp()
    except ValueError:
        return None


def build(
    sessions: list[tuple[Session, str]],
    installed: frozenset[str],
    changed_at: dict[str, float] | None = None,
    renames: Mapping[str, str] | None = None,
) -> CoverageReport:
    """Count skill use over `(session, repo)` pairs against the installed set.

    Args:
        sessions: Parsed sessions, each with the repository it ran in.
        installed: The skills to report silence for.
        changed_at: When each installed skill last changed, as a POSIX timestamp.
        renames: Former skill names and the current name to count each under.
    """
    changed_at = changed_at or {}
    renames = renames or {}
    session_ends = sorted(end for s, _ in sessions if (end := _session_end(s)) is not None)
    per_skill: Counter[str] = Counter()
    per_skill_harness: dict[str, Counter[str]] = {}
    former_names: dict[str, set[str]] = {}
    per_harness: Counter[str] = Counter()
    with_skill_per_harness: Counter[str] = Counter()
    repo_sessions: Counter[str] = Counter()
    repo_with_skill: Counter[str] = Counter()

    for session, repo in sessions:
        per_harness[session.harness] += 1
        repo_sessions[repo] += 1
        # Distinct skills per session, so a skill loaded three times in one conversation
        # counts once. The question is whether it fires at all, not how chatty a session was.
        #
        # Read from graded observations rather than from the event stream: an event's `skill`
        # is one label for display, while a graded observation requires a recognised operation
        # and a deployed root. A path that was only mentioned, or read from this repository's
        # own source, does not count as use.
        #
        # `attempted_use` rather than `credits_coverage`: the strict property also requires
        # delivery to be attributed, which a command reading several files cannot do for any of
        # them. That is a property of the shell an agent drives, not of its skill use, and
        # applying it here made Codex look like it used skills half as often as it does.
        fired = {o.skill for o in session.skill_observations if o.attempted_use}
        if not session.skill_observations:
            fired = {e.skill for e in session.events if e.kind is Kind.SKILL_LOAD and e.skill}
        for recorded in fired & renames.keys():
            former_names.setdefault(renames[recorded], set()).add(recorded)
        fired = {renames.get(name, name) for name in fired}
        if fired:
            with_skill_per_harness[session.harness] += 1
            repo_with_skill[repo] += 1
        for name in fired:
            per_skill[name] += 1
            per_skill_harness.setdefault(name, Counter())[session.harness] += 1

    used = tuple(
        SkillUse(
            name=name,
            sessions=count,
            by_harness=dict(per_skill_harness[name]),
            installed=name in installed,
            former_names=tuple(sorted(former_names.get(name, ()))),
        )
        for name, count in sorted(per_skill.items(), key=lambda kv: (-kv[1], kv[0]))
    )
    silent = tuple(
        Silent(
            name=name,
            # A skill changed before every session had every session as a chance; one
            # changed after them all had none. bisect counts the sessions that ran after.
            opportunities=len(session_ends) - bisect.bisect_right(session_ends, changed_at[name])
            if name in changed_at
            else len(session_ends),
        )
        for name in sorted(installed - set(per_skill))
    )
    # A skill detected but not installed means it was used from a source this scan did not
    # look at, or has since been removed. Reported rather than filtered: a silent drop here
    # would make the installed set look more complete than it is.
    stray = tuple(sorted(set(per_skill) - installed))

    by_repo = tuple(
        RepoCoverage(repo=repo, sessions=count, sessions_with_skill=repo_with_skill[repo])
        for repo, count in sorted(repo_sessions.items(), key=lambda kv: (-kv[1], kv[0]))
    )

    return CoverageReport(
        sessions_scanned=len(sessions),
        sessions_by_harness=dict(per_harness),
        sessions_with_any_skill=dict(with_skill_per_harness),
        used=used,
        silent=silent,
        fired_but_not_installed=stray,
        by_repo=by_repo,
    )
