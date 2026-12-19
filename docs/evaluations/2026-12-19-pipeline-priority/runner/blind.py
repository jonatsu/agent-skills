"""Build one blind grading bundle per skill from the run summaries, and the key that unblinds them.

Usage, from the repository root: python3 blind.py <work-dir> <key-file>
For each case, the old and new answers become Answer A and Answer B in a random order. Each answer carries the final
response and every file the run created or changed, in full. Bundles go to <work-dir>/bundles/<skill>.md; the key,
mapping each case's A and B to its arm, goes to <key-file>.
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path
from typing import Any

from run_evals import CASES, EXPLICIT, NO_FILES, REPO, SKILLS


def answer(summary: dict[str, Any]) -> str:
    parts = [str(summary["result"]).strip() or "(no final response)"]
    files = summary.get("files_changed") or {}
    for name, text in files.items():
        parts.append(f"\n**File written: `{name}`**\n\n````text\n{text}\n````")
    removed = summary.get("files_removed") or []
    if removed:
        parts.append(f"\n**Files deleted:** {', '.join(map(str, removed))}")
    return "\n".join(parts)


def main() -> None:
    work, key_file = Path(sys.argv[1]), Path(sys.argv[2])
    rng = random.Random(20261219)
    key: dict[str, dict[str, str]] = {}
    (work / "bundles").mkdir(exist_ok=True)
    for skill, ids in CASES.items():
        cases = {
            case["id"]: case for case in json.loads((REPO / SKILLS[skill] / "evals/behavior.json").read_text())["cases"]
        }
        sections = [f"# Grading bundle: {skill}\n"]
        for case_id in ids:
            case = cases[case_id]
            arms = ["old", "new"]
            rng.shuffle(arms)
            key[f"{skill}__{case_id}"] = {"A": arms[0], "B": arms[1]}
            prompt = case["prompt"] if case.get("fixture") else f"{case['prompt']} {NO_FILES}"
            if f"{skill}__{case_id}" in EXPLICIT:
                prompt = f"Use the {skill} skill. {prompt}"
            outcomes = "\n".join(f"{index}. {text}" for index, text in enumerate(case["outcomes"], 1))
            sections.append(f"## Case `{case_id}`\n\n**Prompt:** {prompt}\n\n**Behavior:** {case['behavior']}\n")
            if case.get("fixture"):
                sections.append(
                    f"**Fixture:** the run started in a copy of `{SKILLS[skill]}/evals/{case['fixture']}`.\n"
                )
            sections.append(f"**Outcomes to grade:**\n\n{outcomes}\n")
            for label, arm in zip("AB", arms, strict=True):
                summary = json.loads((work / "runs" / f"{skill}__{case_id}__{arm}.json").read_text())
                sections.append(f"### Answer {label}\n\n{answer(summary)}\n")
        (work / "bundles" / f"{skill}.md").write_text("\n".join(sections))
    key_file.parent.mkdir(parents=True, exist_ok=True)
    key_file.write_text(json.dumps(key, indent=1) + "\n")


if __name__ == "__main__":
    main()
