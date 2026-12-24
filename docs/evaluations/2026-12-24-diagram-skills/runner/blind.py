"""Build one blind grading bundle per case from the run summaries, and the key that unblinds them.

Usage, from the repository root: python3 blind.py <work-dir> <key-file>
Each case's runs become Answer 1 to Answer N in a seeded random order. Each answer carries the final reply, every tool
call in order, and every file the run created or changed. Diagram skill names are replaced with <skill>, because the
before arm cannot load the new skills and the name alone would reveal the arm. Bundles go to
<work-dir>/bundles/<case-key>.md, for each case with runs in <work-dir>; the key, mapping each case and answer number to its run id, goes to <key-file>.
"""

from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

from run_evals import CASE_SKILLS, GROUP, REPO

SKILL_NAMES = re.compile(r"(skills:)?(diagram-design|plantuml-diagrams|mermaid-diagrams|drawio-diagrams|svg-diagrams)")


def mask(text: str) -> str:
    return SKILL_NAMES.sub("<skill>", re.sub(r"sets/(before|after)/", "sets/<arm>/", text))


def fence(text: str) -> str:
    return f"`````text\n{text.rstrip()}\n`````\n"


def main() -> None:
    work, key_file = Path(sys.argv[1]), Path(sys.argv[2])
    (work / "bundles").mkdir(exist_ok=True)
    key: dict[str, dict[str, str]] = {}
    for skill in CASE_SKILLS:
        spec = json.loads((REPO / GROUP / skill / "evals/behavior.json").read_text())
        for case in spec["cases"]:
            case_key = f"{skill}--{case['id']}"
            runs = sorted((work / "runs").glob(f"{case_key}__*.json"))
            if not runs:
                continue
            random.Random(f"20261224-{case_key}").shuffle(runs)
            outcomes = "\n".join(f"{i}. {text}" for i, text in enumerate(case["outcomes"], 1))
            parts = [
                f"# Grading bundle: {case['id']}\n",
                f"**Prompt:** {case['prompt']}\n",
                f"**Behavior:** {case['behavior']}\n",
                f"**Grading rule:** {spec['run_contract']['grading']}\n",
                f"**Outcomes to grade:**\n\n{outcomes}\n",
            ]
            key[case_key] = {}
            for number, path in enumerate(runs, 1):
                summary = json.loads(path.read_text())
                key[case_key][str(number)] = summary["id"]
                calls = "\n".join(f"{i}. {mask(c)}" for i, c in enumerate(summary["tool_calls"], 1)) or "(none)"
                parts.append(f"## Answer {number}\n\n### Tool calls in order\n\n{fence(calls)}")
                for name, text in summary["files_changed"].items():
                    parts.append(f"### File written: `{name}`\n\n{fence(mask(text))}")
                reply = mask(summary["result"].strip()) or "(no final reply)"
                parts.append(f"### Final reply\n\n{fence(reply)}")
            (work / "bundles" / f"{case_key}.md").write_text("\n".join(parts))
    key_file.parent.mkdir(parents=True, exist_ok=True)
    key_file.write_text(json.dumps(key, indent=1) + "\n")


if __name__ == "__main__":
    main()
