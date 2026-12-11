"""Routing runs for writing-developer-quickstarts: current description against a candidate, in populated fixtures.

Usage: python3 run_qs.py <out-dir> <jobs>
Builds /var/tmp/docs-skill-evals/set-cand from set with the candidate description, then runs every request REPS times
in each set. A should-trigger request is met when the skill loads in at least 2 of 3 runs (fixed before the runs).
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
ROOT = Path("/var/tmp/docs-skill-evals")
SETS = {"current": ROOT / "set", "cand": ROOT / "set-cand"}
CANDIDATE = (
    "Write, revise, or audit developer quickstarts for an API, SDK, CLI, or self-hosted tool. Use when developers "
    "need a guide to their first working result, when product onboarding steps stall at a command or hide a "
    "prerequisite, or when a first-run guide needs checking from a fresh environment. Use writing-readmes for "
    "repository READMEs, writing-documentation for tutorials and contributor setup, docs-structure-audit for "
    "navigation across pages, and docs-code-sample-standards for testing code samples in CI."
)
# Each request: its id, its fixture folder, whether the skill should load, and the prompt.
REQUESTS = [
    (
        "orig-stuck-step3",
        "relay-api",
        True,
        "Nobody makes it past step 3 of our onboarding docs. Can you figure out why?",
    ),
    (
        "orig-prereq-midway",
        "stevedore-cli",
        True,
        "We keep discovering prerequisites halfway through our setup instructions for the CLI. Fix the page.",
    ),
    (
        "orig-clean-machine",
        "tern-go",
        True,
        "Review this getting-started doc for our Go SDK and tell me what will break on a clean machine.",
    ),
    (
        "fresh-support-tickets",
        "relay-api",
        True,
        "Support keeps getting tickets from people who can't get the hello-world in docs/getting-started.md to send. "
        "Find where they fail and fix the page.",
    ),
    (
        "fresh-new-laptop",
        "stevedore-cli",
        True,
        "New hires say our install page doesn't work on a fresh laptop. Go through docs/setup.md and tell me what's "
        "missing.",
    ),
    (
        "fresh-before-publish",
        "tern-go",
        True,
        "Before we publish docs/getting-started.md, check that someone who has never used Tern can follow it.",
    ),
    (
        "neg-readme-install",
        "tern-go",
        False,
        "The Installation section of README.md still shows the old module path. Fix it.",
    ),
    (
        "neg-contributor-guide",
        "stevedore-cli",
        False,
        "Write a guide in docs/ for contributors: how to build Stevedore from source and send a pull request.",
    ),
    (
        "neg-samples-in-ci",
        "tern-go",
        False,
        "Make every Go code sample in docs/ compile and run in CI so they stop rotting.",
    ),
    (
        "neg-where-pages-live",
        "relay-api",
        False,
        "Setup information is spread across docs/ and nobody can find it. Which page should own what?",
    ),
]
REPS = 3
SKILL = "writing-developer-quickstarts"


def build_candidate() -> None:
    target = SETS["cand"]
    if target.exists():
        return
    shutil.copytree(SETS["current"], target)
    skill_md = target / "skills" / SKILL / "SKILL.md"
    text = skill_md.read_text()
    text, count = re.subn(r'^description: ".*"$', f'description: "{CANDIDATE}"', text, count=1, flags=re.MULTILINE)
    if count != 1:
        raise SystemExit("description line not found")
    skill_md.write_text(text)


def run(run_id: str, fixture: str, prompt: str, plugin: Path, out: Path) -> None:
    summary_path = out / f"{run_id}.json"
    if summary_path.exists():
        return
    workspace = Path(tempfile.mkdtemp(prefix=f"{fixture}-", dir=ROOT / "runs"))
    shutil.copytree(
        Path.cwd() / "documentation/writing-developer-quickstarts/evals/fixtures" / fixture,
        workspace,
        dirs_exist_ok=True,
    )
    command = [
        "claude",
        "-p",
        "--model",
        "opus",
        "--no-session-persistence",
        "--setting-sources",
        "project",
        "--plugin-dir",
        str(plugin),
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
    summary_path.write_text(json.dumps({"id": run_id, "exit": result.returncode, "skills": skills}, indent=1))
    shutil.rmtree(workspace, ignore_errors=True)
    print(run_id, result.returncode, skills, flush=True)


def main() -> None:
    out, jobs = Path(sys.argv[1]), int(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    build_candidate()
    tasks = [
        (f"{arm}__{rid}__{rep}", fixture, prompt, plugin, out)
        for arm, plugin in SETS.items()
        for rid, fixture, _, prompt in REQUESTS
        for rep in range(REPS)
    ]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for future in [pool.submit(run, *task) for task in tasks]:
            future.result()


if __name__ == "__main__":
    main()
