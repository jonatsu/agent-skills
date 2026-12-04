"""Tests for the README group-table check."""

from collections.abc import Callable
from pathlib import Path

from skill_checks.catalog import discover_skill_sources
from skill_checks.groups import GroupTableReport, compare_groups, table_groups

TABLE = """# Skills

## What's here

| Group | Skills for |
| -- | -- |
| `python/` | Python |
| `rust/` | Rust |

## Using a skill

| `notes/` | a table under another heading names no group |
"""


def _compare(root: Path, readme: str) -> GroupTableReport:
    (root / "README.md").write_text(readme, encoding="utf-8")
    return compare_groups(discover_skill_sources(root), root)


def test_every_group_with_a_row_passes(tmp_path: Path, write_skill: Callable[[str], Path]) -> None:
    write_skill("python/python-style")
    write_skill("rust/rust-style")

    assert _compare(tmp_path, TABLE).is_clean


def test_a_group_without_a_row_and_a_row_without_a_group_are_reported(
    tmp_path: Path, write_skill: Callable[[str], Path]
) -> None:
    write_skill("python/python-style")
    write_skill("nix/nix-flakes")

    assert _compare(tmp_path, TABLE) == GroupTableReport(missing_rows=("nix",), stale_rows=("rust",))


def test_rows_outside_the_section_are_ignored() -> None:
    assert table_groups(TABLE) == frozenset({"python", "rust"})


def test_a_readme_without_the_section_lists_no_group() -> None:
    assert table_groups("# Skills\n\n| `python/` | Python |\n") == frozenset()
