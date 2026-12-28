"""Tests for the README group-table check."""

from collections.abc import Callable
from pathlib import Path

import pytest

from skill_checks.catalog import discover_skill_sources
from skill_checks.groups import GroupTableReport, compare_groups, format_group_report, table_groups

TABLE = """# Skills

## What's here

| Group | Skills for |
| -- | -- |
| `python/` | Python |
| [`rust/`](skills/rust/) | Rust |

## Using a skill

| `notes/` | a table under another heading names no group |
"""


def _compare(root: Path, readme: str) -> GroupTableReport:
    (root / "README.md").write_text(readme, encoding="utf-8")
    return compare_groups(discover_skill_sources(root), root)


def test_every_group_with_a_row_passes(tmp_path: Path, write_skill: Callable[[str], Path]) -> None:
    write_skill("skills/python/python-style")
    write_skill("skills/rust/rust-style")

    assert _compare(tmp_path, TABLE).is_clean


def test_a_group_without_a_row_and_a_row_without_a_group_are_reported(
    tmp_path: Path, write_skill: Callable[[str], Path]
) -> None:
    write_skill("skills/python/python-style")
    write_skill("skills/nix/nix-flakes")

    assert _compare(tmp_path, TABLE) == GroupTableReport(missing_rows=("nix",), stale_rows=("rust",))


@pytest.mark.parametrize(
    "cell",
    [
        "`programming-languages/python/`",
        "[`programming-languages/python/`](skills/programming-languages/python/)",
    ],
    ids=["plain", "linked"],
)
def test_a_row_names_a_nested_group_by_its_path(tmp_path: Path, write_skill: Callable[[str], Path], cell: str) -> None:
    write_skill("skills/programming-languages/python/python-style")

    assert _compare(tmp_path, f"## What's here\n\n| {cell} | Python |\n").is_clean


@pytest.mark.parametrize(
    "directory",
    ["nix/tools/nix-flakes", "skills/nix-flakes"],
    ids=["outside-skills", "directly-in-skills"],
)
def test_a_skill_in_no_group_is_misplaced_and_needs_no_row(
    tmp_path: Path, write_skill: Callable[[str], Path], directory: str
) -> None:
    write_skill(directory)

    report = _compare(tmp_path, "## What's here\n")

    assert report == GroupTableReport(missing_rows=(), stale_rows=(), misplaced=(directory,))
    assert not report.is_clean


def test_rows_outside_the_section_are_ignored() -> None:
    assert table_groups(TABLE) == frozenset({"python", "rust"})


def test_a_readme_without_the_section_lists_no_group() -> None:
    assert table_groups("# Skills\n\n| `python/` | Python |\n") == frozenset()


def test_the_report_names_each_missing_and_stale_row() -> None:
    report = GroupTableReport(missing_rows=("nix",), stale_rows=("rust",), misplaced=("skills/just",))

    assert format_group_report(report) == (
        "FAIL  skills/just/ is not in a group folder under skills/\n"
        "FAIL  nix/ holds skills but has no row in the README.md group table\n"
        "FAIL  the README.md group table lists rust/, which holds no skill\n"
        "groups: 1 missing row(s), 1 stale row(s), 1 misplaced skill(s)\n"
    )


def test_a_clean_report_is_one_summary_line() -> None:
    assert (
        format_group_report(GroupTableReport((), ()))
        == "groups: 0 missing row(s), 0 stale row(s), 0 misplaced skill(s)\n"
    )
