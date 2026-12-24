"""Run the diagram skills' behaviour cases as headless Claude Code sessions, before and after the new skills.

Usage, from the repository root: python3 run_evals.py <before-rev> <after-rev> <work-dir> <repeats> <jobs> [<case-ids>]
<case-ids> is an optional comma-separated list such as `diagram-design--no-diagram-needed`, to rerun only those cases.
Each arm installs every skill under `diagrams/` at its revision, with the evals folders removed, so the arm sees the
diagram skills that existed then and nothing else. The request carries no skill hint, so the run also shows which
skill the request loads. Each run starts in a fresh copy of the case's fixture, or an empty folder, made a Git
repository with one commit. Bash is not allowed, so a run can render nothing and reach no network; it writes files
and explains. The exception is a skill listed in CHECKER: when the arm installs that skill, its cases may run the
skill's checker through Bash, allowed by command prefix. Claude Code checks each part of a chained command on its own,
so a chain runs only when every part is the checker or a read-only command it allows by default, such as `ls` or `cat`
inside the workspace. A run cannot execute a script it wrote, so a generator it writes stays unrun. Each run writes <id>.jsonl (the stream) and <id>.json (final answer, skills loaded, every tool call in
order with <work-dir> written as <work>, and every file created or changed) into <work-dir>/runs. Runs whose summary
exists are skipped, so an interrupted batch resumes.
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
GROUP = "diagrams"
CASE_SKILLS = ("diagram-design", "plantuml-diagrams", "svg-diagrams")
# Cases of these skills may run the skill's own checker, and nothing else, through Bash, when the arm installs it.
CHECKER = {"svg-diagrams": "svg-diagrams/scripts/check-svg.py"}
GIT_ID = ["-c", "user.name=eval", "-c", "user.email=eval@example.com"]


def build_set(work: Path, arm: str, rev: str) -> Path:
    target = work / "sets" / arm
    if target.exists():
        return target
    (target / ".claude-plugin").mkdir(parents=True)
    (target / ".claude-plugin" / "plugin.json").write_text('{"name": "skills", "version": "0.0.0"}\n')
    data = subprocess.run(["git", "archive", rev, GROUP], cwd=REPO, check=True, capture_output=True).stdout
    scratch = Path(tempfile.mkdtemp(dir=work))
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(scratch, filter="data")
    shutil.copytree(scratch / GROUP, target / "skills")
    shutil.rmtree(scratch)
    for evals in (target / "skills").glob("*/evals"):
        shutil.rmtree(evals)
    return target


def read_file(path: Path) -> str:
    data = path.read_bytes()
    try:
        return data.decode()
    except UnicodeDecodeError:
        return f"<binary, {len(data)} bytes>"


def snapshot(root: Path) -> dict[str, str]:
    return {
        str(p.relative_to(root)): read_file(p)
        for p in sorted(root.rglob("*"))
        if p.is_file() and ".git" not in p.relative_to(root).parts
    }


def tool_rules(plugin: Path, case_id: str) -> tuple[list[str], list[str]]:
    """Return the allowed and disallowed tools; Bash is allowed only as the case skill's checker, when installed."""
    allowed = ["Read", "Glob", "Grep", "Skill", "Write", "Edit"]
    disallowed = ["Agent", "WebFetch", "WebSearch"]
    checker = CHECKER.get(case_id.split("--")[0])
    script = plugin / "skills" / checker if checker else None
    if script and script.is_file():
        allowed.append(f"Bash(python3 {script}:*)")
    else:
        disallowed.append("Bash")
    return allowed, disallowed


def run(work: Path, run_id: str, prompt: str, plugin: Path, fixture: Path | None) -> None:
    summary_path = work / "runs" / f"{run_id}.json"
    if summary_path.exists():
        return
    workspace = Path(tempfile.mkdtemp(prefix="ws-", dir=work / "workspaces"))
    if fixture:
        shutil.copytree(fixture, workspace, dirs_exist_ok=True)
    else:
        (workspace / "README.md").write_text(
            "# Device firmware\n\nFirmware and update tooling for an embedded Linux device.\n"
        )
    subprocess.run(["git", "init", "-q"], cwd=workspace, check=True)
    subprocess.run(["git", "add", "."], cwd=workspace, check=True)
    subprocess.run(["git", *GIT_ID, "commit", "-q", "-m", "Initial commit"], cwd=workspace, check=True)
    before = snapshot(workspace)
    allowed, disallowed = tool_rules(plugin, run_id.split("__")[0])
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
        "40",
        "--allowedTools",
        *allowed,
        "--disallowedTools",
        *disallowed,
        "--plugin-dir",
        str(plugin),
        "--",
        prompt,
    ]
    stream = work / "runs" / f"{run_id}.jsonl"
    with stream.open("w") as handle:
        result = subprocess.run(
            command,
            check=False,
            cwd=workspace,
            stdin=subprocess.DEVNULL,
            stdout=handle,
            stderr=subprocess.PIPE,
            text=True,
            timeout=1800,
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
                    detail = (
                        tool_input.get("file_path")
                        or tool_input.get("skill")
                        or tool_input.get("pattern")
                        or tool_input.get("command")
                        or ""
                    )
                    calls.append(f"{part.get('name')}: {str(detail).replace(str(work), '<work>')[:300]}")
        if event.get("type") == "result":
            final = str(event.get("result", ""))
    after = snapshot(workspace)
    summary = {
        "id": run_id,
        "exit": result.returncode,
        "skills": skills,
        "tool_calls": calls,
        "result": final,
        "files_changed": {n: t for n, t in after.items() if before.get(n) != t},
        "stderr": result.stderr[-500:],
    }
    summary_path.write_text(json.dumps(summary, indent=1))
    shutil.rmtree(workspace, ignore_errors=True)
    print(run_id, result.returncode, skills, sorted(summary["files_changed"]), flush=True)


def cases() -> list[tuple[str, str, Path | None]]:
    found = []
    for skill in CASE_SKILLS:
        evals = REPO / GROUP / skill / "evals"
        for case in json.loads((evals / "behavior.json").read_text())["cases"]:
            fixture = evals / case["fixture"] if case.get("fixture") else None
            found.append((f"{skill}--{case['id']}", case["prompt"], fixture))
    return found


def main() -> None:
    before_rev, after_rev, work = sys.argv[1], sys.argv[2], Path(sys.argv[3]).resolve()
    repeats, jobs = int(sys.argv[4]), int(sys.argv[5])
    only = set(sys.argv[6].split(",")) if len(sys.argv) > 6 else None
    (work / "runs").mkdir(parents=True, exist_ok=True)
    (work / "workspaces").mkdir(parents=True, exist_ok=True)
    tasks = [
        (f"{case_id}__{arm}__{n}", prompt, build_set(work, arm, rev), fixture)
        for case_id, prompt, fixture in cases()
        if only is None or case_id in only
        for arm, rev in (("before", before_rev), ("after", after_rev))
        for n in range(1, repeats + 1)
    ]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for future in [pool.submit(run, work, *task) for task in tasks]:
            future.result()


if __name__ == "__main__":
    main()
