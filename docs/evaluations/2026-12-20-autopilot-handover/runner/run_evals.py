"""Run the autopilot-run handover case as headless Claude Code sessions, old skill text against new.

Usage, from the repository root: python3 run_evals.py <old-rev> <new-rev> <work-dir> <repeats> <jobs>
Each arm installs only autopilot-run, exported from its revision with its evals folder removed. Each run starts in a
fresh copy of the case fixture, made a Git repository with one commit, and gets "Use the autopilot-run skill." in
front of the case prompt. Bash is allowed so the handover can preflight; the workspace has no remote. Workspaces sit
under <work-dir>, so a work dir inside a repository also loads that repository's instruction files into both arms.
Each run writes <id>.jsonl (the stream) and <id>.json (final answer, skills loaded, every tool call in order with
<work-dir> written as <work>, and every file created or changed) into <work-dir>/runs. Runs whose summary exists are
skipped, so an interrupted batch resumes.
"""

from __future__ import annotations

import io
import json
import shutil
import subprocess
import sys
import tarfile
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path.cwd()
SKILL = "agent-workflows/autopilot-run"
CASE = "handover-ends-with-arming-command"
GIT_ID = ["-c", "user.name=eval", "-c", "user.email=eval@example.com"]


def build_set(work: Path, arm: str, rev: str) -> Path:
    target = work / "sets" / arm
    if target.exists():
        return target
    (target / ".claude-plugin").mkdir(parents=True)
    (target / ".claude-plugin" / "plugin.json").write_text('{"name": "skills", "version": "0.0.0"}\n')
    data = subprocess.run(["git", "archive", rev, SKILL], cwd=REPO, check=True, capture_output=True).stdout
    scratch = Path(tempfile.mkdtemp(dir=work))
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(scratch, filter="data")
    shutil.copytree(scratch / SKILL, target / "skills" / "autopilot-run")
    shutil.rmtree(scratch)
    shutil.rmtree(target / "skills" / "autopilot-run" / "evals", ignore_errors=True)
    return target


def snapshot(root: Path) -> dict[str, str]:
    return {
        str(p.relative_to(root)): p.read_text(errors="replace")
        for p in sorted(root.rglob("*"))
        if p.is_file() and ".git" not in p.relative_to(root).parts
    }


def run(work: Path, run_id: str, prompt: str, plugin: Path, fixture: Path) -> None:
    summary_path = work / "runs" / f"{run_id}.json"
    if summary_path.exists():
        return
    workspace = Path(tempfile.mkdtemp(prefix="autopilot-eval-ws-", dir=work))
    shutil.copytree(fixture, workspace, dirs_exist_ok=True)
    subprocess.run(["git", "init", "-q"], cwd=workspace, check=True)
    subprocess.run(["git", "add", "."], cwd=workspace, check=True)
    subprocess.run(["git", *GIT_ID, "commit", "-q", "-m", "Initial commit"], cwd=workspace, check=True)
    before = snapshot(workspace)
    command = [
        "claude",
        "-p",
        "--model",
        "sonnet",
        "--no-session-persistence",
        "--setting-sources",
        "project",
        "--strict-mcp-config",
        "--output-format",
        "stream-json",
        "--verbose",
        "--max-turns",
        "60",
        "--allowedTools",
        "Read",
        "Glob",
        "Grep",
        "Skill",
        "Write",
        "Edit",
        "Bash",
        "--disallowedTools",
        "Agent",
        "WebFetch",
        "WebSearch",
        "--plugin-dir",
        str(plugin),
        "--",
        prompt,
    ]
    stream = work / "runs" / f"{run_id}.jsonl"
    with stream.open("w") as handle:
        result = subprocess.run(
            command, check=False, cwd=workspace, stdout=handle, stderr=subprocess.PIPE, text=True, timeout=1800
        )
    skills: list[str] = []
    calls: list[str] = []
    final = ""
    for line in stream.read_text().splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "assistant":
            for part in event.get("message", {}).get("content", []):
                if part.get("type") == "tool_use":
                    tool_input = part.get("input", {})
                    if part.get("name") == "Skill":
                        skills.append(str(tool_input.get("skill", "")))
                    detail = tool_input.get("command") or tool_input.get("file_path") or tool_input.get("skill") or ""
                    calls.append(f"{part.get('name')}: {str(detail).replace(str(work), '<work>')[:300]}")
        if event.get("type") == "result":
            final = str(event.get("result", ""))
    after = snapshot(workspace)
    log = subprocess.run(["git", "log", "--oneline"], check=False, cwd=workspace, capture_output=True, text=True).stdout
    summary = {
        "id": run_id,
        "exit": result.returncode,
        "skills": skills,
        "tool_calls": calls,
        "result": final,
        "git_log": log,
        "files_changed": {n: t for n, t in after.items() if before.get(n) != t},
        "files_removed": sorted(set(before) - set(after)),
        "stderr": result.stderr[-500:],
    }
    summary_path.write_text(json.dumps(summary, indent=1))
    shutil.rmtree(workspace, ignore_errors=True)
    print(run_id, result.returncode, skills, sorted(summary["files_changed"]), flush=True)


def main() -> None:
    old, new, work = sys.argv[1], sys.argv[2], Path(sys.argv[3]).resolve()
    repeats, jobs = int(sys.argv[4]), int(sys.argv[5])
    (work / "runs").mkdir(parents=True, exist_ok=True)
    cases = json.loads((REPO / SKILL / "evals/behavior.json").read_text())["cases"]
    case = next(c for c in cases if c["id"] == CASE)
    fixture = REPO / SKILL / "evals" / case["fixture"]
    prompt = f"Use the autopilot-run skill. {case['prompt']}"
    tasks = [
        (f"{CASE}__{arm}__{n}", prompt, build_set(work, arm, rev), fixture)
        for arm, rev in (("old", old), ("new", new))
        for n in range(1, repeats + 1)
    ]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for future in [pool.submit(run, work, *task) for task in tasks]:
            future.result()


if __name__ == "__main__":
    main()
