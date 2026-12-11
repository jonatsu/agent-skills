import re
from dataclasses import dataclass
from datetime import date

_DURATION = re.compile(r"^(\d+)(h|m|s)$")


@dataclass(frozen=True)
class Entry:
    day: date
    label: str
    minutes: float


def parse_duration(text: str) -> float:
    """Return the duration in minutes."""
    match = _DURATION.match(text.strip())
    if match is None:
        raise ValueError(f"bad duration: {text!r}")
    value, unit = int(match[1]), match[2]
    if unit == "h":
        return value * 60
    return float(value)


def parse_line(line: str) -> Entry:
    day_text, rest = line.split(" ", 1)
    label, duration = rest.rsplit(" ", 1)
    return Entry(date.fromisoformat(day_text), label, parse_duration(duration))
