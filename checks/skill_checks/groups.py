"""Fail when the README's group table and the skill group folders disagree.

The README's "What's here" table gives one row per top-level folder that holds skills, so a visitor can see what
the repository covers without opening every folder. A group added, renamed, or emptied without its row leaves the
README describing a layout that no longer exists.
"""

from __future__ import annotations

import re
from pathlib import Path

import attrs

from skill_checks.catalog import SkillCatalogError, SkillSource

README_NAME = "README.md"
TABLE_HEADING = "## What's here"
# A row's first cell names its group as a code span with a trailing slash, optionally linked to the folder, such as
# "| `python/` | ... |" or "| [`python/`](python/) | ... |".
GROUP_CELL = re.compile(r"^\|\s*\[?`([^`/]+)/`(?:\]\([^)]*\))?\s*\|")


@attrs.frozen
class GroupTableReport:
    """Groups that have skills but no row, and rows that name no group with skills."""

    missing_rows: tuple[str, ...]
    stale_rows: tuple[str, ...]

    @property
    def is_clean(self) -> bool:
        return not self.missing_rows and not self.stale_rows


def skill_groups(sources: tuple[SkillSource, ...], root: Path) -> frozenset[str]:
    """Return the top-level folder of every skill package under the repository root."""
    return frozenset(source.directory.relative_to(root.resolve()).parts[0] for source in sources)


def table_groups(readme_text: str) -> frozenset[str]:
    """Return the groups named in the rows of the README section under the table heading.

    The section runs from the heading to the next level-two heading. A README without the heading names no group.
    """
    groups: set[str] = set()
    in_section = False
    for line in readme_text.splitlines():
        if line.startswith("## "):
            in_section = line.strip() == TABLE_HEADING
            continue
        match = GROUP_CELL.match(line) if in_section else None
        if match:
            groups.add(match.group(1))
    return frozenset(groups)


def compare_groups(sources: tuple[SkillSource, ...], root: Path) -> GroupTableReport:
    """Compare the skill groups on disk with the README table at the repository root.

    Raises:
        SkillCatalogError: If the repository root has no README.
    """
    on_disk = skill_groups(sources, root)
    try:
        readme = (root / README_NAME).read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise SkillCatalogError(f"no {README_NAME} at {root}") from error
    listed = table_groups(readme)
    return GroupTableReport(
        missing_rows=tuple(sorted(on_disk - listed)),
        stale_rows=tuple(sorted(listed - on_disk)),
    )


def format_group_report(report: GroupTableReport) -> str:
    """Render one line per missing or stale row, then the totals."""
    lines = [
        f"FAIL  {group}/ holds skills but has no row in the {README_NAME} group table" for group in report.missing_rows
    ]
    lines.extend(
        f"FAIL  the {README_NAME} group table lists {group}/, which holds no skill" for group in report.stale_rows
    )
    lines.append(f"groups: {len(report.missing_rows)} missing row(s), {len(report.stale_rows)} stale row(s)")
    return "\n".join(lines) + "\n"
