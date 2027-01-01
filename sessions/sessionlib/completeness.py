"""What a reader looked at, and what it could not use.

Much of a session file is UI state that the readers skip, which is fine. This record says what
they skipped, so a consumer can tell a quiet session from a badly parsed one.

**Counting outer record types is not enough.** Both readers dispatch again inside a record
they accepted: Codex on ``payload.type``, Claude on the content-block type. Valid JSON
carrying an unsupported nested shape therefore disappears inside a record counted as
consumed, and no outer-type counter fires. That is the gap an adapter cannot see either: it
can certify complete raw capture while the reader silently loses evidence. So the accounting
happens at every dispatch boundary.

This is a diagnostic contract, not a promise of exhaustive format support. The reader still
need not understand every nested shape; it must stop losing them in silence.
"""

from __future__ import annotations

from collections import Counter

import attrs


@attrs.frozen
class Completeness:
    """One session's parse accounting. Emitted whether or not anything went wrong."""

    records_total: int = 0
    records_inspected: int = 0
    events_emitted: int = 0
    ignored_by_rule: dict[str, int] = attrs.field(factory=dict)
    unknown_outer_types: dict[str, int] = attrs.field(factory=dict)
    unknown_nested_types: dict[str, dict[str, int]] = attrs.field(factory=dict)
    invalid_shape: dict[str, int] = attrs.field(factory=dict)
    unparseable: int = 0
    compaction_events: int = 0
    truncated: bool = False

    @property
    def accounted(self) -> int:
        """Records the reader can name a disposition for.

        Every record must land in exactly one bucket, so this equalling `records_total` is
        the invariant that keeps a future reader branch from adding a silent `continue`.

        `compaction_events` is deliberately absent: a compaction record is *also* ignored by
        rule or inspected, so the flag marks a record rather than dispositioning it. Adding
        it here over-counted Claude sessions by exactly their compaction count.
        """
        return (
            self.records_inspected
            + sum(self.ignored_by_rule.values())
            + sum(self.unknown_outer_types.values())
            + self.unparseable
        )

    @property
    def clean(self) -> bool:
        """True when nothing was lost that the reader could not name.

        The observational lane ignores this and reads the session anyway; the harness uses
        it to withhold a clean verdict. Tolerance belongs to the consumer, which is why this
        is a property to be asked rather than a rule the reader enforces.
        """
        return (
            not self.unknown_outer_types
            and not self.unknown_nested_types
            and not self.invalid_shape
            and self.unparseable == 0
            and not self.truncated
        )


class Accounting:
    """Mutable accumulator a reader fills as it parses, frozen into `Completeness` at the end.

    Deliberately not an `attrs` value type: it exists to be mutated once per record in a hot
    loop, and `attrs.evolve` per record would allocate a new object for every line of a
    3 MB file.
    """

    def __init__(self) -> None:
        self.records_total = 0
        self.records_inspected = 0
        self.events_emitted = 0
        self.ignored_by_rule: Counter[str] = Counter()
        self.unknown_outer_types: Counter[str] = Counter()
        self.unknown_nested: dict[str, Counter[str]] = {}
        self.invalid_shape: Counter[str] = Counter()
        self.unparseable = 0
        self.compaction_events = 0
        self.truncated = False

    def record(self) -> None:
        self.records_total += 1

    def inspected(self) -> None:
        self.records_inspected += 1

    def emitted(self, count: int) -> None:
        self.events_emitted += count

    def ignored(self, record_type: str) -> None:
        self.ignored_by_rule[record_type] += 1

    def unknown_outer(self, record_type: str) -> None:
        self.unknown_outer_types[record_type] += 1

    def unknown_nested_type(self, context: str, nested_type: str) -> None:
        """A type the reader dispatches on but does not handle, inside an accepted record."""
        self.unknown_nested.setdefault(context, Counter())[nested_type] += 1

    def invalid(self, context: str) -> None:
        """A supported type whose content could not be used — the shape was wrong."""
        self.invalid_shape[context] += 1

    def bad_line(self) -> None:
        self.unparseable += 1

    def compaction(self) -> None:
        self.compaction_events += 1

    def freeze(self) -> Completeness:
        return Completeness(
            records_total=self.records_total,
            records_inspected=self.records_inspected,
            events_emitted=self.events_emitted,
            ignored_by_rule=dict(self.ignored_by_rule),
            unknown_outer_types=dict(self.unknown_outer_types),
            unknown_nested_types={k: dict(v) for k, v in self.unknown_nested.items()},
            invalid_shape=dict(self.invalid_shape),
            unparseable=self.unparseable,
            compaction_events=self.compaction_events,
            truncated=self.truncated,
        )
