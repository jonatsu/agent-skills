"""Unblind the graders' marks and score each case by arm.

Usage, from the repository root:
    python3 score.py <grades-dir> <key-file> <out-file>

Reads one `<skill>.json` per grader from <grades-dir>, maps each case's A and B
back to the old and new arms with <key-file>, and writes the unblinded marks
plus a per-case score (met = 1, partial = 0.5, missed = 0) to <out-file>.
"""

import json
import sys
from pathlib import Path

POINTS = {"met": 1.0, "partial": 0.5, "missed": 0.0}


def main() -> int:
    grades_dir, key_file, out_file = (Path(arg) for arg in sys.argv[1:4])
    key = json.loads(key_file.read_text())
    cases = {}
    for grade_file in sorted(grades_dir.glob("*.json")):
        grades = json.loads(grade_file.read_text())
        skill = grades["skill"]
        for case, labels in grades["cases"].items():
            arms = key[f"{skill}__{case}"]
            entry = {}
            for label, marks in labels.items():
                arm = arms[label]
                entry[arm] = {
                    "score": sum(POINTS[m["mark"]] for m in marks),
                    "marks": marks,
                }
            entry["outcomes"] = len(entry["old"]["marks"])
            cases[f"{skill}__{case}"] = entry
    missing = sorted(set(key) - set(cases))
    if missing:
        print("ungraded cases: " + ", ".join(missing), file=sys.stderr)
        return 1
    Path(out_file).write_text(json.dumps(cases, indent=2) + "\n")
    for name, entry in sorted(cases.items()):
        print(f"{name}\told {entry['old']['score']}\tnew {entry['new']['score']}\tof {entry['outcomes']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
