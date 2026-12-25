"""Limit tree-wide discovery to the files Git tracks or has staged.

Sessions share one working tree, so untracked work in progress belongs to whoever is still writing it. A
commit can only contain indexed files, so the checks judge those and leave the rest alone.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path


def indexed_files(directory: Path) -> frozenset[Path] | None:
    """Return the resolved paths under `directory` that are in Git's index.

    Returns:
        The tracked and staged files, including tracked files deleted from disk, or `None` when `directory` is
        not inside a Git work tree, in which case callers walk the filesystem instead.
    """
    directory = directory.resolve()
    # A partial commit in a linked worktree runs hooks with GIT_DIR set and no work tree, so Git would take the current
    # folder for the top of the tree and list every path from there. GIT_INDEX_FILE, which names the commit's index, stays.
    environment = {name: value for name, value in os.environ.items() if name not in ("GIT_DIR", "GIT_WORK_TREE")}
    completed = subprocess.run(
        ["git", "ls-files", "-z", "--cached"],
        cwd=directory,
        env=environment,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    if completed.returncode != 0:
        return None
    names = completed.stdout.decode("utf-8").split("\0")
    return frozenset(directory / name for name in names if name)


def candidate_files(directory: Path, pattern: str) -> list[Path]:
    """Return the files under `directory` whose name matches `pattern`, sorted, limited to Git's index.

    Paths keep the form `directory` was given in. Outside a Git work tree, every matching file on disk is a
    candidate.
    """
    resolved = directory.resolve()
    indexed = indexed_files(resolved)
    if indexed is None:
        return sorted(directory.rglob(pattern))
    return sorted(directory / path.relative_to(resolved) for path in indexed if path.match(pattern) and path.exists())
