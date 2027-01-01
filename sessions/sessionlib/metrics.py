"""Counts computed over a complete event stream.

Every metric is derived from the whole session, never from whatever an excerpt happened to
keep. That is the property the grounding contract rests on: an event a judge cannot see
still counts, so the judge can be told what it is missing in the same units it is reading.

Nothing here interprets. Thirteen edits to one file is iterative authoring or thrashing
depending on context this module does not have, and a module that guesses produces a number
indistinguishable downstream from one that was measured.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime

import attrs

from sessionlib.events import Kind, Session


@attrs.frozen
class Metrics:
    """Whole-session counts, addressed by the dotted ids a judge cites."""

    values: dict[str, int | float | list[str]]
    error_fidelity: str

    def get(self, metric_id: str) -> int | float | list[str] | None:
        return self.values.get(metric_id)

    def ids(self) -> list[str]:
        return sorted(self.values)


def _span_seconds(stamps: list[str]) -> float | None:
    """Seconds between the first and last timestamp, or None if fewer than two parse.

    Timestamps are compared as aware datetimes. A naive one would compare wrong against an
    offset-bearing sibling rather than failing, so anything unparseable is dropped instead.
    """
    parsed: list[datetime] = []
    for stamp in stamps:
        try:
            moment = datetime.fromisoformat(stamp)
        except ValueError:
            continue
        if moment.tzinfo is not None:
            parsed.append(moment)
    if len(parsed) < 2:
        return None
    return (max(parsed) - min(parsed)).total_seconds()


def compute(session: Session) -> Metrics:
    """Derive every metric id from the full stream."""
    values: dict[str, int | float | list[str]] = {}
    by_name: Counter[str] = Counter()
    errors_by_tool: Counter[str] = Counter()
    targets: Counter[str] = Counter()
    skills: list[str] = []
    stamps: list[str] = []

    # A tool result carries no tool name of its own, so an error is attributed to the most
    # recent call. Correct for the sequential case, which is every case in these formats.
    last_call = "unknown"

    for event in session.events:
        if event.ts:
            stamps.append(event.ts)
        if event.kind in (Kind.TOOL_CALL, Kind.SKILL_LOAD):
            by_name[event.name or "unknown"] += 1
            last_call = event.name or "unknown"
            if event.target:
                targets[event.target] += 1
        if event.kind is Kind.SKILL_LOAD and event.skill:
            skills.append(event.skill)
        if event.kind is Kind.TOOL_RESULT and event.is_error:
            errors_by_tool[last_call] += 1

    kinds = Counter(event.kind for event in session.events)
    values["turns.user"] = kinds[Kind.USER]
    values["turns.assistant"] = kinds[Kind.ASSISTANT]
    values["tools.total"] = kinds[Kind.TOOL_CALL] + kinds[Kind.SKILL_LOAD]
    values["errors.count"] = sum(errors_by_tool.values())
    values["targets.touched"] = len(targets)
    values["targets.max_repeat"] = max(targets.values(), default=0)
    values["skills.invoked"] = sorted(set(skills))
    values["skills.count"] = len(set(skills))
    values["volume.events"] = len(session.events)
    values["volume.raw_bytes"] = session.raw_bytes

    for name, count in by_name.items():
        values[f"tools.by_name.{name}"] = count
    for name, count in errors_by_tool.items():
        values[f"errors.by_tool.{name}"] = count
    for target, count in targets.items():
        if count > 1:
            values[f"targets.repeat.{target}"] = count

    span = _span_seconds(stamps)
    if span is not None:
        values["span.seconds"] = span

    return Metrics(values=values, error_fidelity=session.error_fidelity)
