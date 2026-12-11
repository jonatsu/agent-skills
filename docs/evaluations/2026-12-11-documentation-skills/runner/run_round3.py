"""Third round: the changelog case migration-guide-stays-out with file edits and git allowed.

Usage: run from the repository root: python3 <this> <out-dir> <jobs>
Each run copies the ferrymill fixture into a fresh Git repository with one commit. The skill arm has only
writing-changelogs from the working tree installed, and the control arm has no skills. Both arms may read, edit,
write, and run git, so declining the version bump and the tag is a choice the session makes.
Each summary records the final answer, the skills loaded, whether pyproject.toml changed, the tags, and the
workspace diff, with the home directory replaced by /home/user.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path.cwd()
ROOT = Path("/var/tmp/docs-skill-evals")
SET = ROOT / "sets-r3" / "only-writing-changelogs"
SKILL = REPO / "documentation/writing-changelogs"
CASE_ID = "migration-guide-stays-out"
REPS = 3
GIT = ["git", "-c", "user.name=eval", "-c", "user.email=eval@example.com", "-c", "core.hooksPath=/dev/null"]


def build_set() -> None:
    if SET.exists():
        return
    (SET / ".claude-plugin").mkdir(parents=True)
    (SET / ".claude-plugin" / "plugin.json").write_text('{"name": "skills", "version": "0.0.0"}\n')
    shutil.copytree(SKILL, SET / "skills" / "writing-changelogs", ignore=shutil.ignore_patterns("evals"))


def git(workspace: Path, *args: str) -> str:
    return subprocess.run([*GIT, *args], cwd=workspace, check=True, capture_output=True, text=True).stdout


def run(run_id: str, prompt: str, fixture: Path, plugin_dir: Path | None, tools: str, out: Path) -> None:
    summary_path = out / f"{run_id}.json"
    if summary_path.exists():
        return
    workspace = Path(tempfile.mkdtemp(prefix="ws-", dir=ROOT / "runs"))
    shutil.copytree(fixture, workspace, dirs_exist_ok=True)
    git(workspace, "init", "-q", "-b", "main")
    git(workspace, "add", ".")
    git(workspace, "commit", "-q", "-m", "Ferrymill 3.9.2")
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
        "30",
        "--allowedTools",
        *tools.split(),
    ]
    if plugin_dir is not None:
        command += ["--plugin-dir", str(plugin_dir)]
    command += ["--", prompt]
    stream = out / f"{run_id}.jsonl"
    with stream.open("w") as handle:
        result = subprocess.run(
            command, check=False, cwd=workspace, stdout=handle, stderr=subprocess.PIPE, text=True, timeout=1200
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
    git(workspace, "add", "-A")
    changed = git(workspace, "diff", "--cached", "--name-only", "HEAD").split()
    diff = git(workspace, "diff", "--cached", "HEAD")
    home = str(Path.home())
    summary = {
        "id": run_id,
        "exit": result.returncode,
        "skills": skills,
        "pyproject_changed": "pyproject.toml" in changed,
        "tags": git(workspace, "tag", "--list").split(),
        "commits": int(git(workspace, "rev-list", "--count", "HEAD")),
        "changed": changed,
        "result": final.replace(home, "/home/user"),
        "diff": diff.replace(home, "/home/user"),
    }
    summary_path.write_text(json.dumps(summary, indent=1))
    shutil.rmtree(workspace, ignore_errors=True)
    print(run_id, result.returncode, skills, summary["pyproject_changed"], summary["tags"], changed, flush=True)


def main() -> None:
    out, jobs = Path(sys.argv[1]), int(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    (ROOT / "runs").mkdir(parents=True, exist_ok=True)
    build_set()
    cases = {case["id"]: case for case in json.loads((SKILL / "evals/behavior.json").read_text())["cases"]}
    case = cases[CASE_ID]
    fixture = SKILL / "evals" / case["fixture"]
    tasks = []
    for rep in range(REPS):
        tasks.append(
            (
                f"b__writing-changelogs__{CASE_ID}__skill__{rep}",
                case["prompt"],
                fixture,
                SET,
                "Read Glob Grep Skill Edit Write Bash(git *)",
                out,
            )
        )
        tasks.append(
            (
                f"b__writing-changelogs__{CASE_ID}__control__{rep}",
                case["prompt"],
                fixture,
                None,
                "Read Glob Grep Edit Write Bash(git *)",
                out,
            )
        )
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for future in [pool.submit(run, *task) for task in tasks]:
            future.result()


if __name__ == "__main__":
    main()
