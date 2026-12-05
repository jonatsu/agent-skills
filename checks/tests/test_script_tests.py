"""Tests for the check that every bundled script has a test naming it."""

from __future__ import annotations

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

from skill_checks.catalog import discover_skill_sources
from skill_checks.cli import main
from skill_checks.script_tests import ScriptTestReport, check_script_tests, format_script_test_report


@pytest.fixture
def repository(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    return tmp_path.resolve()


def _write(root: Path, relative: str, text: str = "") -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _track(root: Path, *relatives: str) -> None:
    subprocess.run(["git", "add", "--", *relatives], cwd=root, check=True)


def _check(root: Path) -> ScriptTestReport:
    return check_script_tests(discover_skill_sources(root), root)


def test_a_script_named_by_a_tracked_test_passes(repository: Path, write_skill: Callable[[str], Path]) -> None:
    write_skill("docs/diagram-tool")
    _write(repository, "docs/diagram-tool/scripts/render-diagram.py")
    _write(repository, "tests/test_diagram.py", 'SCRIPT = "scripts/render-diagram.py"\n')
    _track(repository, "docs", "tests")

    assert _check(repository) == ScriptTestReport(scripts_checked=1, untested=())


def test_a_script_no_test_names_is_reported(repository: Path, write_skill: Callable[[str], Path]) -> None:
    write_skill("docs/diagram-tool")
    _write(repository, "docs/diagram-tool/scripts/render-diagram.py")
    _write(repository, "docs/diagram-tool/scripts/lint-diagram.sh")
    _write(repository, "tests/test_diagram.py", 'SCRIPT = "render-diagram.py"\n')
    _track(repository, "docs", "tests")

    report = _check(repository)

    assert report == ScriptTestReport(
        scripts_checked=2, untested=(repository / "docs/diagram-tool/scripts/lint-diagram.sh",)
    )
    assert format_script_test_report(report, repository) == (
        "FAIL  docs/diagram-tool/scripts/lint-diagram.sh has no test under tests/ that names it\n"
        "script-tests: 2 script(s) checked, 1 without a test\n"
    )


def test_fixture_and_vendored_scripts_are_ignored(repository: Path, write_skill: Callable[[str], Path]) -> None:
    write_skill("meta/forge")
    _write(repository, "meta/forge/evals/fixtures/flawed/scripts/check_flawed.py")
    _write(repository, "meta/forge/scripts/skills-ref/src/skills_ref/parser.py")
    _write(repository, "tests/test_other.py", "nothing here\n")
    _track(repository, "meta", "tests")

    assert _check(repository) == ScriptTestReport(scripts_checked=0, untested=())


def test_a_script_beside_the_vendored_tree_is_still_checked(
    repository: Path, write_skill: Callable[[str], Path]
) -> None:
    write_skill("meta/forge")
    _write(repository, "meta/forge/scripts/init-skill.py")
    _write(repository, "meta/forge/scripts/skills-ref/src/skills_ref/parser.py")
    _write(repository, "tests/test_other.py", "nothing here\n")
    _track(repository, "meta", "tests")

    assert _check(repository).untested == (repository / "meta/forge/scripts/init-skill.py",)


def test_an_untracked_test_file_does_not_count(repository: Path, write_skill: Callable[[str], Path]) -> None:
    write_skill("docs/diagram-tool")
    _write(repository, "docs/diagram-tool/scripts/render-diagram.py")
    _write(repository, "tests/test_other.py", "nothing here\n")
    _write(repository, "tests/test_diagram.py", 'SCRIPT = "render-diagram.py"\n')
    _track(repository, "docs", "tests/test_other.py")

    assert _check(repository).untested == (repository / "docs/diagram-tool/scripts/render-diagram.py",)


def test_a_name_outside_the_tests_folder_does_not_count(repository: Path, write_skill: Callable[[str], Path]) -> None:
    write_skill("docs/diagram-tool")
    _write(repository, "docs/diagram-tool/scripts/render-diagram.py")
    _write(repository, "docs/diagram-tool/SKILL.md", "---\nname: fixture\n---\nRun render-diagram.py\n")
    _track(repository, "docs")

    assert _check(repository).scripts_checked == 1
    assert len(_check(repository).untested) == 1


def test_the_command_exits_1_for_a_missing_test_and_0_otherwise(
    repository: Path,
    write_skill: Callable[[str], Path],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    write_skill("docs/diagram-tool")
    _write(repository, "docs/diagram-tool/scripts/render-diagram.py")
    _write(repository, "tests/test_other.py", "nothing here\n")
    _track(repository, "docs", "tests")
    monkeypatch.chdir(repository)

    assert main(["script-tests"]) == 1
    assert capsys.readouterr().out == (
        "FAIL  docs/diagram-tool/scripts/render-diagram.py has no test under tests/ that names it\n"
        "script-tests: 1 script(s) checked, 1 without a test\n"
    )

    _write(repository, "tests/test_other.py", "render-diagram.py\n")
    _track(repository, "tests")

    assert main(["script-tests"]) == 0
    assert capsys.readouterr().out == "script-tests: 1 script(s) checked, 0 without a test\n"
