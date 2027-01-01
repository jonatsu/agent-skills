"""Excerpt selection: anchors, windows, and gaps that declare what they hid.

Head-and-tail truncation deletes the middle of a session, and the middle is where rework
lives — so the longer and more wasteful a session, the more of its waste is removed before
anyone reads it. This selects around events of interest instead of by position, and every
run of dropped events is replaced by a marker carrying its own census.

The census is the point. An unread stretch becomes a known quantity in the same units the
metrics use, rather than an invisible one.
"""

from __future__ import annotations

from collections import Counter

import attrs

from sessionlib.events import Event, Kind, Session


@attrs.frozen
class Gap:
    """A run of omitted events, described by what it contained."""

    start_seq: int
    end_seq: int
    count: int
    tools: dict[str, int]
    errors: int
    user_turns: int

    def render(self) -> str:
        tools = ", ".join(f"{name} {n}" for name, n in sorted(self.tools.items()))
        detail = f"{self.count} events omitted"
        if tools:
            detail += f" — {sum(self.tools.values())} tool calls ({tools})"
        # Under the current anchor rule these are always zero, so printing them every time
        # would train a reader to skip the line that matters when it stops being zero.
        # They are still counted, and `test_gap_never_hides_an_error_or_a_user_turn` fails
        # loudly if a change to anchoring ever lets one through.
        if self.errors:
            detail += f", {self.errors} errors"
        if self.user_turns:
            detail += f", {self.user_turns} user turns"
        return f"[gap: seq {self.start_seq}-{self.end_seq}, {detail}]"


@attrs.frozen
class Degradation:
    """What the budget ladder actually did, so a reader can see the cost it paid.

    A truncation nobody can see is the defect this tool exists to fix; a truncation the
    reader is told about is a cost. Every field here is emitted in the output document.
    """

    budget_bytes: int
    window_used: int
    assistant_cap: int | None = None
    machine_cap: int = 0
    user_cap: int | None = None
    exceeded: bool = False


@attrs.frozen
class Excerpt:
    """Selected events in order, with the gaps between them."""

    events: tuple[Event, ...]
    gaps: tuple[Gap, ...]
    anchor_count: int
    truncated_events: int = 0
    degradation: Degradation | None = None

    def text_bytes(self) -> int:
        body = sum(len(event.text.encode()) for event in self.events)
        return body + sum(len(gap.render().encode()) for gap in self.gaps)


# Uncapped, tool-call arguments make up about half of an excerpt, because a Write or Edit
# argument carries the whole file body. Capping them halves a typical excerpt while leaving user text, the
# highest-signal content, untouched. The judge needs to know a file was written and which
# one, never its contents.
TOOL_TEXT_CAP = 200

TRUNCATION_SUFFIX = "…[truncated]"

# The ladder, in the order it must degrade: shrink the window
# first, then model prose, then machine text below its standing cap, and only then human
# text. Each rung halves the one before it, so the sequence needs no separate justification
# per value — what matters is the order, and that the last rung stops at a floor.
ASSISTANT_CAP_LADDER = (4000, 2000, 1000, 500)
MACHINE_CAP_LADDER = (100, 50)

# A user turn is the cheapest, highest-signal content in a session and the last thing cut. It
# is never taken below this, because a correction the judge cannot read cannot be weighed —
# past this point the excerpt is emitted over budget instead.
USER_TEXT_FLOOR = 2000
USER_CAP_LADDER = (8000, 4000, USER_TEXT_FLOOR)


def _cap(event: Event, machine_limit: int, assistant_limit: int | None, user_limit: int | None) -> tuple[Event, bool]:
    """Shorten one event's text against the cap that applies to its kind.

    Args:
        event: The event to cap.
        machine_limit: Applies to everything that is neither `user` nor `assistant`.
        assistant_limit: Model prose, or None to leave it uncapped.
        user_limit: Human prose, or None to leave it uncapped. Never below `USER_TEXT_FLOOR`.

    Returns:
        The event and whether it was shortened. An unchanged event is returned as-is rather
        than rebuilt, so identity holds where nothing was cut.
    """
    if event.kind is Kind.USER:
        limit = user_limit if user_limit is None else max(user_limit, USER_TEXT_FLOOR)
    elif event.kind is Kind.ASSISTANT:
        limit = assistant_limit
    else:
        limit = machine_limit
    if limit is None or limit <= 0 or len(event.text) <= limit:
        return event, False
    return attrs.evolve(event, text=event.text[:limit] + TRUNCATION_SUFFIX), True


