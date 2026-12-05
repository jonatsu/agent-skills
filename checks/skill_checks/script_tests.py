"""Fail when a script a skill bundles has no test under the top-level `tests/` folder.

A bundled script runs on a user's machine without anyone reviewing it again, so each one keeps a test. The check
asks one simple question: does some tracked file under `tests/` name the script's file name? The test files locate
their scripts by file name, so the presence of the name is the signal; what the test asserts is for review.
"""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

import attrs

from skill_checks.catalog import SkillSource
from skill_checks.git_index import candidate_files
from skill_checks.paths import display_path

SCRIPT_SUFFIXES = frozenset({".py", ".sh", ".bash"})
SCRIPTS_FOLDER = "scripts"
TESTS_FOLDER = "tests"
# Folder sequences, relative to a skill package, whose files are not the skill's own scripts: deliberately flawed
# fixture projects, and a vendored upstream tree that keeps its own tests.
EXCLUDED_SEQUENCES = (("evals", "fixtures"), ("scripts", "skills-ref"))


@attrs.frozen
class ScriptTestReport:
    """The bundled scripts checked, and the ones no test names."""

    scripts_checked: int
    untested: tuple[Path, ...]

    @property
    def is_clean(self) -> bool:
        return not self.untested


def tracked_files(root: Path) -> tuple[Path, ...]:
    """Return the files Git tracks under the repository root, resolved and sorted."""
    resolved = root.resolve()
    return tuple(path for path in candidate_files(resolved, "*") if path.is_file())


def bundled_scripts(sources: tuple[SkillSource, ...], tracked: Iterable[Path]) -> tuple[Path, ...]:
    """Return the tracked scripts that skill packages bundle, sorted.

    A bundled script has a script suffix and sits under a `scripts/` folder of a skill package, outside the
    excluded fixture and vendored trees.
    """
    directories = {source.directory for source in sources}
    scripts: list[Path] = []
    for path in tracked:
        if path.suffix not in SCRIPT_SUFFIXES:
            continue
        package = next((parent for parent in path.parents if parent in directories), None)
        if package is not None and _is_bundled(path.relative_to(package)):
            scripts.append(path)
    return tuple(sorted(scripts))


def untested_scripts(scripts: Iterable[Path], test_text: str) -> tuple[Path, ...]:
    """Return the scripts whose file name does not appear in `test_text`."""
    return tuple(script for script in scripts if script.name not in test_text)


def check_script_tests(sources: tuple[SkillSource, ...], root: Path) -> ScriptTestReport:
    """Report which bundled scripts no tracked file under `<root>/tests/` names."""
    resolved = root.resolve()
    tracked = tracked_files(resolved)
    tests_folder = resolved / TESTS_FOLDER
    test_text = "\n".join(
        path.read_text(encoding="utf-8", errors="replace") for path in tracked if path.is_relative_to(tests_folder)
    )
    scripts = bundled_scripts(sources, tracked)
    return ScriptTestReport(scripts_checked=len(scripts), untested=untested_scripts(scripts, test_text))


def format_script_test_report(report: ScriptTestReport, root: Path) -> str:
    """Render one line per script without a test, then the totals."""
    lines = [
        f"FAIL  {display_path(script, root.resolve())} has no test under {TESTS_FOLDER}/ that names it"
        for script in report.untested
    ]
    lines.append(f"script-tests: {report.scripts_checked} script(s) checked, {len(report.untested)} without a test")
    return "\n".join(lines) + "\n"


def _is_bundled(relative: Path) -> bool:
    folders = relative.parts[:-1]
    if SCRIPTS_FOLDER not in folders:
        return False
    return not any(_contains_sequence(folders, sequence) for sequence in EXCLUDED_SEQUENCES)


def _contains_sequence(folders: tuple[str, ...], sequence: tuple[str, ...]) -> bool:
    width = len(sequence)
    return any(folders[start : start + width] == sequence for start in range(len(folders) - width + 1))
