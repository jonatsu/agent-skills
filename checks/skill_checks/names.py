"""Fail when two skills share a name.

An agent sees every skill by name, in one flat list without its group folder, so two skills with one name cannot
be told apart. Names must be unique across every group.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from skill_checks.catalog import SkillSource
from skill_checks.paths import display_path


def duplicate_names(sources: tuple[SkillSource, ...]) -> dict[str, tuple[Path, ...]]:
    """Return each skill name used by more than one package, with every directory using it."""
    by_name: dict[str, list[Path]] = defaultdict(list)
    for source in sources:
        by_name[source.directory.name].append(source.directory)
    return {name: tuple(paths) for name, paths in sorted(by_name.items()) if len(paths) > 1}


def format_name_report(checked: int, duplicates: dict[str, tuple[Path, ...]], repo_root: Path) -> str:
    """Render one line per duplicate name, then the totals."""
    lines = [
        f"FAIL  {name} is used by {', '.join(display_path(directory, repo_root) for directory in directories)}"
        for name, directories in duplicates.items()
    ]
    lines.append(f"names: {checked} skill(s) checked, {len(duplicates)} duplicate name(s)")
    return "\n".join(lines) + "\n"
