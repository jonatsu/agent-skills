"""The current name of a skill that history recorded under a former one.

Session files only ever hold the name a skill had that day. The repository that holds the skills
knows what became of it: Git reports a renamed skill folder as a rename of its `SKILL.md`. The
few successors Git cannot see are listed in `skill_renames.toml` beside this module.
"""

from __future__ import annotations

import subprocess
import tomllib
from collections.abc import Iterable, Mapping
from importlib import resources
from pathlib import Path, PurePosixPath

RENAMES_FILE = "skill_renames.toml"

# Git's own default. A lower value finds more renames, and starts to pair skills that only
# resemble each other. A missed rename stays visible in the report as a skill not installed.
SIMILARITY = "50%"


class HistoryUnavailableError(Exception):
    """The repository cannot say how its skills were renamed."""


def _git(repository: Path, *arguments: str) -> str:
    try:
        completed = subprocess.run(
            ["git", "-C", str(repository), *arguments],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
    except FileNotFoundError as error:
        raise HistoryUnavailableError("git is not installed") from error
    except subprocess.CalledProcessError as error:
        raise HistoryUnavailableError(f"{repository}: {error.stderr.strip()}") from error
    return completed.stdout


def _changes(log: str) -> Iterable[tuple[str | None, str]]:
    """The `(former, new)` folder names in NUL-separated `--name-status` output.

    `former` is None for a skill that was added.
    """
    fields = iter(field.strip() for field in log.split("\0") if field.strip())
    for status in fields:
        former = PurePosixPath(next(fields)).parent.name if status.startswith("R") else None
        yield former, PurePosixPath(next(fields)).parent.name


def from_history(repository: Path) -> dict[str, str]:
    """Every former skill name in a repository's history, mapped to the name it has now.

    Raises:
        HistoryUnavailableError: There is no complete history here, or it holds no skills.
    """
    if _git(repository, "rev-parse", "--is-shallow-repository").strip() == "true":
        raise HistoryUnavailableError(f"{repository}: a shallow clone lacks the older renames")
    log = _git(
        repository,
        "log",
        "--reverse",
        "--topo-order",
        "--no-merges",
        "--format=",
        "-z",
        f"--find-renames={SIMILARITY}",
        # Without this, Git skips rename detection in a commit that moves many files.
        "-l0",
        "--diff-filter=AR",
        "--name-status",
        "--",
        ":(top,glob)**/SKILL.md",
    )
    if not log:
        raise HistoryUnavailableError(f"{repository}: its history holds no SKILL.md")
    current: dict[str, str] = {}
    for former, new in _changes(log):
        # A name in use again is current, whatever it was before.
        current.pop(new, None)
        if former is None or former == new:
            continue
        current = {name: new if now == former else now for name, now in current.items()}
        current[former] = new
    return current


def resolve(renames: Mapping[str, str]) -> dict[str, str]:
    """Follow each chain to its end, so every former name maps to the current one.

    Raises:
        ValueError: The names form a loop, so none of them is current.
    """
    resolved: dict[str, str] = {}
    for former in renames:
        seen = {former}
        name = former
        while name in renames:
            name = renames[name]
            if name in seen:
                raise ValueError(
                    f"the renames of {former!r} loop at {name!r}; "
                    f"remove the line in {RENAMES_FILE} that Git's history has overtaken"
                )
            seen.add(name)
        resolved[former] = name
    return resolved


def listed() -> dict[str, str]:
    """The successors that Git cannot see, as the package's own list gives them."""
    source = resources.files("sessionlib").joinpath(RENAMES_FILE)
    try:
        text = source.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise FileNotFoundError(f"the rename list is missing from the package: {source}") from error
    renames: dict[str, str] = tomllib.loads(text)["renames"]
    return renames
