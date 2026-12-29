"""The promptfoo transform that shows the grader what a run did, not only what it answered.

promptfoo loads this file by path with its own Python process, so it imports the standard library only.
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from collections.abc import Iterator
from pathlib import Path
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
    listed = _run(git, "ls-tree", "-r", "-z", start).stdout
    skill_lines: set[str] = set()
    project_lines: set[str] = set()
    for entry in filter(None, listed.split("\0")):
        details, path = entry.split("\t", 1)
        blob = _run(git, "cat-file", "blob", details.split()[2]).stdout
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


def _no_links(folder: str, names: list[str]) -> set[str]:
    # A link could lead to a repository of the host's, and `info/` can name further places to read objects from.
    return {name for name in names if name == "info" or os.path.islink(os.path.join(folder, name))}


@contextlib.contextmanager
def _repository(working_dir: str) -> Iterator[list[str] | None]:
    """Yield a Git command that reads the run's commits and files, or None when the project has no repository left.

    The run could write its whole `.git`, and Git runs commands that a repository's configuration names, on the host.
    So the history is read through a new repository that takes the run's objects and references and none of its
    settings.
    """
    source = Path(working_dir, ".git")
    if source.is_symlink() or not source.is_dir():
        yield None
        return
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(["git", "init", "--quiet", "--template=", folder], capture_output=True, check=False)
        store = Path(folder, ".git")
        for name in ("objects", "refs"):
            if (source / name).is_dir() and not (source / name).is_symlink():
                shutil.copytree(source / name, store / name, ignore=_no_links, dirs_exist_ok=True)
        for name in ("HEAD", "index", "packed-refs"):
            if (source / name).is_file() and not (source / name).is_symlink():
                shutil.copyfile(source / name, store / name)
        yield ["git", f"--git-dir={store}", f"--work-tree={working_dir}", "--no-optional-locks"]


def _run(git: list[str], *arguments: str) -> subprocess.CompletedProcess[str]:
    # No configuration of the user's either: it could name a filter that the project's `.gitattributes` asks for.
    environment = os.environ | {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
    return subprocess.run(
        [*git, *arguments], capture_output=True, text=True, errors="replace", check=False, env=environment
    )


def _start_commit(git: list[str]) -> str:
    """Name the first commit, which holds the project as the run got it."""
    roots = _run(git, "rev-list", "--max-parents=0", "HEAD")
    return next(iter(roots.stdout.split()), "HEAD")


def repository_state(git: list[str]) -> str:
    """Describe what the run changed in its project copy, without the skill folders."""
    keep_out = ["--", ".", ":(exclude).claude/skills", ":(exclude).agents/skills"]
    # Against the first commit, so the diff also covers what the run committed.
    start = _start_commit(git)
    sections = []
    for title, arguments in (
        ("commits and tags", ["log", "--oneline", "--decorate", "--no-show-signature", "-20"]),
        ("status", ["status", "--porcelain", "--untracked-files=all", "--ignore-submodules=all", *keep_out]),
        (
            "diff from the start",
            ["diff", "--no-ext-diff", "--no-textconv", "--ignore-submodules=all", start, *keep_out],
        ),
    ):
        completed = _run(git, *arguments)
        output = completed.stdout if completed.returncode == 0 else f"[git failed: {completed.stderr.strip()}]"
        sections.append(f"Git {title}:\n{_clip(output.strip() or '(nothing)', DIFF_LIMIT)}")
    return "\n\n".join(sections)


def append_run_log(output: Any, context: dict[str, Any]) -> str:
    metadata = context.get("metadata") or {}
    answer = output if isinstance(output, str) else json.dumps(output)
    project = (context.get("vars") or {}).get("project")
    skill_lines: set[str] = set()
    with _repository(project) if project else contextlib.nullcontext() as git:
        if git:
            in_skills, in_project = _committed_lines(git, _start_commit(git))
            # A line the project already had says nothing about the skill.
            skill_lines = in_skills - in_project
        log = "\n\n".join(log_entries(metadata, skill_lines)) or "(no tool use recorded)"
        parts = [answer, "===== Run log (evidence, not part of the answer) =====", log]
        if git:
            parts.append(repository_state(git))
        elif project:
            parts.append("The run left no `.git` folder in its project.")
    return "\n\n".join(parts)
