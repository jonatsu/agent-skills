from datetime import date

from tally.parse import Entry
from tally.report import render


def test_render():
    entries = [Entry(date(2026, 12, 1), "review", 30), Entry(date(2026, 12, 1), "design", 60)]
    assert render(entries) == "review: 30m\ndesign: 60m"
