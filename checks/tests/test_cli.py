"""Tests for how the command line reports a check that could not run."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

from skill_checks.cli import main


@pytest.fixture
def repository(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    monkeypatch.chdir(tmp_path)
    return tmp_path.resolve()


def test_a_missing_readme_exits_2_with_one_message(
    repository: Path, write_skill: Callable[[str], Path], capsys: pytest.CaptureFixture[str]
) -> None:
    write_skill("python/python-style")
    subprocess.run(["git", "add", "python"], check=True)

    assert main(["groups"]) == 2

    captured = capsys.readouterr()
    assert captured.err == f"skill-checks: no README.md at {repository}\n"
    assert captured.out == ""


def test_an_empty_catalog_exits_2_for_every_command_that_reads_it(
    repository: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    for command in ("names", "descriptions", "attributions", "evals", "rust-examples", "locate x"):
        assert main(command.split()) == 2
        assert capsys.readouterr().err.startswith("skill-checks: ")


def test_a_command_outside_a_repository_exits_2(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))

    assert main(["names"]) == 2
    assert capsys.readouterr().err.startswith("skill-checks: cannot find repository root")
