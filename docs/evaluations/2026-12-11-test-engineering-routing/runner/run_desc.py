"""Compare two test-engineering descriptions on the skill's activation cases.

Usage: run from the repository root: python3 <this> <revision> <out-dir> <jobs>
Builds two plugin directories from `git archive <revision>`: every skill folder without its evals/, one with the
description at that revision and one with CANDIDATE. Runs every activation case REPS times per set in a fresh copy
of its fixture, with no instruction files. Writes one JSON summary per run: its id, exit status, and loaded skills.
"""

from __future__ import annotations

import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path.cwd()
ROOT = Path("/var/tmp/skill-routing-runs")
SKILL = "testing-and-debugging/test-engineering"
REPS = 3
CANDIDATE = (
    "Design test strategies, then write and run tests with evidence they catch real failures. Use when deciding what "
    "to test for a design or change, even before its code exists; when writing regression, bug-reproduction, unit, "
    "or integration tests; when asked whether coverage is adequate or a suite would catch a bug; or when deciding "
    "what to do with flaky tests, such as retries, quarantine, or deletion. Diagnosing why a test fails belongs to "
    "systematic-debugging, and test-first implementation to test-driven-development."
)


def build_sets(revision: str) -> dict[str, Path]:
    sets = {"current": ROOT / "set-current", "cand": ROOT / "set-cand"}
    if all(path.exists() for path in sets.values()):
        return sets
    archive = subprocess.run(["git", "archive", revision], cwd=REPO, check=True, capture_output=True).stdout
    tree = ROOT / "tree"
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(tree, filter="data")
    current = sets["current"]
    (current / ".claude-plugin").mkdir(parents=True)
    (current / ".claude-plugin" / "plugin.json").write_text('{"name": "skills", "version": "0.0.0"}\n')
    for skill_md in tree.glob("*/*/SKILL.md"):
        if skill_md.parts[len(tree.parts)] in {"checks", "docs", "tests"}:
            continue
        shutil.copytree(
            skill_md.parent, current / "skills" / skill_md.parent.name, ignore=shutil.ignore_patterns("evals")
        )
    shutil.copytree(current, sets["cand"])
    target = sets["cand"] / "skills" / "test-engineering" / "SKILL.md"
    text, count = re.subn(
        r'^description: ".*"$', f'description: "{CANDIDATE}"', target.read_text(), count=1, flags=re.MULTILINE
    )
    if count != 1:
        raise SystemExit("description line not found")
    target.write_text(text)
    shutil.rmtree(tree)
    return sets


def run(run_id: str, prompt: str, fixture: Path, plugin_dir: Path, out: Path) -> None:
    summary_path = out / f"{run_id}.json"
    if summary_path.exists():
        return
    workspace = Path(tempfile.mkdtemp(prefix="ws-", dir=ROOT / "runs"))
    shutil.copytree(fixture, workspace, dirs_exist_ok=True)
    command = [
        "claude",
        "-p",
        "--model",
        "opus",
        "--no-session-persistence",
        "--setting-sources",
        "project",
        "--plugin-dir",
        str(plugin_dir),
        "--output-format",
        "stream-json",
        "--verbose",
        "--max-turns",
        "8",
        "--allowedTools",
        "Read",
        "Glob",
        "Grep",
        "Skill",
        "--disallowedTools",
        "Write",
        "Edit",
        "Bash",
        "--",
        prompt,
    ]
    stream = ROOT / "streams" / f"{run_id}.jsonl"
    with stream.open("w") as handle:
        result = subprocess.run(
            command, check=False, cwd=workspace, stdout=handle, stderr=subprocess.DEVNULL, text=True, timeout=900
        )
    skills: list[str] = []
    for line in stream.read_text().splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "assistant":
            for part in event.get("message", {}).get("content", []):
                if part.get("type") == "tool_use" and part.get("name") == "Skill":
                    skills.append(str(part.get("input", {}).get("skill", "")))
    summary_path.write_text(json.dumps({"id": run_id, "exit": result.returncode, "skills": skills}, indent=1) + "\n")
    shutil.rmtree(workspace, ignore_errors=True)
    print(run_id, result.returncode, skills, flush=True)


def main() -> None:
    revision, out, jobs = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    for sub in ("runs", "streams"):
        (ROOT / sub).mkdir(parents=True, exist_ok=True)
    sets = build_sets(revision)
    evals = REPO / SKILL / "evals"
    cases = json.loads((evals / "activation.json").read_text())["cases"]
    tasks = [
        (f"{arm}__{case['id']}__{rep}", case["prompt"], evals / case["fixture"], plugin_dir, out)
        for arm, plugin_dir in sets.items()
        for case in cases
        for rep in range(REPS)
    ]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for future in [pool.submit(run, *task) for task in tasks]:
            future.result()


if __name__ == "__main__":
    main()
