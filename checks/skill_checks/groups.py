"""Fail when the README's group table and the skill group folders disagree, or a skill is misplaced.

A skill's group is its folder directly under `skills/`, such as `nix` for `skills/nix/nix-flakes`. The README's
"What's here" table gives one row per group, so a visitor can see what the repository covers without opening every
folder. A group added, renamed, or emptied without its row leaves the README describing a layout that no longer
exists. A skill outside `skills/`, directly in it, or deeper than one group is misplaced. Skills for work in this
repository itself are the exception: they sit directly in `.agents/skills/` and need no row.
"""

from __future__ import annotations

import re
from pathlib import Path

import attrs

from skill_checks.catalog import SkillCatalogError, SkillSource

README_NAME = "README.md"
TABLE_HEADING = "## What's here"
SKILLS_DIRECTORY = "skills"
LOCAL_SKILLS_DIRECTORY = (".agents", "skills")
# A row's first cell names its group as a code span with a trailing slash, optionally linked to the folder, such as
# "| `nix/` | ... |" or "| [`nix/`](skills/nix/) | ... |".
GROUP_CELL = re.compile(r"^\|\s*\[?`([^`]+)/`(?:\]\([^)]*\))?\s*\|")


@attrs.frozen
class GroupTableReport:
    """Groups that have skills but no row, rows that name no group with skills, and misplaced skills."""

    missing_rows: tuple[str, ...]
    stale_rows: tuple[str, ...]
    misplaced: tuple[str, ...] = ()

    @property
    def is_clean(self) -> bool:
        return not self.missing_rows and not self.stale_rows and not self.misplaced


def skill_groups(sources: tuple[SkillSource, ...], root: Path) -> tuple[frozenset[str], tuple[str, ...]]:
    """Return the groups that hold skills, and the root-relative directories of misplaced skills."""
    groups: set[str] = set()
    misplaced: list[str] = []
    for source in sources:
        relative = source.directory.relative_to(root.resolve())
        match relative.parts:
            case (top, group, _) if top == SKILLS_DIRECTORY:
                groups.add(group)
            case (*parents, _) if tuple(parents) == LOCAL_SKILLS_DIRECTORY:
                continue
            case _:
                misplaced.append(relative.as_posix())
    return frozenset(groups), tuple(sorted(misplaced))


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
    on_disk, misplaced = skill_groups(sources, root)
    try:
        readme = (root / README_NAME).read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise SkillCatalogError(f"no {README_NAME} at {root}") from error
    listed = table_groups(readme)
    return GroupTableReport(
        missing_rows=tuple(sorted(on_disk - listed)),
        stale_rows=tuple(sorted(listed - on_disk)),
        misplaced=misplaced,
    )


def format_group_report(report: GroupTableReport) -> str:
    """Render one line per misplaced skill and per missing or stale row, then the totals."""
    lines = [f"FAIL  {path}/ is not directly in a group folder under {SKILLS_DIRECTORY}/" for path in report.misplaced]
    lines.extend(
        f"FAIL  {group}/ holds skills but has no row in the {README_NAME} group table" for group in report.missing_rows
    )
    lines.extend(
        f"FAIL  the {README_NAME} group table lists {group}/, which holds no skill" for group in report.stale_rows
    )
    lines.append(
        f"groups: {len(report.missing_rows)} missing row(s), {len(report.stale_rows)} stale row(s), "
        f"{len(report.misplaced)} misplaced skill(s)"
    )
    return "\n".join(lines) + "\n"
