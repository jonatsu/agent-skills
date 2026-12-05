"""Tests for the report path helper."""

from pathlib import Path

from skill_checks.paths import display_path


def test_a_path_inside_the_root_is_shown_relative() -> None:
    assert display_path(Path("/repo/python/a/SKILL.md"), Path("/repo")) == "python/a/SKILL.md"


def test_a_path_outside_the_root_is_shown_unchanged() -> None:
    assert display_path(Path("/elsewhere/SKILL.md"), Path("/repo")) == "/elsewhere/SKILL.md"
