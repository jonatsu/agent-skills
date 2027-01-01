"""Sweep the selection parameters over real sessions and report what each setting costs.

`window` and `repeat_threshold` are easy to guess and hard to guess well. This measures them instead.

The two numbers that matter per setting are the excerpt's size, which is the budget spent,
and the share of events retained, which is what the judge gets to read. Neither is a
quality measure — a smaller excerpt is not a better one — so this reports and does not rank.
"""

from __future__ import annotations

import statistics

import attrs

from sessionlib.events import Session
from sessionlib.selection import select


@attrs.frozen
class SweepPoint:
    """One (window, threshold) setting measured across a corpus."""

    window: int
    repeat_threshold: int
    sessions: int
    median_excerpt_bytes: int
    p90_excerpt_bytes: int
    median_kept_share: float
    median_gaps: int
    median_anchors: int


def _percentile(values: list[int], fraction: float) -> int:
    if not values:
        return 0
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(len(ordered) * fraction))
    return ordered[index]


def sweep(
    sessions: list[Session],
    windows: list[int],
    thresholds: list[int],
) -> list[SweepPoint]:
    """Measure every (window, threshold) combination over the same corpus."""
    points: list[SweepPoint] = []
    for window in windows:
        for threshold in thresholds:
            sizes: list[int] = []
            shares: list[float] = []
            gaps: list[int] = []
            anchors: list[int] = []
            for session in sessions:
                if not session.events:
                    continue
                excerpt = select(session, window=window, repeat_threshold=threshold)
                sizes.append(excerpt.text_bytes())
                shares.append(len(excerpt.events) / len(session.events))
                gaps.append(len(excerpt.gaps))
                anchors.append(excerpt.anchor_count)
            if not sizes:
                continue
            points.append(
                SweepPoint(
                    window=window,
                    repeat_threshold=threshold,
                    sessions=len(sizes),
                    median_excerpt_bytes=int(statistics.median(sizes)),
                    p90_excerpt_bytes=_percentile(sizes, 0.9),
                    median_kept_share=round(statistics.median(shares), 4),
                    median_gaps=int(statistics.median(gaps)),
                    median_anchors=int(statistics.median(anchors)),
                )
            )
    return points
