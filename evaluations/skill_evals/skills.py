"""Find the skill under test, the skills installed beside it, and its older version."""

from __future__ import annotations

import io
import re
import subprocess
import tarfile
from collections.abc import Sequence
from pathlib import Path

import attrs
import yaml  # type: ignore[import-untyped]

from skill_evals.errors import UsageError


@attrs.frozen
class Skill:
    """One skill folder, named by its frontmatter."""

    name: str
    description: str
    path: Path


def read_skill(path: Path) -> Skill:
    manifest = path / "SKILL.md"
    try:
        text = manifest.read_text(encoding="utf-8")
        frontmatter = yaml.safe_load(text.split("---\n", 2)[1])
        name = str(frontmatter["name"])
        description = str(frontmatter["description"])
    except (OSError, UnicodeDecodeError, IndexError, KeyError, TypeError, yaml.YAMLError) as error:
        raise UsageError(f"cannot read the frontmatter of {manifest}: {error}") from error
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        raise UsageError(f"{manifest} names the skill {name!r}, which is not lowercase words joined by hyphens")
    return Skill(name=name, description=description, path=path.resolve())


def repository_skills(repo_root: Path) -> dict[str, Path]:
    """Return every skill folder under `skills/`, by folder name."""
    found: dict[str, Path] = {}
    for manifest in sorted((repo_root / "skills").glob("**/SKILL.md")):
        if "evals" not in manifest.parts:
            found[manifest.parent.name] = manifest.parent
    return found


def resolve_skill(reference: str, repo_root: Path) -> Skill:
    """Read a skill given as a name under `skills/` or as a path to a skill folder anywhere."""
    by_name = repository_skills(repo_root).get(reference)
    if by_name is not None:
        return read_skill(by_name)
    path = Path(reference).expanduser()
    if (path / "SKILL.md").is_file():
        return read_skill(path)
    raise UsageError(f"{reference!r} is neither a skill under skills/ nor a folder with a SKILL.md")


def neighbours(skill: Skill, requested: Sequence[str], repo_root: Path) -> tuple[Skill, ...]:
    """Return the other skills to install: the requested ones, or the group folder and those the description names."""
    if requested:
        chosen = [resolve_skill(reference, repo_root) for reference in requested]
    else:
        siblings = [path.parent for path in sorted(skill.path.parent.glob("*/SKILL.md"))]
        named = [
            path
            for name, path in repository_skills(repo_root).items()
            if re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", skill.description)
        ]
        chosen = [read_skill(path) for path in [*siblings, *named]]
    unique: dict[str, Skill] = {}
    for other in chosen:
        if other.name != skill.name:
            unique.setdefault(other.name, other)
    return tuple(unique[name] for name in sorted(unique))


def git(repo_root: Path, *arguments: str) -> bytes:
    completed = subprocess.run(["git", "-C", str(repo_root), *arguments], capture_output=True, check=False)
    if completed.returncode != 0:
        raise UsageError(f"git {arguments[0]} failed: {completed.stderr.decode(errors='replace').strip()}")
    return completed.stdout


def skill_at_revision(name: str, revision: str, repo_root: Path, destination: Path) -> Path:
    """Extract the skill `name` as it was at `revision`, wherever it lived then, and return its folder."""
    listed = git(repo_root, "ls-tree", "-r", "--name-only", "--end-of-options", revision).decode().splitlines()
    folders = [
        path.removesuffix("/SKILL.md")
        for path in listed
        if path.endswith(f"/{name}/SKILL.md") and "/evals/" not in path
    ]
    if len(folders) != 1:
        raise UsageError(f"revision {revision!r} holds {len(folders)} skills named {name!r}, not one")
    archive = git(repo_root, "archive", "--format=tar", revision, "--", folders[0])
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        # The "data" filter rejects paths and links that leave the destination.
        tar.extractall(destination, filter="data")
    return destination / folders[0]


def revision_label(skill: Skill, repo_root: Path) -> str:
    """Name the skill's last commit, and mark uncommitted changes."""
    if not skill.path.is_relative_to(repo_root):
        return "not in this repository"
    relative = str(skill.path.relative_to(repo_root))
    commit = git(repo_root, "log", "-1", "--format=%h", "--", relative).decode().strip()
    if not commit:
        return "not in Git"
    dirty = git(repo_root, "status", "--porcelain", "--", relative).strip()
    return f"{commit} with uncommitted changes" if dirty else commit
