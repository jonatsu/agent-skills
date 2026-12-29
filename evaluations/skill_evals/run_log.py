"""The promptfoo transform that shows the grader what a run did, not only what it answered.

promptfoo loads this file by path with its own Python process, so it imports the standard library only.
"""

from __future__ import annotations

import json
import re
import subprocess
from typing import Any

SKILL_PATH = re.compile(r"\.(claude|agents)/skills\b")
READING_COMMANDS = ("cat", "sed", "head", "tail", "nl", "ls", "rg", "grep", "wc")
ENTRY_LIMIT = 4_000
DIFF_LIMIT = 40_000
# Shorter skill lines, such as headings and rules, also turn up in ordinary output.
TELLING_LINE = 30
SKILL_FOLDERS = (".claude/skills", ".agents/skills")


def _clip(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    half = limit // 2
    return f"{text[:half]}\n[{len(text) - limit} characters left out]\n{text[-half:]}"


def _only_reads(command: str) -> bool:
    inner = re.sub(r"^\S*sh\s+-l?c\s+", "", command).strip("'\"")
    segments = [segment.split() for segment in re.split(r"&&|\|\||[;|\n]", inner) if segment.strip()]
    return all(words[0] in READING_COMMANDS for words in segments)


def _committed_lines(git: list[str], start: str) -> tuple[set[str], set[str]]:
    """Return the telling lines of the installed skills, and of the project's other files, as the run got them."""
    listed = subprocess.run([*git, "ls-tree", "-r", "-z", start], capture_output=True, text=True, check=False).stdout
    skill_lines: set[str] = set()
    project_lines: set[str] = set()
    for entry in filter(None, listed.split("\0")):
        details, path = entry.split("\t", 1)
        blob = subprocess.run(
            [*git, "cat-file", "blob", details.split()[2]],
            capture_output=True,
            text=True,
            errors="replace",
            check=False,
        ).stdout
        target = skill_lines if path.startswith(SKILL_FOLDERS) else project_lines
        target.update(line.strip() for line in blob.splitlines() if len(line.strip()) >= TELLING_LINE)
    return skill_lines, project_lines


def _prints_skill_text(output: str, skill_lines: set[str]) -> bool:
    # A search or a listing puts a path or a number before the line, so look inside each output line.
    return any(skill_line in line for line in output.splitlines() for skill_line in skill_lines)


def _command_entry(command: str, output: str, skill_lines: set[str]) -> str | None:
    """Show a command, without the skill text it may have printed: that text shows which version ran."""
    if SKILL_PATH.search(command):
        if _only_reads(command):
            return None
        output = "[output left out: the command also reads skill files]"
    elif _prints_skill_text(output, skill_lines):
        output = "[output left out: it holds text of an installed skill]"
    return f"$ {command}\n{_clip(output, ENTRY_LIMIT)}"


def log_entries(metadata: dict[str, Any], skill_lines: set[str]) -> list[str]:
    """Return one line or block per tool use, for either product."""
    entries: list[str | None] = []
    for call in metadata.get("toolCalls") or []:
        name = call.get("name")
        given = call.get("input") or {}
        output = call.get("output")
        output = output if isinstance(output, str) else json.dumps(output)
        if name == "Bash":
            entries.append(_command_entry(str(given.get("command", "")), output, skill_lines))
        elif name != "Skill" and not SKILL_PATH.search(json.dumps(given)):
            failed = " (failed)" if call.get("is_error") else ""
            entries.append(f"{name}{failed} {_clip(json.dumps(given), ENTRY_LIMIT)}")
    for item in (metadata.get("codexAppServer") or {}).get("items") or []:
        if item.get("type") == "commandExecution":
            output = f"{item.get('aggregatedOutput') or ''}\n[exit {item.get('exitCode')}]"
            entries.append(_command_entry(str(item.get("command", "")), output, skill_lines))
        elif item.get("type") == "fileChange":
            entries.append(f"file change {_clip(json.dumps(item.get('changes')), ENTRY_LIMIT)}")
    return [entry for entry in entries if entry is not None]


def _git(working_dir: str) -> list[str]:
    # The run could write into this repository, so Git must not run anything the repository names.
    return [
        "git",
        "-C",
        working_dir,
        "--no-optional-locks",
        "-c",
        "core.fsmonitor=false",
        "-c",
        "core.hooksPath=/dev/null",
    ]


def _start_commit(git: list[str]) -> str:
    """Name the first commit, which holds the project as the run got it."""
    roots = subprocess.run([*git, "rev-list", "--max-parents=0", "HEAD"], capture_output=True, text=True, check=False)
    return next(iter(roots.stdout.split()), "HEAD")


def repository_state(working_dir: str) -> str:
    """Describe what the run changed in its project copy, without the skill folders."""
    git = _git(working_dir)
    keep_out = ["--", ".", ":(exclude).claude/skills", ":(exclude).agents/skills"]
    # Against the first commit, so the diff also covers what the run committed.
    start = _start_commit(git)
    sections = []
    for title, arguments in (
        ("commits and tags", ["log", "--oneline", "--decorate", "--no-show-signature", "-20"]),
        ("status", ["status", "--porcelain", "--untracked-files=all", *keep_out]),
        ("diff from the start", ["diff", "--no-ext-diff", "--no-textconv", start, *keep_out]),
    ):
        completed = subprocess.run([*git, *arguments], capture_output=True, text=True, errors="replace", check=False)
        output = completed.stdout if completed.returncode == 0 else f"[git failed: {completed.stderr.strip()}]"
        sections.append(f"Git {title}:\n{_clip(output.strip() or '(nothing)', DIFF_LIMIT)}")
    return "\n\n".join(sections)


def append_run_log(output: Any, context: dict[str, Any]) -> str:
    metadata = context.get("metadata") or {}
    answer = output if isinstance(output, str) else json.dumps(output)
    # promptfoo names the directory of the copy it made; a boxed run's project is our own copy.
    working_dir = metadata.get("workingDir") or (context.get("vars") or {}).get("copy")
    skill_lines: set[str] = set()
    if working_dir:
        git = _git(working_dir)
        in_skills, in_project = _committed_lines(git, _start_commit(git))
        # A line the project already had says nothing about the skill.
        skill_lines = in_skills - in_project
    log = "\n\n".join(log_entries(metadata, skill_lines)) or "(no tool use recorded)"
    parts = [answer, "===== Run log (evidence, not part of the answer) =====", log]
    if working_dir:
        parts.append(repository_state(working_dir))
    return "\n\n".join(parts)
