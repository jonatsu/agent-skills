from collections import defaultdict

from tally.parse import Entry


def render(entries: list[Entry]) -> str:
    totals: dict[str, float] = defaultdict(float)
    for entry in entries:
        totals[entry.label] += entry.minutes
    return "\n".join(f"{label}: {minutes:.0f}m" for label, minutes in totals.items())
