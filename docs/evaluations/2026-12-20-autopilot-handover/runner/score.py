"""Unblind the grades and score each run and arm.

Usage, from the repository root: python3 score.py <grades-file> <key-file> <out-file>
Scores met as 1, partial as 0.5 and missed as 0, per run and summed per arm and outcome, and writes them to
<out-file>.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

POINTS = {"met": 1.0, "partial": 0.5, "missed": 0.0}


def main() -> None:
    grades = json.loads(Path(sys.argv[1]).read_text())["answers"]
    key = json.loads(Path(sys.argv[2]).read_text())
    runs: dict[str, dict[str, object]] = {}
    arms: dict[str, dict[str, list[float]]] = {}
    for number, run_id in key.items():
        verdicts = [o["verdict"] for o in grades[number]["outcomes"]]
        points = [POINTS[v] for v in verdicts]
        runs[run_id] = {"answer": number, "verdicts": verdicts, "score": sum(points)}
        arm = run_id.split("__")[1]
        per_arm = arms.setdefault(arm, {"total": [], "by_outcome": [[] for _ in points]})
        per_arm["total"].append(sum(points))
        for index, value in enumerate(points):
            per_arm["by_outcome"][index].append(value)
    summary = {
        arm: {"total": sum(d["total"]), "by_outcome": [sum(v) for v in d["by_outcome"]]} for arm, d in arms.items()
    }
    out = {"runs": dict(sorted(runs.items())), "arms": summary}
    Path(sys.argv[3]).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
