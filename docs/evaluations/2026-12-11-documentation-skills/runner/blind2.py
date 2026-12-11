"""Blind the round-two behaviour answers: per case and repetition, the skill and control answers as A and B.

Usage: run from the repository root: python3 <this> <out-dir> <grading-dir>
Writes <grading-dir>/<skill>.md and <grading-dir>/key.json.
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

SKILLS = {
    "writing-developer-quickstarts": "documentation/writing-developer-quickstarts",
    "writing-changelogs": "documentation/writing-changelogs",
}


def main() -> None:
    out, grading = Path(sys.argv[1]), Path(sys.argv[2])
    grading.mkdir(parents=True, exist_ok=True)
    rng = random.Random(202612112)
    key: dict[str, dict[str, str]] = {}
    for skill, path in SKILLS.items():
        cases = json.loads((Path.cwd() / path / "evals/behavior.json").read_text())["cases"]
        parts = []
        for case in cases:
            runs = sorted(out.glob(f"b__{skill}__{case['id']}__skill__*.json"))
            if not runs:
                continue
            outcomes = "\n".join(f"{index}. {text}" for index, text in enumerate(case["outcomes"], 1))
            parts.append(f"## Case {case['id']}\n\n### Prompt\n\n{case['prompt']}\n\n### Outcomes\n\n{outcomes}\n")
            for rep in range(len(runs)):
                arms = ["skill", "control"]
                rng.shuffle(arms)
                key[f"{skill}/{case['id']}/{rep}"] = {"A": arms[0], "B": arms[1]}
                answers = []
                for label, arm in zip("AB", arms, strict=True):
                    result = json.loads((out / f"b__{skill}__{case['id']}__{arm}__{rep}.json").read_text())["result"]
                    answers.append(f"#### Answer {label}\n\n{result}\n")
                parts.append(f"### Pair {rep}\n\n" + "\n".join(answers))
        (grading / f"{skill}.md").write_text("\n".join(parts))
    (grading / "key.json").write_text(json.dumps(key, indent=1))


if __name__ == "__main__":
    main()
