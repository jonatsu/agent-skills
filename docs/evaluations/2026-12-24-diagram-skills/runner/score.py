"""Unblind the grades and tally them per case and arm.

Usage, from the repository root: python3 score.py <work-dir> <key-file> <grades-dir>
Prints a Markdown table: per case and arm, outcomes met, partial, and missed over both runs, the skills each run
loaded, and the defects the grader noted. A partial counts as half in the score column.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any


def main() -> None:
    work, key_file, grades_dir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    key = json.loads(key_file.read_text())
    rows = []
    totals: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for case_key, answers in key.items():
        grades = json.loads((grades_dir / f"{case_key}.json").read_text())["answers"]
        per_arm: dict[str, dict[str, Any]] = {}
        for number, run_id in answers.items():
            arm = run_id.split("__")[1]
            entry = per_arm.setdefault(arm, {"met": 0, "partial": 0, "missed": 0, "skills": [], "defects": 0})
            for outcome in grades[number]["outcomes"]:
                entry[outcome["verdict"]] += 1
            entry["defects"] += len(grades[number]["defects"])
            summary = json.loads((work / "runs" / f"{run_id}.json").read_text())
            entry["skills"].append("+".join(s.removeprefix("skills:") for s in summary["skills"]) or "none")
        for arm in ("before", "after"):
            e = per_arm[arm]
            graded = e["met"] + e["partial"] + e["missed"]
            score = e["met"] + e["partial"] / 2
            totals[arm][0] += score
            totals[arm][1] += graded
            rows.append(
                f"| {case_key} | {arm} | {e['met']} | {e['partial']} | {e['missed']} | {score:g}/{graded} "
                f"| {', '.join(e['skills'])} | {e['defects']} |"
            )
    print("| Case | Arm | Met | Partial | Missed | Score | Skills loaded per run | Defects |")
    print("| -- | -- | -- | -- | -- | -- | -- | -- |")
    print("\n".join(rows))
    for arm, (score, graded) in totals.items():
        print(f"\n{arm}: {score:g} of {graded:g} ({100 * score / graded:.0f} %)")


if __name__ == "__main__":
    main()
