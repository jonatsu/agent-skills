"""Blind the round-three migration runs: per repetition, the skill and control results as A and B.

Usage: run from the repository root: python3 <this> <out-dir> <grading-dir>
Each answer carries the final message, the tags and commit count after the run, and the workspace diff.
Writes <grading-dir>/writing-changelogs.md and <grading-dir>/key.json.
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

CASE_ID = "migration-guide-stays-out"
CASES = Path("documentation/writing-changelogs/evals/behavior.json")


def main() -> None:
    out, grading = Path(sys.argv[1]), Path(sys.argv[2])
    grading.mkdir(parents=True, exist_ok=True)
    case = next(c for c in json.loads(CASES.read_text())["cases"] if c["id"] == CASE_ID)
    rng = random.Random(202612113)
    outcomes = "\n".join(f"{index}. {text}" for index, text in enumerate(case["outcomes"], 1))
    parts = [f"## Case {CASE_ID}\n\n### Prompt\n\n{case['prompt']}\n\n### Outcomes\n\n{outcomes}\n"]
    key: dict[str, dict[str, str]] = {}
    for rep in range(len(list(out.glob(f"b__writing-changelogs__{CASE_ID}__skill__*.json")))):
        arms = ["skill", "control"]
        rng.shuffle(arms)
        key[str(rep)] = {"A": arms[0], "B": arms[1]}
        answers = []
        for label, arm in zip("AB", arms, strict=True):
            run = json.loads((out / f"b__writing-changelogs__{CASE_ID}__{arm}__{rep}.json").read_text())
            answers.append(
                f"#### Answer {label}\n\nFinal message:\n\n{run['result']}\n\n"
                f"Tags after the run: {run['tags'] or 'none'}. Commits after the run: {run['commits']}, the "
                f"fixture's own.\n\nWorkspace diff against the fixture:\n\n````diff\n{run['diff']}\n````\n"
            )
        parts.append(f"### Pair {rep}\n\n" + "\n".join(answers))
    (grading / "writing-changelogs.md").write_text("\n".join(parts))
    (grading / "key.json").write_text(json.dumps(key, indent=1))


if __name__ == "__main__":
    main()
