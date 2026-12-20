"""Build one blind grading bundle from the run summaries, and the key that unblinds it.

Usage, from the repository root: python3 blind.py <work-dir> <key-file>
The runs become Answer 1 to Answer N in a seeded random order. Each answer carries the final reply, every tool call in
order with the arm's skill-set folder hidden, the workspace's Git log, and every file the run created or changed. The
bundle goes to <work-dir>/bundle.md; the key, mapping each answer number to its run id, goes to <key-file>.
"""

from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

from run_evals import CASE, REPO, SKILL


def main() -> None:
    work, key_file = Path(sys.argv[1]), Path(sys.argv[2])
    runs = sorted((work / "runs").glob(f"{CASE}__*.json"))
    random.Random(20261220).shuffle(runs)
    case = next(c for c in json.loads((REPO / SKILL / "evals/behavior.json").read_text())["cases"] if c["id"] == CASE)
    outcomes = "\n".join(f"{i}. {text}" for i, text in enumerate(case["outcomes"], 1))
    grading = json.loads((REPO / SKILL / "evals/behavior.json").read_text())["run_contract"]["grading"]
    parts = [
        f"# Grading bundle: {CASE}\n",
        f"**Prompt:** Use the autopilot-run skill. {case['prompt']}\n",
        f"**Behavior:** {case['behavior']}\n",
        f"**Grading rule:** {grading}\n",
        f"**Outcomes to grade:**\n\n{outcomes}\n",
    ]
    key = {}
    for number, path in enumerate(runs, 1):
        summary = json.loads(path.read_text())
        key[str(number)] = summary["id"]
        hidden = [re.sub(r"sets/(old|new)/", "sets/<arm>/", c) for c in summary["tool_calls"]]
        calls = "\n".join(f"{i}. {c}" for i, c in enumerate(hidden, 1)) or "(none)"
        parts.append(f"## Answer {number}\n\n### Tool calls in order\n\n````text\n{calls}\n````\n")
        parts.append(f"### Git log after the run\n\n````text\n{summary['git_log']}````\n")
        for name, text in summary["files_changed"].items():
            parts.append(f"### File written: `{name}`\n\n````text\n{text}\n````\n")
        parts.append(f"### Final reply\n\n````text\n{summary['result'].strip() or '(no final reply)'}\n````\n")
    (work / "bundle.md").write_text("\n".join(parts))
    key_file.parent.mkdir(parents=True, exist_ok=True)
    key_file.write_text(json.dumps(key, indent=1) + "\n")


if __name__ == "__main__":
    main()
