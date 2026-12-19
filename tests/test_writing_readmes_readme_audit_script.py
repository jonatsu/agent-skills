"""Behavioral tests for writing-readmes' readme-audit.sh against throwaway README fixtures."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from skill_locator import skill_directory

SCRIPT = skill_directory("writing-readmes") / "scripts" / "readme-audit.sh"

EXIT_NO_README = 1
EXIT_USAGE = 64

SAMPLE_README = """\
# Sample

[![CI](https://img.shields.io/badge/ci-passing-green.svg)](https://example.com/ci)

Sample slices logs.

## Contents

- [Install](#install)

## Install

```sh
# not a heading
[ignored](inside-a-fence.md)
```

![](img/missing.png)
<img src="logo.png">

See [the guide](docs/guide.md), [a missing page](docs/absent.md#top), [root guide](/docs/guide.md),
[a space](docs/with%20space.md), [the site](https://example.com), and [mail](mailto:a@example.com).

TODO write the usage section.

[definition]: gone.md
"""


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text(text, encoding="utf-8")


def _line(stdout: str, label: str) -> str:
    """Return the first output line that starts with `label`."""
    for line in stdout.splitlines():
        if line.startswith(label):
            return line
    raise AssertionError(f"no line starts with {label!r} in:\n{stdout}")


def _broken_links(stdout: str) -> list[str]:
    lines = stdout.splitlines()
    start = next(index for index, line in enumerate(lines) if line.startswith("BROKEN RELATIVE LINKS")) + 1
    found: list[str] = []
    for line in lines[start:]:
        if not line.startswith("  "):
            break
        found.append(line.strip())
    return found


class ReadmeAuditTests(unittest.TestCase):
    """The script prints facts about one README, never changes the tree, and rejects bad input with a status."""

    repo: Path

    @classmethod
    def setUpClass(cls) -> None:
        cls.repo = Path(tempfile.mkdtemp())
        _write(cls.repo / "README.md", SAMPLE_README)
        _write(cls.repo / "docs" / "guide.md", "guide\n")
        _write(cls.repo / "docs" / "with space.md", "spaced\n")

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.repo)

    def _run(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["bash", str(SCRIPT), *args], check=False, capture_output=True, text=True)

    def test_repository_root_reports_the_root_readme_facts(self) -> None:
        result = self._run(str(self.repo))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(_line(result.stdout, "FILE:"), f"FILE: {self.repo}/README.md")
        self.assertEqual(_line(result.stdout, "SECTION COUNT"), "SECTION COUNT (h2-h6): 2")
        self.assertIn("BADGES IN FIRST 40 LINES: 1", result.stdout)
        self.assertIn("IMAGES WITHOUT ALT TEXT: 2", result.stdout)
        self.assertIn("RELATIVE IMAGE LINKS: 1", result.stdout)

    def test_first_code_block_line_is_reported(self) -> None:
        result = self._run(str(self.repo / "README.md"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(_line(result.stdout, "FIRST CODE BLOCK").startswith("FIRST CODE BLOCK: line 13,"))

    def test_headings_inside_a_fence_are_not_counted_and_keep_file_line_numbers(self) -> None:
        result = self._run(str(self.repo / "README.md"))
        self.assertIn("  11:## Install", result.stdout)
        self.assertNotIn("not a heading", result.stdout)

    def test_only_missing_relative_links_are_reported(self) -> None:
        result = self._run(str(self.repo / "README.md"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            _broken_links(result.stdout),
            ["MISSING: img/missing.png", "MISSING: docs/absent.md#top", "MISSING: gone.md"],
        )

    def test_placeholder_and_hand_written_contents_are_reported(self) -> None:
        result = self._run(str(self.repo / "README.md"))
        self.assertIn("TODO write the usage section.", result.stdout)
        self.assertIn("HAND-WRITTEN TOC at line 7:## Contents", result.stdout)

    def test_unreplaced_template_placeholders_are_reported(self) -> None:
        readme = self.repo / "templated" / "README.md"
        _write(readme, "# {{PROJECT_NAME}}\n\nDone.\n")
        result = self._run(str(readme))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("{{PROJECT_NAME}}", result.stdout)

    def test_shadowed_readme_is_named_and_the_rendered_one_is_audited(self) -> None:
        repo = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, repo)
        _write(repo / ".github" / "README.md", "# Rendered\n")
        _write(repo / "README.md", "# Hidden\n")
        result = self._run(str(repo))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(_line(result.stdout, "FILE:"), f"FILE: {repo}/.github/README.md")
        self.assertIn(f"SHADOWED: {repo}/README.md is never rendered", result.stdout)

    def test_plain_text_readme_is_found_when_no_markdown_readme_exists(self) -> None:
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        _write(folder / "README.txt", "# Survey data\n")
        result = self._run(str(folder))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(_line(result.stdout, "FILE:"), f"FILE: {folder}/README.txt")

    def test_markdown_readme_wins_over_a_plain_text_one_without_a_shadow_warning(self) -> None:
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        _write(folder / "README.md", "# Markdown\n")
        _write(folder / "README.txt", "# Plain\n")
        result = self._run(str(folder))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(_line(result.stdout, "FILE:"), f"FILE: {folder}/README.md")
        self.assertNotIn("SHADOWED", result.stdout)

    def test_relative_links_resolve_from_the_readme_directory(self) -> None:
        repo = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, repo)
        _write(repo / ".github" / "README.md", "[near](near.md) [far](../far.md)\n")
        _write(repo / ".github" / "near.md", "near\n")
        result = self._run(str(repo))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(_broken_links(result.stdout), ["MISSING: ../far.md"])

    def test_running_the_script_leaves_the_tree_unchanged(self) -> None:
        before = sorted(path.relative_to(self.repo) for path in self.repo.rglob("*"))
        result = self._run(str(self.repo))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(path.relative_to(self.repo) for path in self.repo.rglob("*")), before)

    def test_help_prints_usage_and_succeeds(self) -> None:
        result = self._run("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Usage:", result.stdout)

    def test_directory_without_a_readme_fails_with_status_one(self) -> None:
        with tempfile.TemporaryDirectory() as empty:
            result = self._run(empty)
        self.assertEqual(result.returncode, EXIT_NO_README)
        self.assertIn("NO README FOUND", result.stdout)

    def test_missing_path_fails_with_status_one(self) -> None:
        result = self._run(str(self.repo / "absent" / "README.md"))
        self.assertEqual(result.returncode, EXIT_NO_README)
        self.assertIn("NOT A FILE", result.stdout)

    def test_path_that_looks_like_an_option_fails_with_status_64(self) -> None:
        result = self._run("--output=should-not-exist")
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("must not start with a dash", result.stderr)

    def test_extra_argument_fails_with_status_64(self) -> None:
        result = self._run(str(self.repo), "second")
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("at most one path", result.stderr)


if __name__ == "__main__":
    unittest.main()
