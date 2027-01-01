"""Behavioral tests for the agent-context-files skill's bundled check script."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from skill_locator import skill_directory

CHECK_SCRIPT = skill_directory("agent-context-files") / "scripts" / "check-agent-context.py"

EXIT_OK = 0
EXIT_ERRORS = 1
EXIT_USAGE = 2

FINDING = re.compile(r"^(error|warning): (.+?): ([a-z-]+): ", re.MULTILINE)
SCOPED_RULE = '---\npaths:\n  - "src/**"\n---\n'


def _run(*arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CHECK_SCRIPT), *arguments],
        check=False,
        capture_output=True,
        text=True,
    )


def _findings(output: str) -> set[tuple[str, str, str]]:
    return {(severity, kind, path) for severity, path, kind in FINDING.findall(output)}


def _build(root: Path, files: dict[str, str], links: dict[str, str] | None = None) -> None:
    """Write files, then symbolic links given as link path to target text."""
    for relative, text in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    for relative, target in (links or {}).items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.symlink_to(target)


def _snapshot(root: Path) -> dict[str, tuple[int, int, str | bytes | None]]:
    entries = {}
    for path in [root, *root.rglob("*")]:
        status = path.lstat()
        content = os.readlink(path) if path.is_symlink() else path.read_bytes() if path.is_file() else None
        entries[path.relative_to(root).as_posix()] = (status.st_mode, status.st_mtime_ns, content)
    return entries


class CheckAgentContextTests(unittest.TestCase):
    def _project(self, files: dict[str, str], links: dict[str, str] | None = None) -> Path:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name).resolve()
        _build(root, files, links)
        return root

    def _assert_result(self, root: Path, status: int, expected: set[tuple[str, str, str]]) -> None:
        result = _run(str(root))
        self.assertEqual(_findings(result.stdout), expected, result.stdout + result.stderr)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)

    def test_healthy_project_passes(self) -> None:
        root = self._project(
            {
                "AGENTS.md": "Read `pkg/AGENTS.md` and `.agents/rules/style.md`.\n",
                "pkg/AGENTS.md": "Package notes.\n",
                ".agents/rules/style.md": SCOPED_RULE + "Style.\n",
            },
            {"CLAUDE.md": "AGENTS.md", "pkg/CLAUDE.md": "AGENTS.md", ".claude/rules": "../.agents/rules"},
        )
        self._assert_result(root, EXIT_OK, set())

    def test_each_error_fails_the_run(self) -> None:
        linked = {"CLAUDE.md": "AGENTS.md"}
        named_rule = {"AGENTS.md": "`.agents/rules/r.md`\n", ".agents/rules/r.md": SCOPED_RULE}
        cases = [
            ("broken-link", "AGENTS.md", {"AGENTS.md": "[x](gone.md)\n"}, linked),
            ("broken-symlink", "CLAUDE.md", {}, linked),
            ("different", "CLAUDE.md", {"AGENTS.md": "One.\n", "CLAUDE.md": "Two.\n"}, {}),
            # An import shown as an example is not an import.
            ("different", "CLAUDE.md", {"AGENTS.md": "One.\n", "CLAUDE.md": "```\n @AGENTS.md\n```\n"}, {}),
            ("not-loaded", "pkg/AGENTS.md", {"AGENTS.md": "`pkg/AGENTS.md`\n", "pkg/AGENTS.md": "P.\n"}, linked),
            ("not-loaded", ".agents/rules/r.md", named_rule, linked),
            ("not-loaded", "AGENTS.md", {"AGENTS.md": "A.\n", ".claude/CLAUDE.md": "C.\n"}, {}),
            ("broken-import", "AGENTS.md", {"AGENTS.md": "@gone.md\n"}, linked),
        ]
        for kind, path, files, links in cases:
            with self.subTest(kind=kind, path=path, files=files):
                self._assert_result(self._project(files, links), EXIT_ERRORS, {("error", kind, path)})

    def test_warnings_alone_pass(self) -> None:
        outside = self._project({"shared.md": "Shared.\n"}) / "shared.md"
        linked = {"CLAUDE.md": "AGENTS.md"}
        cases = [
            ("missing-path", "AGENTS.md", {"AGENTS.md": "`docs/gone.md`\n"}, linked),
            ("not-named", "pkg/AGENTS.md", {"AGENTS.md": "A.\n", "pkg/AGENTS.md": "P.\n"}, linked | {"pkg/CLAUDE.md": "AGENTS.md"}),
            ("always-loaded", ".claude/rules/r.md", {"AGENTS.md": "`.claude/rules/r.md`\n", ".claude/rules/r.md": "R.\n"}, linked),
            ("long", "AGENTS.md", {"AGENTS.md": "line\n" * 201}, linked),
            ("import", "AGENTS.md", {"AGENTS.md": "@notes.md\n", "notes.md": "N.\n"}, linked),
            ("extra-lines", "CLAUDE.md", {"AGENTS.md": "A.\n", "CLAUDE.md": "@AGENTS.md\nMore.\n"}, {}),
            ("outside", "docs/AGENTS.md", {"AGENTS.md": "A.\n"}, linked | {"docs/AGENTS.md": str(outside)}),
            ("override", "AGENTS.override.md", {"AGENTS.md": "`AGENTS.override.md`\n", "AGENTS.override.md": "O.\n"}, linked),
            ("copy", "CLAUDE.md", {"AGENTS.md": "Same.\n", "CLAUDE.md": "Same.\n"}, {}),
            ("not-loaded", "CLAUDE.md", {"CLAUDE.md": "Only Claude.\n"}, {}),
        ]  # fmt: skip
        for kind, path, files, links in cases:
            with self.subTest(kind=kind):
                self._assert_result(self._project(files, links), EXIT_OK, {("warning", kind, path)})

    def test_examples_and_look_alikes_are_not_findings(self) -> None:
        fenced = "```markdown\n[x](gone.md)\n`docs/gone.md`\n @gone.md\n```\n"
        prose = "Use `origin/main` and `@web/index.html`. Mail someone@example.com. Install @types/node.\n"
        root = self._project(
            {
                "AGENTS.md": fenced + prose + "`.agents/rules/r.md` `.claude/rules/r.md`\n",
                "web/index.html": "",
                ".agents/rules/r.md": SCOPED_RULE,
                ".claude/rules/r.md": "@../../.agents/rules/r.md\n",
            },
            {"CLAUDE.md": "AGENTS.md"},
        )
        # The importing rule has no `paths`, which is a separate and correct warning.
        self._assert_result(root, EXIT_OK, {("warning", "always-loaded", ".claude/rules/r.md")})

    def test_claude_folder_file_that_imports_agents_is_not_a_finding(self) -> None:
        root = self._project({"AGENTS.md": "A.\n", ".claude/CLAUDE.md": "@../AGENTS.md\n"})
        self._assert_result(root, EXIT_OK, set())

    def test_package_name_in_a_scoped_rule_is_not_an_import(self) -> None:
        root = self._project(
            {"AGENTS.md": "`.claude/rules/r.md`\n", ".claude/rules/r.md": SCOPED_RULE + "Install @types/node.\n"},
            {"CLAUDE.md": "AGENTS.md"},
        )
        self._assert_result(root, EXIT_OK, set())

    @unittest.skipUnless(shutil.which("git"), "needs Git")
    def test_missing_path_that_git_ignores_is_not_a_finding(self) -> None:
        root = self._project(
            {"AGENTS.md": "Logs go to `.cache/`, and results to `out/`.\n", ".gitignore": ".cache/\n"},
            {"CLAUDE.md": "AGENTS.md"},
        )
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        self.assertEqual(_run(str(root)).stdout.count("missing-path"), 1)
        self.assertIn("`out/`", _run(str(root)).stdout)

    def test_fence_inside_a_list_item_hides_its_examples(self) -> None:
        root = self._project(
            {"AGENTS.md": "10. Write:\n\n    ```markdown\n    [x](gone.md)\n    @gone.md\n    ```\n"},
            {"CLAUDE.md": "AGENTS.md"},
        )
        self._assert_result(root, EXIT_OK, set())

    def test_skipped_folders_are_named_and_not_checked(self) -> None:
        broken = "[x](gone.md)\n"
        root = self._project(
            {
                "AGENTS.md": "A.\n",
                "fixtures/AGENTS.md": broken,
                "old/AGENTS.md": broken,
                "clone/.git/HEAD": "",
                "clone/AGENTS.md": broken,
            },
            {"CLAUDE.md": "AGENTS.md"},
        )
        result = _run(str(root), "--exclude", "*/old/*")
        self.assertEqual(_findings(result.stdout), set(), result.stdout)
        self.assertEqual(result.returncode, EXIT_OK, result.stdout + result.stderr)
        skipped = [line for line in result.stdout.splitlines() if line.startswith("Skipped")]
        for folder in ("fixtures/", "old/", "clone/"):
            self.assertIn(folder, " ".join(skipped))

    def test_unusable_arguments_exit_two(self) -> None:
        root = self._project({})
        for arguments in (("--unknown", str(root)), (str(root / "absent"),)):
            with self.subTest(arguments=arguments):
                self.assertEqual(_run(*arguments).returncode, EXIT_USAGE)

    @unittest.skipIf(os.geteuid() == 0, "root can read any folder")
    def test_unreadable_folder_exits_two(self) -> None:
        root = self._project({"locked/AGENTS.md": "A.\n"})
        (root / "locked").chmod(0)
        self.addCleanup((root / "locked").chmod, 0o700)
        result = _run(str(root))
        self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)

    def test_changes_nothing_in_the_project(self) -> None:
        root = self._project(
            {"AGENTS.md": "[x](gone.md)\n", "pkg/CLAUDE.md": "C.\n", ".agents/rules/r.md": "R.\n"},
            {"CLAUDE.md": "AGENTS.md", "pkg/AGENTS.md": "gone.md"},
        )
        before = _snapshot(root)
        self.assertEqual(_run(str(root)).returncode, EXIT_ERRORS)
        self.assertEqual(_snapshot(root), before)


if __name__ == "__main__":
    unittest.main()
