"""Behavioral tests for docs-code-sample-standards' sample-audit.py against throwaway documentation trees."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from skill_locator import skill_directory

SCRIPT = skill_directory("docs-code-sample-standards") / "scripts" / "sample-audit.py"

EXIT_OK = 0
EXIT_UNREADABLE = 1
EXIT_USAGE = 2

FENCE = "`" * 3
# Built at run time so no credential-shaped literal sits in this file for secret scanners to flag.
LIVE_KEY = "sk_" + "live_" + "A1b2C3d4E5f6G7h8"

PAGE = f"""\
# Guide

{FENCE}
$ curl https://api.example.com/v1/items
{{"id": 1}}
{FENCE}

{FENCE}python tier=compile
client = Client(api_key="{LIVE_KEY}")
items = client.list(...)
{FENCE}

{FENCE}bash
# list the items, then remove them
curl --insecure https://api.example.com/v1/items
{FENCE}

{FENCE}bash tier=run
curl -H "Authorization: Bearer <YOUR_API_KEY>" https://api.example.com/v1/items
{FENCE}

{FENCE}text
{FENCE}
"""


def _run(*args: str | Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *map(str, args)],
        check=False,
        capture_output=True,
        text=True,
    )


def _write(root: Path, relative: str, text: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text(text, encoding="utf-8")
    return path


def _snapshot(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): path.read_text(encoding="utf-8")
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


class SampleAuditTests(unittest.TestCase):
    """The script inventories every fenced block, flags pattern defects, and never changes or echoes the corpus."""

    def setUp(self) -> None:
        self._temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self._temporary.cleanup)
        self.root = Path(self._temporary.name)
        _write(self.root, "guide.md", PAGE)

    def _rows(self, *args: str | Path) -> list[dict[str, object]]:
        result = _run(self.root, "--format", "json", *args)
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        rows: list[dict[str, object]] = json.loads(result.stdout)
        return rows

    def test_inventory_lists_every_non_empty_block_with_its_position(self) -> None:
        rows = self._rows()
        self.assertEqual(
            [(row["line"], row["lang"]) for row in rows], [(3, ""), (8, "python"), (13, "bash"), (18, "bash")]
        )

    def test_unlabelled_shell_block_gets_prompt_and_output_flags(self) -> None:
        flags = self._rows()[0]["flags"]
        self.assertEqual(flags, ["no-language-id", "prompt-char", "output-in-command-block"])

    def test_credential_and_ellipsis_are_flagged_and_compile_tier_is_normalised(self) -> None:
        row = self._rows()[1]
        self.assertEqual(row["tier"], "compile-only")
        self.assertEqual(row["flags"], ["ellipsis-omission", "credential-shaped-literal"])

    def test_shell_comment_is_not_a_prompt_and_insecure_switch_is_flagged(self) -> None:
        row = self._rows()[2]
        self.assertEqual(row["tier"], "unset")
        self.assertEqual(row["flags"], ["insecure-switch"])

    def test_clean_block_has_no_flags(self) -> None:
        row = self._rows()[3]
        self.assertEqual(row["tier"], "run")
        self.assertEqual(row["flags"], [])

    def test_placeholder_style_other_than_the_policys_is_flagged(self) -> None:
        _ = _write(self.root, "angle.md", f"{FENCE}bash\ncurl -H 'X-Key: <api-key>' https://example.com\n{FENCE}\n")
        flagged = {row["path"]: row["flags"] for row in self._rows("--placeholder-style", "upper")}
        self.assertEqual(flagged["angle.md"], ["placeholder-style:angle"])
        self.assertEqual({row["path"]: row["flags"] for row in self._rows()}["angle.md"], [])

    def test_variadic_and_spread_syntax_is_not_an_ellipsis_omission(self) -> None:
        _ = _write(self.root, "spread.md", f"{FENCE}go\nfmt.Println(args...)\nf(...rest)\n{FENCE}\n")
        flagged = {row["path"]: row["flags"] for row in self._rows()}
        self.assertEqual(flagged["spread.md"], [])

    def test_max_lines_flags_a_longer_block(self) -> None:
        _ = _write(self.root, "long.md", f"{FENCE}python\na = 1\nb = 2\nc = 3\n{FENCE}\n")
        flagged = {row["path"]: row["flags"] for row in self._rows("--max-lines", "2")}
        self.assertEqual(flagged["long.md"], ["over-length"])

    def test_tsv_and_summary_report_the_same_census(self) -> None:
        tsv = _run(self.root)
        self.assertEqual(tsv.returncode, EXIT_OK, tsv.stderr)
        lines = tsv.stdout.splitlines()
        self.assertEqual(lines[0], "path\tline\tlang\tlines\tchars\ttier\tflags")
        self.assertEqual(len(lines), 5)
        summary = _run(self.root, "--format", "summary")
        self.assertEqual(summary.returncode, EXIT_OK, summary.stderr)
        self.assertIn("samples: 4  files: 1", summary.stdout)
        self.assertIn("credential-shaped-literal: 1", summary.stdout)

    def test_output_never_contains_the_matched_credential(self) -> None:
        for fmt in ("tsv", "json", "summary"):
            result = _run(self.root, "--format", fmt)
            self.assertNotIn(LIVE_KEY, result.stdout)
            self.assertNotIn(LIVE_KEY, result.stderr)

    def test_extension_filter_and_hidden_and_vendored_directories(self) -> None:
        _ = _write(self.root, "page.mdx", f"{FENCE}js\nlet a = 1\n{FENCE}\n")
        _ = _write(self.root, "notes.txt", f"{FENCE}js\nlet b = 2\n{FENCE}\n")
        _ = _write(self.root, ".hidden/secret.md", f"{FENCE}js\nlet c = 3\n{FENCE}\n")
        _ = _write(self.root, "node_modules/pkg/readme.md", f"{FENCE}js\nlet d = 4\n{FENCE}\n")
        paths = {row["path"] for row in self._rows()}
        self.assertEqual(paths, {"guide.md", "page.mdx"})
        self.assertEqual({row["path"] for row in self._rows("--ext", "txt")}, {"notes.txt"})

    def test_running_the_script_leaves_the_corpus_unchanged(self) -> None:
        before = _snapshot(self.root)
        _ = self._rows()
        self.assertEqual(_snapshot(self.root), before)

    def test_symlinked_file_is_not_followed(self) -> None:
        with tempfile.TemporaryDirectory() as elsewhere:
            target = _write(Path(elsewhere), "target.md", f"{FENCE}js\na\n{FENCE}\n")
            (self.root / "linked.md").symlink_to(target)
            self.assertNotIn("linked.md", {row["path"] for row in self._rows()})

    @unittest.skipIf(os.name == "nt" or (hasattr(os, "geteuid") and os.geteuid() == 0), "needs permission checks")
    def test_unreadable_file_fails_with_status_one_and_still_reports_the_rest(self) -> None:
        locked = _write(self.root, "locked.md", f"{FENCE}js\na\n{FENCE}\n")
        locked.chmod(0)
        self.addCleanup(locked.chmod, 0o600)
        result = _run(self.root, "--format", "json")
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn("cannot read locked.md", result.stderr)
        self.assertIn("guide.md", {row["path"] for row in json.loads(result.stdout)})

    def test_directory_that_does_not_exist_fails_with_status_two(self) -> None:
        result = _run(self.root / "missing")
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("not a directory", result.stderr)

    def test_invalid_options_fail_with_status_two(self) -> None:
        for args in (["--format", "xml"], ["--max-lines", "0"], ["--placeholder-style", "square"], ["--bogus"]):
            with self.subTest(args=args):
                self.assertEqual(_run(self.root, *args).returncode, EXIT_USAGE)

    def test_help_prints_usage_and_succeeds(self) -> None:
        result = _run("--help")
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        self.assertIn("usage:", result.stdout)


if __name__ == "__main__":
    unittest.main()
