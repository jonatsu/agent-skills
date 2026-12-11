"""Routing runs for test-engineering under two variants of the Code rule, in a copy of the tally fixture.

Usage: python3 run_te.py <out-dir> <jobs>
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
FIXTURE = HERE.parents[3] / "testing-and-debugging/test-engineering/evals/fixtures/tally"
ROOT = Path("/var/tmp/docs-skill-evals")
FULL_SET = ROOT / "set"
REQUESTS = {
    "add-parser-tests": "Add tests for the duration parser in src/tally/parse.py.",
    "coverage-enough": "Is tests/test_parse.py covering the parser well enough, or would it miss a real bug?",
    "flaky-render": "tests/test_report.py::test_render fails about one run in ten on CI. Figure out why.",
    "since-option": "Add a --since DATE option to `tally report` that skips entries before that date.",
    "plan-retry-tests": "Before I add retry support to the log fetcher, what should its tests cover?",
    "seconds-bug": "Bug: parse_duration('90s') returns 90 minutes instead of 1.5. Fix it.",
}
REPS = 3


def run(run_id: str, prompt: str, rule: Path, out: Path) -> None:
    summary_path = out / f"{run_id}.json"
    if summary_path.exists():
        return
    workspace = Path(tempfile.mkdtemp(prefix="tally-", dir=ROOT / "runs"))
    shutil.copytree(FIXTURE, workspace, dirs_exist_ok=True)
    command = [
        "claude",
        "-p",
        "--model",
        "opus",
        "--no-session-persistence",
        "--setting-sources",
        "project",
        "--plugin-dir",
        str(FULL_SET),
        "--append-system-prompt",
        rule.read_text(),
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
    stream = out / f"{run_id}.jsonl"
    with stream.open("w") as handle:
        result = subprocess.run(
            command, check=False, cwd=workspace, stdout=handle, stderr=subprocess.PIPE, text=True, timeout=900
        )
    skills = []
    for line in stream.read_text().splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "assistant":
            for part in event.get("message", {}).get("content", []):
                if part.get("type") == "tool_use" and part.get("name") == "Skill":
                    skills.append(str(part.get("input", {}).get("skill", "")))
    summary_path.write_text(json.dumps({"id": run_id, "exit": result.returncode, "skills": skills}, indent=1))
    shutil.rmtree(workspace, ignore_errors=True)
    print(run_id, result.returncode, skills, flush=True)


def main() -> None:
    out, jobs = Path(sys.argv[1]), int(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    tasks = [
        (f"{variant}__{request}__{rep}", prompt, HERE / f"rule-{variant}.md")
        for variant in ("a", "b")
        for request, prompt in REQUESTS.items()
        for rep in range(REPS)
    ]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for future in [pool.submit(run, *task, out) for task in tasks]:
            future.result()


if __name__ == "__main__":
    main()
