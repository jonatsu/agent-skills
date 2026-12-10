"""Behavioral tests for Documentation Architecture's bundled checker."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from skill_locator import skill_directory

CHECK_SCRIPT = skill_directory("documentation-architecture") / "scripts" / "check-documentation-architecture.py"

EXIT_OK = 0
EXIT_FINDINGS = 1


def _run(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CHECK_SCRIPT), str(root)],
        check=False,
        capture_output=True,
        text=True,
    )


def _write(root: Path, relative: str, text: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class CheckContextArchitectureTests(unittest.TestCase):
    """Cover the distinction between structural routes and ordinary references."""

    def setUp(self) -> None:
        self._temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self._temporary.cleanup)
        self.root = Path(self._temporary.name)
        _write(
            self.root,
            "AGENTS.md",
            "# Root\n\n"
            "| File | What it holds | Read when |\n"
            "| --- | --- | --- |\n"
            "| `docs/index.md` | Documentation routes | Working with project documentation |\n",
        )

    def test_inline_markdown_link_is_not_a_structural_route(self) -> None:
        _write(
            self.root,
            "docs/index.md",
            "# Index\n\nSee [Child](child.md) for background.\n",
        )
        _write(self.root, "docs/child.md", "# Child\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_FINDINGS, result.stdout)
        self.assertIn("docs/child.md: unreachable", result.stdout)

    def test_incidental_backticked_path_is_not_a_structural_route(self) -> None:
        _write(self.root, "docs/index.md", "# Index\n\nCompare behavior with `child.md`.\n")
        _write(self.root, "docs/child.md", "# Child\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_FINDINGS, result.stdout)
        self.assertIn("docs/child.md: unreachable", result.stdout)

    def test_standalone_inclusion_link_routes_through_an_intermediate_hub(self) -> None:
        _write(
            self.root,
            "docs/index.md",
            "# Index\n\nUse the child before changing the documentation structure.\n\n[Child](child.md)\n",
        )
        _write(self.root, "docs/child.md", "# Child\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_OK, result.stdout)
        self.assertEqual(result.stdout.strip(), "clean")

    def test_read_when_table_routes_through_an_intermediate_hub(self) -> None:
        _write(
            self.root,
            "docs/index.md",
            "# Index\n\n"
            "| File | What it holds | Read when |\n"
            "| --- | --- | --- |\n"
            "| `child.md` | Child guidance | Changing the child behavior |\n",
        )
        _write(self.root, "docs/child.md", "# Child\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_OK, result.stdout)
        self.assertEqual(result.stdout.strip(), "clean")

    def test_read_when_table_file_cell_is_a_structural_route(self) -> None:
        _write(self.root, "docs/index.md", "# Index\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_OK, result.stdout)
        self.assertEqual(result.stdout.strip(), "clean")

    def test_symptom_table_read_cell_is_a_structural_route(self) -> None:
        _write(
            self.root,
            "AGENTS.md",
            "# Root\n\n| Symptom | Read |\n| --- | --- |\n| The build reports stale output | `docs/finding.md` |\n",
        )
        _write(self.root, "docs/finding.md", "# Finding\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_OK, result.stdout)
        self.assertEqual(result.stdout.strip(), "clean")

    def test_read_before_table_file_cell_is_a_structural_route(self) -> None:
        _write(
            self.root,
            "AGENTS.md",
            "# Root\n\n"
            "| Read before you touch | File | What it holds |\n"
            "| --- | --- | --- |\n"
            "| Service configuration | `docs/service.md` | Service rules |\n",
        )
        _write(self.root, "docs/service.md", "# Service\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_OK, result.stdout)
        self.assertEqual(result.stdout.strip(), "clean")

    def test_trigger_keyed_list_item_is_a_structural_route(self) -> None:
        _write(
            self.root,
            "AGENTS.md",
            "# Root\n\n"
            "- Read before changing service configuration: "
            "[Service instructions](docs/service.md) cover deployment boundaries.\n",
        )
        _write(self.root, "docs/service.md", "# Service\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_OK, result.stdout)
        self.assertEqual(result.stdout.strip(), "clean")

    def test_each_supported_list_trigger_is_a_structural_route(self) -> None:
        _write(
            self.root,
            "AGENTS.md",
            "# Root\n\n"
            "- Read when the build changes: [Build](docs/build.md).\n"
            "- Read before editing docs: [Docs](docs/documentation.md).\n"
            "- If you see configuration drift: [Drift](docs/drift.md).\n"
            "- Symptom error: generated output is stale: [Stale output](docs/stale.md).\n",
        )
        for name in ("build", "documentation", "drift", "stale"):
            _write(self.root, f"docs/{name}.md", f"# {name.title()}\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_OK, result.stdout)
        self.assertEqual(result.stdout.strip(), "clean")

    def test_index_list_item_opening_with_a_link_is_a_structural_route(self) -> None:
        _write(
            self.root,
            "AGENTS.md",
            "# Root\n\n## Common Tasks\n\n"
            "- [Build](docs/build.md): how the release build runs and where its output goes.\n"
            "* **[Docs](docs/documentation.md)**, the house style for guides.\n"
            "+ [Drift](docs/drift.md)\n"
            "1. [Stale output](docs/stale.md) explains why generated files go stale\n"
            "   and how to regenerate them.\n",
        )
        for name in ("build", "documentation", "drift", "stale"):
            _write(self.root, f"docs/{name}.md", f"# {name.title()}\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_OK, result.stdout)
        self.assertEqual(result.stdout.strip(), "clean")

    def test_index_list_item_routes_through_an_intermediate_index(self) -> None:
        _write(self.root, "AGENTS.md", "# Root\n\n- [Docs index](docs/index.md): every guide, by task.\n")
        _write(self.root, "docs/index.md", "# Index\n\n- [Child](child.md): the child's setup steps.\n")
        _write(self.root, "docs/child.md", "# Child\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_OK, result.stdout)
        self.assertEqual(result.stdout.strip(), "clean")

    def test_link_inside_a_prose_paragraph_is_not_an_index_route(self) -> None:
        _write(
            self.root,
            "AGENTS.md",
            "# Root\n\n[Child](docs/child.md) and the rest of this paragraph are prose, not a list.\n",
        )
        _write(self.root, "docs/child.md", "# Child\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_FINDINGS, result.stdout)
        self.assertIn("docs/child.md: unreachable", result.stdout)

    def test_trigger_keyed_list_item_requires_a_condition(self) -> None:
        _write(
            self.root,
            "AGENTS.md",
            "# Root\n\n- Read before: [Service instructions](docs/service.md).\n",
        )
        _write(self.root, "docs/service.md", "# Service\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_FINDINGS, result.stdout)
        self.assertIn("routing list item has an empty trigger condition", result.stdout)

    def test_routing_table_row_requires_a_trigger_condition(self) -> None:
        _write(
            self.root,
            "AGENTS.md",
            "# Root\n\n| Read when | File |\n| --- | --- |\n| | [Service instructions](docs/service.md) |\n",
        )
        _write(self.root, "docs/service.md", "# Service\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_FINDINGS, result.stdout)
        self.assertIn("has an empty trigger cell", result.stdout)
        self.assertIn("docs/service.md: unreachable", result.stdout)

    def test_list_item_that_opens_with_its_task_is_a_structural_route(self) -> None:
        _write(
            self.root,
            "docs/index.md",
            "# Index\n\n- Move commits between machines with\n  [a Git bundle](child.md).\n",
        )
        _write(self.root, "docs/child.md", "# Child\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_OK, result.stdout)
        self.assertEqual(result.stdout.strip(), "clean")

    def test_trigger_and_link_may_wrap_within_the_same_list_item(self) -> None:
        _write(
            self.root,
            "docs/index.md",
            "# Index\n\n- Read when changing the child:\n  [Child](child.md) has the details.\n",
        )
        _write(self.root, "docs/child.md", "# Child\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_OK, result.stdout)
        self.assertEqual(result.stdout.strip(), "clean")

    def test_wrapped_routes_accept_conditions_hard_breaks_and_reference_links(self) -> None:
        routes = (
            "- Read when changing the\n  child: [Child](child.md).",
            "- Read before changing the child:\\\n  [Child](child.md).",
            "- If you change the child:\n    [Child][route].\n\n[route]: child.md",
            "  - Symptom the child fails:\\\n    [Child][route].\n\n[route]: child.md",
        )
        _write(self.root, "docs/child.md", "# Child\n")
        for route in routes:
            with self.subTest(route=route):
                _write(self.root, "docs/index.md", f"# Index\n\n{route}\n")
                result = _run(self.root)
                self.assertEqual(result.returncode, EXIT_OK, result.stdout)

    def test_wrapped_route_stops_at_markdown_block_boundaries(self) -> None:
        # A list item after the route would route the child on its own, so only non-list blocks test the boundary.
        boundaries = (
            "  # See [Child](child.md)",
            "  | See [Child](child.md) |",
            "  ```md\n  [Child](child.md)\n  ```",
            "  ~~~md\n  [Child](child.md)\n  ~~~",
            "See [Child](child.md).",
            "\n  See [Child](child.md).",
        )
        _write(self.root, "docs/child.md", "# Child\n")
        for boundary in boundaries:
            with self.subTest(boundary=boundary):
                _write(
                    self.root,
                    "docs/index.md",
                    f"# Index\n\n- Read when changing the child:\n{boundary}\n",
                )
                result = _run(self.root)
                self.assertEqual(result.returncode, EXIT_FINDINGS, result.stdout)
                self.assertIn("docs/child.md: unreachable", result.stdout)

    def test_wrapped_route_keeps_its_first_line_for_trigger_diagnostics(self) -> None:
        _write(
            self.root,
            "docs/index.md",
            "# Index\n\n- Read before:\\\n  [Child](child.md).\n",
        )
        _write(self.root, "docs/child.md", "# Child\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_FINDINGS, result.stdout)
        self.assertIn("docs/index.md: line 3: routing list item has an empty trigger", result.stdout)

    def test_every_document_link_in_a_list_item_routes(self) -> None:
        _write(
            self.root,
            "docs/index.md",
            "# Index\n\n- [Setup](setup.md) on a new machine, and\n  [recovery](recovery.md) when it fails.\n",
        )
        _write(self.root, "docs/setup.md", "# Setup\n")
        _write(self.root, "docs/recovery.md", "# Recovery\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_OK, result.stdout)
        self.assertEqual(result.stdout.strip(), "clean")

    def test_line_number_inside_fenced_code_is_quoted_output(self) -> None:
        _write(
            self.root,
            "docs/index.md",
            "# Index\n\nThe daemon logged:\n\n```text\nerror @ handler.c:2174\n```\n",
        )

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_OK, result.stdout)
        self.assertEqual(result.stdout.strip(), "clean")

    def test_fence_inside_a_list_item_is_quoted_output_and_ends_only_on_a_bare_marker(self) -> None:
        _write(
            self.root,
            "docs/index.md",
            "# Index\n\n10. The daemon logged:\n\n    ```text\n    error @ handler.c:2174\n    ```not-a-close\n"
            "    still output @ worker.c:88\n    ```\n\nSee `driver.c:42`.\n",
        )

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_FINDINGS, result.stdout)
        self.assertIn("driver.c:42", result.stdout)
        self.assertNotIn("handler.c:2174", result.stdout)
        self.assertNotIn("worker.c:88", result.stdout)

    def test_explicit_sha256_pin_preserves_immutable_source_line_coordinates(self) -> None:
        digest = "ab" * 32
        for label in ("SHA-256", "sha256"):
            with self.subTest(label=label):
                _write(
                    self.root,
                    "docs/index.md",
                    f"# Index\n\nSources are pinned to {label} `{digest}`.\n\nSee `driver.c:42`.\n",
                )
                result = _run(self.root)
                self.assertEqual(result.returncode, EXIT_OK, result.stdout)

    def test_source_pin_can_wrap_but_must_be_in_the_document_head(self) -> None:
        digest = "cd" * 32
        _write(
            self.root,
            "docs/index.md",
            f"# Index\n\nSources are pinned to SHA-256:\\\n`{digest}`.\n\nSee `driver.c:42`.\n",
        )
        result = _run(self.root)
        self.assertEqual(result.returncode, EXIT_OK, result.stdout)

        _write(
            self.root,
            "docs/index.md",
            "# Index\n" + "\n" * 14 + f"Sources are pinned to SHA-256 `{digest}`.\nSee `driver.c:42`.\n",
        )
        result = _run(self.root)
        self.assertEqual(result.returncode, EXIT_FINDINGS, result.stdout)
        self.assertIn("line-number reference", result.stdout)

    def test_invalid_or_example_digests_do_not_exempt_line_references(self) -> None:
        digest = "ef" * 32
        declarations = (
            f"    Sources are pinned to SHA-256 `{digest}`.",
            f"SHA-256 `{digest}`.",
            f"Sources are pinned to `{digest}`.",
            f"Sources are pinned to SHA-256 `{digest[:-1]}`.",
            f"Sources are pinned to SHA-256 `{digest}0`.",
            f"Sources are pinned to SHA-256 `{'z' * 64}`.",
            f"```md\nSources are pinned to SHA-256 `{digest}`.\n```",
            f"``Sources are pinned to SHA-256 `{digest}`.``",
        )
        for declaration in declarations:
            with self.subTest(declaration=declaration):
                _write(self.root, "docs/index.md", f"# Index\n\n{declaration}\n\nSee `driver.c:42`.\n")
                result = _run(self.root)
                self.assertEqual(result.returncode, EXIT_FINDINGS, result.stdout)
                self.assertIn("line-number reference", result.stdout)

    def test_existing_commit_pin_still_exempts_source_line_coordinates(self) -> None:
        _write(
            self.root,
            "docs/index.md",
            "# Index\n\nSources are pinned to commit `abcdef1234`.\n\nSee `driver.c:42`.\n",
        )
        result = _run(self.root)
        self.assertEqual(result.returncode, EXIT_OK, result.stdout)

    def test_evidence_records_need_no_route_while_undated_documents_do(self) -> None:
        _write(self.root, "docs/evidence/cache/README.md", "# Hit rate\n")
        _write(self.root, "docs/2026-11-29-walk-test.md", "# Walk test\n\nSee `driver.c:42`.\n")
        _write(self.root, "docs/drafts/cache-draft.md", "# Cache draft\n")
        _write(self.root, "docs/cache.md", "# Cache\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_FINDINGS, result.stdout)
        self.assertNotIn("evidence/cache/README.md", result.stdout)
        self.assertNotIn("walk-test.md", result.stdout)
        self.assertNotIn("cache-draft.md", result.stdout)
        self.assertIn("docs/cache.md: unreachable", result.stdout)

    def test_root_ledgers_and_landing_files_are_exempt_without_exempting_other_root_files(self) -> None:
        _write(self.root, "BACKLOG.md", "# Backlog\n")
        _write(self.root, "SECURITY.md", "# Security Policy\n")
        _write(self.root, "NOTES.md", "# Notes\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_FINDINGS, result.stdout)
        self.assertNotIn("BACKLOG.md: unreachable", result.stdout)
        self.assertNotIn("SECURITY.md: unreachable", result.stdout)
        self.assertIn("NOTES.md: unreachable", result.stdout)

    def test_route_table_with_unrecognized_target_header_reports_the_header(
        self,
    ) -> None:
        _write(self.root, "AGENTS.md", "# Root\n")
        _write(
            self.root,
            "docs/index.md",
            "# Index\n\n"
            "| Document | What it holds | Read when |\n"
            "| --- | --- | --- |\n"
            "| `child.md` | Child guidance | Changing the child behavior |\n",
        )
        _write(self.root, "docs/child.md", "# Child\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_FINDINGS, result.stdout)
        self.assertIn(
            "docs/index.md: line 3: routing table has trigger column 'Read when' "
            "but no recognized target column ('File' or 'Read')",
            result.stdout,
        )
        self.assertIn("docs/child.md: unreachable", result.stdout)

    def test_troubleshooting_table_naming_no_document_is_not_a_route(self) -> None:
        _write(
            self.root,
            "AGENTS.md",
            "# Root\n\n"
            "| Symptom | Cause | Fix |\n"
            "| --- | --- | --- |\n"
            "| The service fails to start | A stale lock file | Remove `/run/app.lock` |\n",
        )

        result = _run(self.root)

        self.assertNotIn("routing table has trigger column", result.stdout)

    def test_trigger_table_linking_documents_without_target_header_reports_the_header(self) -> None:
        _write(
            self.root,
            "AGENTS.md",
            "# Root\n\n"
            "| Symptom | Doc |\n"
            "| --- | --- |\n"
            "| The build reports stale output | [Stale output](docs/stale.md) |\n",
        )
        _write(self.root, "docs/stale.md", "# Stale output\n")

        result = _run(self.root)

        self.assertEqual(result.returncode, EXIT_FINDINGS, result.stdout)
        self.assertIn(
            "AGENTS.md: line 3: routing table has trigger column 'Symptom' "
            "but no recognized target column ('File' or 'Read')",
            result.stdout,
        )

    def test_reference_links_route_in_tables_lists_and_standalone_inclusions(self) -> None:
        routes = (
            "| Read when | Read |\n| --- | --- |\n| Updating child | [Child][route] |",
            "- Read when updating child: [Child][route]",
            "[route][]",
            "[route]",
        )
        for route in routes:
            with self.subTest(route=route):
                _write(self.root, "docs/index.md", f"# Index\n\n{route}\n\n[route]: child.md#details\n")
                _write(self.root, "docs/child.md", "# Child\n")
                result = _run(self.root)
                self.assertEqual(result.returncode, EXIT_OK, result.stdout)

    def test_reference_labels_ignore_case_and_normalize_whitespace(self) -> None:
        _write(
            self.root,
            "docs/index.md",
            "# Index\n\n- Read when updating child: [Child][ROUTE   name]\n\n[route name]: child.md\n",
        )
        _write(self.root, "docs/child.md", "# Child\n")
        result = _run(self.root)
        self.assertEqual(result.returncode, EXIT_OK, result.stdout)

    def test_unused_or_undefined_reference_does_not_route(self) -> None:
        for content in (
            "[route]: child.md",
            "[missing]\n\n[route]: child.md",
            "[route][missing]\n\n[route]: child.md",
        ):
            with self.subTest(content=content):
                _write(self.root, "docs/index.md", f"# Index\n\n{content}\n")
                _write(self.root, "docs/child.md", "# Child\n")
                result = _run(self.root)
                self.assertIn("docs/child.md: unreachable", result.stdout)

    def test_incidental_reference_link_does_not_route(self) -> None:
        _write(
            self.root,
            "docs/index.md",
            "# Index\n\nSee [Child][route] for background.\n\n[route]: child.md\n",
        )
        _write(self.root, "docs/child.md", "# Child\n")
        self.assertIn("docs/child.md: unreachable", _run(self.root).stdout)

    def test_code_examples_cannot_define_or_follow_reference_routes(self) -> None:
        examples = (
            "```md\n[route]\n[route]: child.md\n```",
            "[route]\n\n~~~md\n[route]: child.md\n~~~",
            "- Read when updating child: `[Child][route]`\n\n[route]: child.md",
        )
        for example in examples:
            with self.subTest(example=example):
                _write(self.root, "docs/index.md", f"# Index\n\n{example}\n")
                _write(self.root, "docs/child.md", "# Child\n")
                self.assertIn("docs/child.md: unreachable", _run(self.root).stdout)

    def test_reference_links_still_require_table_trigger_headers(self) -> None:
        _write(
            self.root,
            "docs/index.md",
            "# Index\n\n| File | Description |\n| --- | --- |\n| [One][one] | First |\n| [Two][two] | Second |\n\n[one]: one.md\n[two]: two.md\n",
        )
        _write(self.root, "docs/one.md", "# One\n")
        _write(self.root, "docs/two.md", "# Two\n")
        self.assertIn("no recognized trigger column", _run(self.root).stdout)

    def test_nested_git_boundaries_exclude_candidates_and_routing_roots(self) -> None:
        for marker_kind in ("file", "directory"):
            with self.subTest(marker_kind=marker_kind):
                foreign = self.root / "docs" / marker_kind
                foreign.mkdir(parents=True)
                marker = foreign / ".git"
                if marker_kind == "file":
                    marker.write_text("gitdir: somewhere\n", encoding="utf-8")
                else:
                    marker.mkdir()
                _write(self.root, f"docs/{marker_kind}/AGENTS.md", "[Escape](../child.md)\n")
                _write(self.root, f"docs/{marker_kind}/foreign.md", "# Foreign\n")
        _write(self.root, "docs/index.md", "# Index\n")
        _write(self.root, "docs/child.md", "# Child\n")
        result = _run(self.root)
        self.assertIn("docs/child.md: unreachable", result.stdout)
        self.assertNotIn("foreign.md", result.stdout)

    def test_structural_route_cannot_enter_a_nested_worktree(self) -> None:
        _write(self.root, "docs/foreign/.git", "gitdir: somewhere\n")
        _write(self.root, "docs/foreign/index.md", "[Child](../child.md)\n")
        _write(self.root, "docs/index.md", "[Foreign](foreign/index.md)\n")
        _write(self.root, "docs/child.md", "# Child\n")
        self.assertIn("docs/child.md: unreachable", _run(self.root).stdout)

    def test_selected_root_may_itself_be_a_git_worktree(self) -> None:
        _write(self.root, ".git", "gitdir: somewhere\n")
        _write(self.root, "docs/index.md", "# Index\n")
        self.assertEqual(_run(self.root).returncode, EXIT_OK)

    def test_unreadable_unrelated_directory_does_not_crash_the_scan(self) -> None:
        _write(self.root, "docs/index.md", "# Index\n")
        blocked = self.root / "unreadable"
        blocked.mkdir()
        self.addCleanup(blocked.chmod, 0o700)
        blocked.chmod(0)
        result = _run(self.root)
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)


if __name__ == "__main__":
    unittest.main()
