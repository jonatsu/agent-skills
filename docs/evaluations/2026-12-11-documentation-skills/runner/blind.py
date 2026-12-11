"""Write one blinded grading file per skill: each case's outcomes, then two answers labelled A and B.

Usage: python3 blind.py
Writes /var/tmp/docs-skill-evals/grading/<skill>.md and a key file mapping A and B to the arms.
"""

from __future__ import annotations

import json
import random
from pathlib import Path

REPO = Path.cwd()  # run from the repository root
OUT = Path("/var/tmp/docs-skill-evals/out/behavior")
GRADING = Path("/var/tmp/docs-skill-evals/grading")
SKILLS = {
    "writing-changelogs": "documentation/writing-changelogs",
    "writing-readmes": "documentation/writing-readmes",
    "docs-code-sample-standards": "documentation/docs-code-sample-standards",
    "writing-developer-quickstarts": "documentation/writing-developer-quickstarts",
}


def main() -> None:
    GRADING.mkdir(parents=True, exist_ok=True)
    rng = random.Random(20261211)
    key: dict[str, dict[str, str]] = {}
    for skill, path in SKILLS.items():
        cases = json.loads((REPO / path / "evals/behavior.json").read_text())["cases"]
        parts = []
        for case in cases:
            arms = ["skill", "control"]
            rng.shuffle(arms)
            key[f"{skill}/{case['id']}"] = {"A": arms[0], "B": arms[1]}
            outcomes = "\n".join(f"{index}. {outcome}" for index, outcome in enumerate(case["outcomes"], 1))
            answers = []
            for label, arm in zip("AB", arms, strict=True):
                result = json.loads((OUT / f"{skill}__{case['id']}__{arm}.json").read_text())["result"]
                answers.append(f"### Answer {label}\n\n{result}\n")
            parts.append(
                f"## Case {case['id']}\n\n### Prompt\n\n{case['prompt']}\n\n### Outcomes\n\n{outcomes}\n\n"
                + "\n".join(answers)
            )
        (GRADING / f"{skill}.md").write_text("\n".join(parts))
    (GRADING.parent / "key.json").write_text(json.dumps(key, indent=1))


if __name__ == "__main__":
    main()
