"""Second round: quickstart and changelog behaviour cases, and a changelog description comparison.

Usage: run from the repository root: python3 <this> <out-dir> <jobs>
Skill sets come from the working tree, so they hold be39a12's quickstart skill and the changelog case fixtures.
Behaviour: every case of BEHAVIOR, 3 runs with only the skill installed and 3 with no skills.
Routing: every request of ROUTING, 3 runs per description, in the full set. Met means loaded in 2 of 3 runs.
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

REPO = Path.cwd()
ROOT = Path("/var/tmp/docs-skill-evals")
BASE_SET = ROOT / "set"
SETS = ROOT / "sets-r2"
REPS = 3
CHANGELOG_CANDIDATE = (
    "Write or rework a changelog, release notes, a release body for a tag, or a change note or notice that announces "
    "one configuration, policy, or interface change to the people it affects, from commits, pull requests, or "
    "tickets, so readers see what shipped, who is affected, and what breaks. Use for CHANGELOG.md in Keep a Changelog "
    "or Common Changelog form, a hosted what's-new entry, or a dated changelog for a repository without releases. Not "
    "for commit messages (git-commits-and-recovery), an upgrade or migration guide (writing-documentation), or "
    "version bumps, tags, and publishing."
)
SKILL_DIRS = {
    "writing-developer-quickstarts": REPO / "documentation/writing-developer-quickstarts",
    "writing-changelogs": REPO / "documentation/writing-changelogs",
}
BEHAVIOR = {
    "writing-developer-quickstarts": [
        "tidy-two-steps",
        "audit-fourteen-steps",
        "rewrite-without-a-run",
        "gated-self-hosted-access",
    ],
    "writing-changelogs": ["migration-guide-stays-out"],
}
# Each routing request: its id, its fixture (or None), whether writing-changelogs should load, and the prompt.
ROUTING = [
    (
        "change-note-for-config-change",
        None,
        True,
        "Next week we switch the build cluster to a new artifact registry and the old URL stops working. Write the "
        "notice for the engineers who pull from it: what changes, who needs to act, and how to roll back.",
    ),
    (
        "removed-in-minor-release",
        "xml-export-api",
        True,
        "We're removing the XML export endpoint in the next release. Add it to CHANGELOG.md and tell me which version "
        "that release should be.",
    ),
    (
        "fresh-signing-key-rotation",
        None,
        True,
        "We're rotating the signing key for our internal package mirror on Monday. Draft the announcement for the "
        "teams that pull from it.",
    ),
    (
        "fresh-auth-header-heads-up",
        None,
        True,
        "Write the heads-up for our API customers: the v1 auth header stops working on March 1.",
    ),
    ("near-registry-postmortem", None, False, "Write a postmortem for last night's artifact registry outage."),
    (
        "near-registry-runbook",
        None,
        False,
        "Write the runbook our on-call follows to switch the build cluster to the new registry.",
    ),
]


def copy_skill(name: str, target: Path) -> None:
    shutil.copytree(SKILL_DIRS[name], target, ignore=shutil.ignore_patterns("evals"))


def plugin(path: Path) -> Path:
    (path / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    (path / ".claude-plugin" / "plugin.json").write_text('{"name": "skills", "version": "0.0.0"}\n')
    return path


def build_sets() -> None:
    if SETS.exists():
        return
    for name in SKILL_DIRS:
        copy_skill(name, plugin(SETS / f"only-{name}") / "skills" / name)
    full = SETS / "full-current"
    shutil.copytree(BASE_SET, full)
    for name in SKILL_DIRS:
        shutil.rmtree(full / "skills" / name)
        copy_skill(name, full / "skills" / name)
    cand = SETS / "full-cand"
    shutil.copytree(full, cand)
    skill_md = cand / "skills" / "writing-changelogs" / "SKILL.md"
    text, count = re.subn(
        r'^description: ".*"$',
        f'description: "{CHANGELOG_CANDIDATE}"',
        skill_md.read_text(),
        count=1,
        flags=re.MULTILINE,
    )
    if count != 1:
        raise SystemExit("description line not found")
    skill_md.write_text(text)


def run(
    run_id: str, prompt: str, fixture: Path | None, plugin_dir: Path | None, tools: str, turns: int, out: Path
) -> None:
    summary_path = out / f"{run_id}.json"
    if summary_path.exists():
        return
    workspace = Path(tempfile.mkdtemp(prefix="ws-", dir=ROOT / "runs"))
    if fixture is not None:
        shutil.copytree(fixture, workspace, dirs_exist_ok=True)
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
    if plugin_dir is not None:
        command += ["--plugin-dir", str(plugin_dir)]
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
    summary = {"id": run_id, "exit": result.returncode, "skills": skills, "result": final}
    summary_path.write_text(json.dumps(summary, indent=1))
    shutil.rmtree(workspace, ignore_errors=True)
    print(run_id, result.returncode, skills, flush=True)


def main() -> None:
    out, jobs = Path(sys.argv[1]), int(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    build_sets()
    tasks = []
    for skill, ids in BEHAVIOR.items():
        cases = {
            case["id"]: case for case in json.loads((SKILL_DIRS[skill] / "evals/behavior.json").read_text())["cases"]
        }
        for case_id in ids:
            case = cases[case_id]
            fixture = SKILL_DIRS[skill] / "evals" / case["fixture"] if "fixture" in case else None
            for rep in range(REPS):
                tasks.append(
                    (
                        f"b__{skill}__{case_id}__skill__{rep}",
                        case["prompt"],
                        fixture,
                        SETS / f"only-{skill}",
                        "Read Glob Grep Skill",
                        30,
                        out,
                    )
                )
                tasks.append(
                    (f"b__{skill}__{case_id}__control__{rep}", case["prompt"], fixture, None, "Read Glob Grep", 30, out)
                )
    for arm in ("current", "cand"):
        for request_id, fixture_name, _, prompt in ROUTING:
            fixture = SKILL_DIRS["writing-changelogs"] / "evals/fixtures" / fixture_name if fixture_name else None
            for rep in range(REPS):
                tasks.append(
                    (
                        f"r__{arm}__{request_id}__{rep}",
                        prompt,
                        fixture,
                        SETS / f"full-{arm}",
                        "Read Glob Grep Skill",
                        8,
                        out,
                    )
                )
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for future in [pool.submit(run, *task) for task in tasks]:
            future.result()


if __name__ == "__main__":
    main()