def anchor_seqs(session: Session, repeat_threshold: int) -> set[int]:
    """Events that must survive any budget.

    A user turn is always an anchor: it is the cheapest, highest-signal content in a
    session, and a correction the judge never sees cannot be weighed.
    """
    target_counts: Counter[str] = Counter()
    for event in session.events:
        if event.target:
            target_counts[event.target] += 1

    hot = {target for target, count in target_counts.items() if count >= repeat_threshold}
    seen: Counter[str] = Counter()
    anchors: set[int] = set()

    for event in session.events:
        if (
            event.kind is Kind.USER
            or event.kind is Kind.SKILL_LOAD
            or (event.kind is Kind.TOOL_RESULT and event.is_error)
        ):
            anchors.add(event.seq)
        if event.target and event.target in hot:
            seen[event.target] += 1
            # The first touch is ordinary; every touch after it is the repetition.
            if seen[event.target] > 1:
                anchors.add(event.seq)

    return anchors


def select(
    session: Session,
    window: int,
    repeat_threshold: int,
    tool_text_cap: int = TOOL_TEXT_CAP,
    budget_bytes: int | None = None,
) -> Excerpt:
    """Build an excerpt, degrading down the ladder until it fits a byte budget.

    Args:
        session: The parsed session to excerpt.
        window: Events kept either side of each anchor, before any degradation.
        repeat_threshold: Touches of one target before the repeats become anchors.
        tool_text_cap: Standing cap on machine text, applied whether or not a budget is set.
        budget_bytes: Target size, or None for the historical behaviour of no budget at all.

    Returns:
        The excerpt. When a budget was given, `degradation` records which rungs were used;
        when the anchors alone still exceed it, `degradation.exceeded` is true and the
        excerpt is emitted over budget rather than silently trimmed. A session with that many
        errors and corrections is precisely the one worth reading whole.
    """
    if budget_bytes is None:
        return _build(session, window, repeat_threshold, tool_text_cap)

    # Rung 1: shrink the window toward zero before touching any text.
    used = window
    excerpt = _build(session, used, repeat_threshold, tool_text_cap)
    while used > 0 and excerpt.text_bytes() > budget_bytes:
        used -= 1
        excerpt = _build(session, used, repeat_threshold, tool_text_cap)
    if excerpt.text_bytes() <= budget_bytes:
        return _with(excerpt, Degradation(budget_bytes, used, machine_cap=tool_text_cap))

    # Rungs 2-4: model prose, then machine text below its standing cap, then human text.
    assistant_cap: int | None = None
    machine_cap = tool_text_cap
    user_cap: int | None = None

    # Each rung is tried in turn and the previous rungs stay applied, so the ladder only ever
    # tightens. The loop below walks the three ladders in that order.
    for rung_kind, ladder in (
        ("assistant", ASSISTANT_CAP_LADDER),
        ("machine", MACHINE_CAP_LADDER),
        ("user", USER_CAP_LADDER),
    ):
        for rung in ladder:
            if rung_kind == "assistant":
                assistant_cap = rung
            elif rung_kind == "machine":
                machine_cap = rung
            else:
                user_cap = rung
            excerpt = _build(
                session,
                0,
                repeat_threshold,
                machine_cap=machine_cap,
                assistant_cap=assistant_cap,
                user_cap=user_cap,
            )
            if excerpt.text_bytes() <= budget_bytes:
                return _with(
                    excerpt,
                    Degradation(budget_bytes, 0, assistant_cap, machine_cap, user_cap),
                )

    return _with(
        excerpt,
        Degradation(budget_bytes, 0, assistant_cap, machine_cap, user_cap, exceeded=True),
    )


def _with(excerpt: Excerpt, degradation: Degradation) -> Excerpt:
    return attrs.evolve(excerpt, degradation=degradation)


def _build(
    session: Session,
    window: int,
    repeat_threshold: int,
    machine_cap: int = TOOL_TEXT_CAP,
    assistant_cap: int | None = None,
    user_cap: int | None = None,
) -> Excerpt:
    """One excerpt at fixed settings. The budget ladder calls this repeatedly."""
    anchors = anchor_seqs(session, repeat_threshold)
    by_seq = {event.seq: event for event in session.events}

    keep: set[int] = set()
    for seq in anchors:
        for offset in range(-window, window + 1):
            if seq + offset in by_seq:
                keep.add(seq + offset)

    events: list[Event] = []
    gaps: list[Gap] = []
    run: list[Event] = []

    def flush() -> None:
        if not run:
            return
        tools = Counter(e.name or "unknown" for e in run if e.kind is Kind.TOOL_CALL)
        gaps.append(
            Gap(
                start_seq=run[0].seq,
                end_seq=run[-1].seq,
                count=len(run),
                tools=dict(tools),
                errors=sum(1 for e in run if e.kind is Kind.TOOL_RESULT and e.is_error),
                user_turns=sum(1 for e in run if e.kind is Kind.USER),
            )
        )
        run.clear()

    truncated = 0
    for event in session.events:
        if event.seq in keep:
            flush()
            capped, was_cut = _cap(event, machine_cap, assistant_cap, user_cap)
            truncated += int(was_cut)
            events.append(capped)
        else:
            run.append(event)
    flush()

    return Excerpt(
        events=tuple(events),
        gaps=tuple(gaps),
        anchor_count=len(anchors),
        truncated_events=truncated,
    )
