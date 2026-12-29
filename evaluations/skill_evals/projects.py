"""Build the throwaway projects that runs start from, outside any repository."""

from __future__ import annotations

import os
import shutil
import subprocess
from collections.abc import Sequence
from pathlib import Path

from skill_evals.errors import RunError

SKILL_FOLDERS = {"claude": ".claude/skills", "codex": ".agents/skills"}

# The identity of every commit in a run, so that none carries the user's. The environment also covers a repository
# that a run creates itself, and keeps the user's signing and hook settings out.
RUN_GIT_ENVIRONMENT = {
    "GIT_AUTHOR_NAME": "Eval Run",
    "GIT_AUTHOR_EMAIL": "eval@example.com",
    "GIT_COMMITTER_NAME": "Eval Run",
    "GIT_COMMITTER_EMAIL": "eval@example.com",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_SYSTEM": os.devnull,
}


def install_skill(skill_path: Path, destination: Path) -> None:
    """Copy a skill folder without its `evals/`, which hold the answers."""

    def leave_out(directory: str, names: list[str]) -> set[str]:
        left_out = {name for name in names if name == "__pycache__"}
        if Path(directory) == skill_path:
            left_out.add("evals")
        return left_out

    shutil.copytree(skill_path, destination, ignore=leave_out)


def build_project(destination: Path, product: str, skills: Sequence[tuple[str, Path]], fixture: Path | None) -> None:
    """Create a one-commit Git repository holding the fixture and the product's skill folder."""
    if fixture is None:
        destination.mkdir(parents=True)
    else:
        shutil.copytree(fixture, destination, symlinks=True)
    # A fixture stores a skill manifest under this name so that no client discovers it in the source tree.
    for template in destination.glob("**/SKILL.md.fixture"):
        template.rename(template.with_name("SKILL.md"))
    for name, path in skills:
        install_skill(path, destination / SKILL_FOLDERS[product] / name)
    environment = {"PATH": os.environ.get("PATH", os.defpath), **RUN_GIT_ENVIRONMENT}
    # The local identity and signing settings also govern a commit the agent makes during a run.
    commands = (
        ("init", "--quiet", "--initial-branch=main"),
        ("config", "user.name", RUN_GIT_ENVIRONMENT["GIT_AUTHOR_NAME"]),
        ("config", "user.email", RUN_GIT_ENVIRONMENT["GIT_AUTHOR_EMAIL"]),
        ("config", "commit.gpgsign", "false"),
        ("config", "tag.gpgsign", "false"),
        ("add", "--all", "--force"),
        ("commit", "--quiet", "--allow-empty", "--message", "Initial import"),
    )
    for command in commands:
        completed = subprocess.run(
            ["git", "-C", str(destination), *command], env=environment, capture_output=True, text=True, check=False
        )
        if completed.returncode != 0:
            raise RunError(f"git {command[0]} failed while building a test project: {completed.stderr.strip()}")
