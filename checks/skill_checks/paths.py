"""Path helpers shared by the checks' reports."""

from __future__ import annotations

from pathlib import Path


def display_path(path: Path, repo_root: Path) -> str:
    """Return `path` relative to `repo_root` for a report line, or unchanged when it lies outside."""
    try:
        return str(path.relative_to(repo_root))
    except ValueError:
        return str(path)
