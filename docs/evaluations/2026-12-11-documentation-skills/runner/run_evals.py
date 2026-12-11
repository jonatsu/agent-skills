"""Run the routing and behaviour cases of the documentation skills as headless Claude Code sessions.

Usage: python3 run_evals.py routing|behavior <out-dir> <jobs>
Routing: every activation case of SKILLS, REPS times, with the full skill set.
Behavior: every behaviour case once with only the skill (and its required siblings), once with no skills.
Each run writes <id>.jsonl (stream) and <id>.json (summary) into <out-dir>.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path.cwd()  # run from the repository root
ROOT = Path("/var/tmp/docs-skill-evals")
FULL_SET = ROOT / "set"
SKILLS = {
    "writing-changelogs": "documentation/writing-changelogs",
    "writing-readmes": "documentation/writing-readmes",
    "docs-code-sample-standards": "documentation/docs-code-sample-standards",
    "writing-developer-quickstarts": "documentation/writing-developer-quickstarts",
}
REQUIRED = {"writing-readmes": ["plain-language-writing"]}
REPS = 3


def single_set(skill: str) -> Path:
    target = ROOT / "sets" / skill
    if target.exists():
        return target
    (target / ".claude-plugin").mkdir(parents=True)
    (target / ".claude-plugin" / "plugin.json").write_text('{"name": "skills", "version": "0.0.0"}\n')
    for name in [skill, *REQUIRED.get(skill, [])]:
        shutil.copytree(FULL_SET / "skills" / name, target / "skills" / name)
    return target


def run(run_id: str, prompt: str, plugin: Path | None, out: Path, tools: str, turns: int) -> None:
    summary_path = out / f"{run_id}.json"
    if summary_path.exists():
        return
    workspace = Path(tempfile.mkdtemp(prefix="ws-", dir=ROOT / "runs"))
    command = [
        "claude",
        "-p",
        "--model",
        "opus",
        "--no-session-persistence",
        "--setting-sources",
        "project",
        "--output-format",
        "stream-json",
        "--verbose",
        "--max-turns",
        str(turns),
        "--allowedTools",
        *tools.split(),
        "--disallowedTools",
        "Write",
        "Edit",
        "Bash",
    ]
    if plugin is not None:
        command += ["--plugin-dir", str(plugin)]
    command += ["--", prompt]
    stream = out / f"{run_id}.jsonl"
    with stream.open("w") as handle:
        result = subprocess.run(
            command, check=False, cwd=workspace, stdout=handle, stderr=subprocess.PIPE, text=True, timeout=900
        )
    skills: list[str] = []
    final = ""
    for line in stream.read_text().splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "assistant":
            for part in event.get("message", {}).get("content", []):
                if part.get("type") == "tool_use" and part.get("name") == "Skill":
                    skills.append(str(part.get("input", {}).get("skill", "")))
        if event.get("type") == "result":
            final = str(event.get("result", ""))
    summary = {
        "id": run_id,
        "exit": result.returncode,
        "skills": skills,
        "result": final,
        "stderr": result.stderr[-500:],
    }
    summary_path.write_text(json.dumps(summary, indent=1))
    shutil.rmtree(workspace, ignore_errors=True)
    print(run_id, result.returncode, skills, flush=True)


def main() -> None:
    mode, out, jobs = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    tasks = []
    for skill, path in SKILLS.items():
        if mode == "routing":
            cases = json.loads((REPO / path / "evals/activation.json").read_text())["cases"]
            for case in cases:
                for rep in range(REPS):
                    tasks.append((f"{skill}__{case['id']}__{rep}", case["prompt"], FULL_SET, "Read Glob Grep Skill", 8))
        else:
            cases = json.loads((REPO / path / "evals/behavior.json").read_text())["cases"]
            plugin = single_set(skill)
            for case in cases:
                prompt = case["prompt"]
                tasks.append((f"{skill}__{case['id']}__skill", prompt, plugin, "Read Glob Grep Skill", 30))
                tasks.append((f"{skill}__{case['id']}__control", prompt, None, "Read Glob Grep", 30))
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = [pool.submit(run, task[0], task[1], task[2], out, task[3], task[4]) for task in tasks]
        for future in futures:
            future.result()


if __name__ == "__main__":
    main()
