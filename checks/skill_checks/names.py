"""Fail when two skills share a name.

An agent sees every skill by name, in one flat list without its group folder, so two skills with one name cannot
be told apart. Names must be unique across every group.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from skill_checks.catalog import SkillSource


def duplicate_names(sources: tuple[SkillSource, ...]) -> dict[str, tuple[Path, ...]]:
    """Return each skill name used by more than one package, with every directory using it."""
    by_name: dict[str, list[Path]] = defaultdict(list)
    for source in sources:
        by_name[source.directory.name].append(source.directory)
    return {name: tuple(paths) for name, paths in sorted(by_name.items()) if len(paths) > 1}
