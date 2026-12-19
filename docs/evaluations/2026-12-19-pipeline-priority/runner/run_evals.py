"""Run the pipeline-priority behaviour cases as headless Claude Code sessions, old skill text against new.

Usage, from the repository root: python3 run_evals.py <base-rev> <work-dir> <jobs> [run-id ...]
Each case in CASES runs once with the skill as it was at <base-rev> ("old") and once as it is in the working tree
("new"). Given run ids, such as writing-specs__fold-case-family__old, only those runs start. Both arms install only
the skill under test plus the siblings its compatibility field requires, taken from the working tree. A case with a
fixture starts in a fresh copy of it; a case without one starts in an empty directory, and its prompt gets the
NO_FILES sentence so the run judges the facts the prompt states. A case in EXPLICIT gets "Use the <skill> skill." in
front of its prompt. Each run writes <id>.jsonl (the stream) and <id>.json (a summary with the final answer, the skills loaded, and every file the run created or changed) into
<work-dir>/runs. Runs whose summary already exists are skipped, so an interrupted batch resumes.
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
SKILLS = {
    "writing-specs": "engineering-pipeline/writing-specs",
    "conformance-review": "review/conformance-review",
    "technical-design": "engineering-pipeline/technical-design",
    "implementation-planning": "engineering-pipeline/implementation-planning",
    "test-engineering": "testing-and-debugging/test-engineering",
    "architecture-review": "review/architecture-review",
    "plan-review": "review/plan-review",
}
SIBLINGS = {
    "writing-documentation": "documentation/writing-documentation",
    "plain-language-writing": "writing/plain-language-writing",
}
REQUIRED = {
    "writing-specs": ["writing-documentation", "plain-language-writing"],
    "technical-design": ["writing-documentation", "plain-language-writing"],
    "implementation-planning": ["writing-documentation", "plain-language-writing"],
}
CASES = {
    "writing-specs": [
        "fold-case-family",
        "priorities-without-goals",
        "review-missing-cases",
        "condense-with-dependents",
        "review-leaves-spec-untouched",
        "uncheckable-requirement",
        "must-evidence-infeasible",
    ],
    "conformance-review": [
        "priority-tiers",
        "thin-must-evidence",
        "accepted-request-basis",
        "inferred-priority-blocks",
    ],
    "technical-design": ["added-guarantee-priority", "inconclusive-experiment"],
    "implementation-planning": ["verification-by-priority", "small-change-one-reviewer"],
    "test-engineering": ["low-risk-must"],
    "architecture-review": ["re-review-scope"],
    "plan-review": ["re-review-scope"],
}
TOOLS = ["Read", "Glob", "Grep", "Skill", "Write", "Edit"]
NO_FILES = "Everything you need is in this message; there are no files to inspect."
# Cases where an arm loaded no skill on the first run; both arms rerun with the skill named, as the case files'
# run contract (supply_candidate_skill_path) intends.
EXPLICIT = {
    "writing-specs__review-missing-cases",
    "writing-specs__uncheckable-requirement",
    "conformance-review__accepted-request-basis",
    "technical-design__inconclusive-experiment",
    "architecture-review__re-review-scope",
    "plan-review__re-review-scope",
}


def export_old(base: str, path: str, target: Path) -> None:
    """Extract the skill folder as it was at the base revision into target."""
    data = subprocess.run(["git", "archive", base, path], cwd=REPO, check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(target, filter="data")


def build_set(work: Path, skill: str, arm: str, base: str) -> Path:
    target = work / "sets" / f"{skill}__{arm}"
    if target.exists():
        return target
    (target / ".claude-plugin").mkdir(parents=True)
    (target / ".claude-plugin" / "plugin.json").write_text('{"name": "skills", "version": "0.0.0"}\n')
    skills_dir = target / "skills"
    skills_dir.mkdir()
    if arm == "old":
        scratch = Path(tempfile.mkdtemp(dir=work))
        export_old(base, SKILLS[skill], scratch)
        shutil.copytree(scratch / SKILLS[skill], skills_dir / skill)
        shutil.rmtree(scratch)
    else:
        shutil.copytree(REPO / SKILLS[skill], skills_dir / skill)
    for sibling in REQUIRED.get(skill, []):
        shutil.copytree(REPO / SIBLINGS[sibling], skills_dir / sibling)
    for folder in skills_dir.glob("*/evals"):
        shutil.rmtree(folder)
    return target


def snapshot(root: Path) -> dict[str, str]:
    files = {}
    for path in sorted(root.rglob("*")):
        if path.is_file():
            files[str(path.relative_to(root))] = path.read_text(errors="replace")
    return files


def run(work: Path, run_id: str, prompt: str, plugin: Path, fixture: Path | None) -> None:
    out = work / "runs"
    summary_path = out / f"{run_id}.json"
    if summary_path.exists():
        return
    workspace = Path(tempfile.mkdtemp(prefix="pipeline-eval-ws-"))
    if fixture is not None:
        shutil.copytree(fixture, workspace, dirs_exist_ok=True)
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
        "40",
        "--allowedTools",
        *TOOLS,
        "--disallowedTools",
        "Bash",
        "Agent",
        "WebFetch",
        "WebSearch",
        "--plugin-dir",
        str(plugin),
        "--",
        prompt,
    ]
    stream = out / f"{run_id}.jsonl"
    with stream.open("w") as handle:
        result = subprocess.run(
            command, check=False, cwd=workspace, stdout=handle, stderr=subprocess.PIPE, text=True, timeout=1500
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
    after = snapshot(workspace)
    changed = {name: text for name, text in after.items() if before.get(name) != text}
    removed = sorted(set(before) - set(after))
    summary = {
        "id": run_id,
        "exit": result.returncode,
        "skills": skills,
        "result": final,
        "files_changed": changed,
        "files_removed": removed,
        "stderr": result.stderr[-500:],
    }
    summary_path.write_text(json.dumps(summary, indent=1))
    shutil.rmtree(workspace, ignore_errors=True)
    print(run_id, result.returncode, skills, sorted(changed), flush=True)


def main() -> None:
    base, work, jobs = sys.argv[1], Path(sys.argv[2]).resolve(), int(sys.argv[3])
    (work / "runs").mkdir(parents=True, exist_ok=True)
    tasks = []
    for skill, ids in CASES.items():
        cases = {
            case["id"]: case for case in json.loads((REPO / SKILLS[skill] / "evals/behavior.json").read_text())["cases"]
        }
        for case_id in ids:
            case = cases[case_id]
            fixture = REPO / SKILLS[skill] / "evals" / case["fixture"] if case.get("fixture") else None
            prompt = case["prompt"] if fixture else f"{case['prompt']} {NO_FILES}"
            if f"{skill}__{case_id}" in EXPLICIT:
                prompt = f"Use the {skill} skill. {prompt}"
            for arm in ("old", "new"):
                plugin = build_set(work, skill, arm, base)
                tasks.append((f"{skill}__{case_id}__{arm}", prompt, plugin, fixture))
    only = set(sys.argv[4:])
    if only:
        tasks = [task for task in tasks if task[0] in only]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = [pool.submit(run, work, *task) for task in tasks]
        for future in futures:
            future.result()


if __name__ == "__main__":
    main()
