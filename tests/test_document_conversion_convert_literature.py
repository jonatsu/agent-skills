"""Behavioral tests for the document-conversion skill's convert-literature.py, run against a fake MarkItDown."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import unittest

from fake_markitdown import FAKE_VERSION, ConversionScriptTestCase
from skill_locator import skill_directory

SCRIPT = skill_directory("document-conversion") / "scripts" / "convert-literature.py"

EXIT_CLEAN = 0
EXIT_FAILED = 1
EXIT_USAGE = 2

TIMESTAMP = r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+\+00:00"


class ConvertLiteratureTestCase(ConversionScriptTestCase):
    script = SCRIPT

    def read_output(self, relative: str) -> str:
        return (self.outputs / relative).read_text(encoding="utf-8")


class ProvenanceTests(ConvertLiteratureTestCase):
    """A converted paper carries quoted front matter that names its source, hash, and inferred metadata."""

    def test_author_year_title_filename_gives_front_matter_and_a_summary(self) -> None:
        _ = self.write("Smith_2025_Deep_Learning.pdf", "body text")
        digest = hashlib.sha256(b"body text").hexdigest()
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(
            result.stdout,
            "converted Smith_2025_Deep_Learning.pdf Smith_2025_Deep_Learning.md\n"
            "Summary: 1 converted, 0 skipped, 0 failed\n",
        )
        document = self.read_output("Smith_2025_Deep_Learning.md")
        expected = (
            '---\ntitle: "Deep Learning"\nauthor: "Smith"\nyear: "2025"\nsource: "Smith_2025_Deep_Learning.pdf"\n'
            f'source_sha256: "{digest}"\nconverted_at: "(?P<when>{TIMESTAMP})"\n'
            f'markitdown_version: "{FAKE_VERSION}"\n---\n# Converted\nbody text'
        )
        self.assertRegex(document, f"^{expected}$")

    def test_filename_without_the_convention_has_no_author_or_year(self) -> None:
        _ = self.write("lecture_notes.pdf", "body")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        front_matter = self.read_output("lecture_notes.md").split("---\n")[1]
        self.assertTrue(front_matter.startswith('title: "lecture notes"\nsource: "lecture_notes.pdf"\n'))
        self.assertNotIn("author:", front_matter)
        self.assertNotIn("year:", front_matter)

    def test_year_outside_the_nineteen_hundreds_and_two_thousands_is_not_a_year(self) -> None:
        _ = self.write("Smith_1850_Old_Paper.pdf", "body")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertNotIn("year:", self.read_output("Smith_1850_Old_Paper.md"))

    def test_years_in_the_nineteen_hundreds_and_two_thousands_are_years(self) -> None:
        _ = self.write("Smith_1999_Old_Paper.pdf", "body")
        _ = self.write("Smith_2000_New_Paper.pdf", "body")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertIn('year: "1999"\n', self.read_output("Smith_1999_Old_Paper.md"))
        self.assertIn('year: "2000"\n', self.read_output("Smith_2000_New_Paper.md"))

    def test_title_the_converter_finds_wins_over_the_filename(self) -> None:
        _ = self.write("Smith_2025_File_Title.pdf", "TITLE: Real Title\nbody")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertIn('title: "Real Title"\n', self.read_output("Smith_2025_File_Title.md"))

    def test_quotes_and_colons_in_a_title_stay_valid_yaml_scalars(self) -> None:
        _ = self.write('Smith_2025_Say "hi": a note.pdf', "body")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertIn('title: "Say \\"hi\\": a note"\n', self.read_output('Smith_2025_Say "hi": a note.md'))


class SelectionTests(ConvertLiteratureTestCase):
    def test_only_pdf_files_are_converted_whatever_their_case(self) -> None:
        _ = self.write("a.pdf")
        _ = self.write("B.PDF")
        _ = self.write("c.docx")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(self.output_files(), ["B.md", "a.md"])

    def test_subdirectories_are_ignored_unless_recursive_and_then_preserved(self) -> None:
        _ = self.write("top.pdf")
        _ = self.write("nested/deep.pdf")
        flat = self.run_script(self.inputs, self.outputs)
        self.assertEqual(flat.returncode, EXIT_CLEAN, flat.stderr)
        self.assertEqual(self.output_files(), ["top.md"])
        deep = self.run_script(self.inputs, self.outputs, "--recursive")
        self.assertEqual(deep.returncode, EXIT_CLEAN, deep.stderr)
        self.assertEqual(self.output_files(), ["nested/deep.md", "top.md"])

    def test_organize_by_year_places_each_paper_under_its_year_or_unknown_year(self) -> None:
        _ = self.write("Smith_2025_Paper.pdf")
        _ = self.write("notes.pdf")
        result = self.run_script(self.inputs, self.outputs, "--organize-by-year")
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(self.output_files(), ["2025/Smith_2025_Paper.md", "unknown-year/notes.md"])

    def test_no_pdf_is_reported_and_exits_zero(self) -> None:
        _ = self.write("a.txt")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertIn("Summary: 0 converted, 0 skipped, 0 failed", result.stdout)
        self.assertIn("No PDF files found", result.stdout)


class StatusTests(ConvertLiteratureTestCase):
    """A failed conversion exits 1; a skipped file does not."""

    def test_failed_conversion_exits_one_and_writes_no_output_for_it(self) -> None:
        _ = self.write("a-bad.pdf", "FAIL")
        _ = self.write("b-good.pdf", "fine")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_FAILED, result.stderr)
        self.assertIn("failed    a-bad.pdf RuntimeError: cannot parse", result.stdout)
        self.assertIn("Summary: 1 converted, 0 skipped, 1 failed", result.stdout)
        self.assertEqual(self.output_files(), ["b-good.md"])

    def test_empty_conversion_is_a_failure_unless_allowed(self) -> None:
        _ = self.write("blank.pdf", "EMPTY")
        refused = self.run_script(self.inputs, self.outputs)
        self.assertEqual(refused.returncode, EXIT_FAILED, refused.stderr)
        self.assertIn("conversion produced empty Markdown", refused.stdout)
        self.assertEqual(self.output_files(), [])
        allowed = self.run_script(self.inputs, self.outputs, "--allow-empty")
        self.assertEqual(allowed.returncode, EXIT_CLEAN, allowed.stderr)
        self.assertEqual(self.output_files(), ["blank.md"])

    def test_symbolic_link_is_skipped_and_never_handed_to_the_converter(self) -> None:
        target = self.write("real.pdf", "real")
        (self.inputs / "link.pdf").symlink_to(target)
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertIn("skipped   link.pdf symbolic links are disabled", result.stdout)
        self.assertEqual(self.converted_names(), ["real.pdf"])

    def test_existing_output_is_kept_unless_overwrite_is_given(self) -> None:
        _ = self.write("a.pdf", "new text")
        self.outputs.mkdir()
        _ = (self.outputs / "a.md").write_text("old output", encoding="utf-8")
        kept = self.run_script(self.inputs, self.outputs)
        self.assertEqual(kept.returncode, EXIT_CLEAN, kept.stderr)
        self.assertIn("skipped   a.pdf a.md", kept.stdout)
        self.assertEqual(self.read_output("a.md"), "old output")
        replaced = self.run_script(self.inputs, self.outputs, "--overwrite")
        self.assertEqual(replaced.returncode, EXIT_CLEAN, replaced.stderr)
        self.assertIn("# Converted\nnew text", self.read_output("a.md"))

    def test_source_larger_than_the_byte_limit_is_skipped(self) -> None:
        _ = self.write("big.pdf", "x" * 11)
        _ = self.write("small.pdf", "x" * 10)
        result = self.run_script(self.inputs, self.outputs, "--max-bytes", "10")
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertIn("source exceeds byte limit (11 > 10)", result.stdout)
        self.assertEqual(self.output_files(), ["small.md"])


class IndexTests(ConvertLiteratureTestCase):
    def index_body(self) -> list[str]:
        """Return INDEX.md without its volatile `Generated:` line."""
        lines = self.read_output("INDEX.md").splitlines()
        self.assertRegex(lines[2], rf"^Generated: {TIMESTAMP}$")
        return lines[:2] + lines[3:]

    def test_index_groups_papers_by_year_with_unknown_year_last(self) -> None:
        _ = self.write("Smith_2025_Zeta.pdf")
        _ = self.write("Jones_2019_Alpha_Beta.pdf")
        _ = self.write("Lee_2019_Aardvark.pdf")
        _ = self.write("Kim_2019_apple.pdf")
        _ = self.write("Roe_2019_Banana.pdf")
        _ = self.write("notes.pdf")
        result = self.run_script(self.inputs, self.outputs, "--create-index")
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(
            self.index_body(),
            [
                "# Literature Index",
                "",
                "Documents: 6",
                "",
                "## 2019",
                "",
                "- [Aardvark](Lee_2019_Aardvark.md) — Lee",
                "- [Alpha Beta](Jones_2019_Alpha_Beta.md) — Jones",
                "- [apple](Kim_2019_apple.md) — Kim",
                "- [Banana](Roe_2019_Banana.md) — Roe",
                "",
                "## 2025",
                "",
                "- [Zeta](Smith_2025_Zeta.md) — Smith",
                "",
                "## Unknown year",
                "",
                "- [notes](notes.md)",
            ],
        )

    def test_index_escapes_link_labels_and_percent_encodes_link_targets(self) -> None:
        _ = self.write("Smith_2025_[Draft] A b.pdf")
        result = self.run_script(self.inputs, self.outputs, "--create-index")
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertIn("- [\\[Draft\\] A b](Smith_2025_%5BDraft%5D%20A%20b.md) — Smith", self.index_body())

    def test_index_lists_only_documents_that_were_written_but_the_catalog_lists_every_record(self) -> None:
        _ = self.write("Lee_2021_Good.pdf", "fine")
        _ = self.write("Lee_2022_Bad.pdf", "FAIL")
        result = self.run_script(self.inputs, self.outputs, "--create-index")
        self.assertEqual(result.returncode, EXIT_FAILED, result.stderr)
        self.assertIn("Documents: 1", self.index_body())
        self.assertNotIn("Bad", self.read_output("INDEX.md"))
        catalog = json.loads(self.read_output("catalog.json"))
        self.assertEqual(
            [(r["source"], r["status"], r["year"]) for r in catalog],
            [("Lee_2021_Good.pdf", "converted", "2021"), ("Lee_2022_Bad.pdf", "failed", "2022")],
        )
        self.assertEqual(catalog[1]["error"], "RuntimeError: cannot parse")
        self.assertEqual(catalog[0]["source_sha256"], hashlib.sha256(b"fine").hexdigest())

    def test_no_index_or_catalog_without_the_flag(self) -> None:
        _ = self.write("Smith_2025_Paper.pdf")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(self.output_files(), ["Smith_2025_Paper.md"])


class UsageErrorTests(ConvertLiteratureTestCase):
    """A bad invocation exits 2 before any conversion."""

    def assert_usage_error(self, result: subprocess.CompletedProcess[str], message: str) -> None:
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn(message, result.stderr)
        self.assertEqual(self.converted_names(), [])

    def test_missing_input_directory(self) -> None:
        result = self.run_script(self.root / "absent", self.outputs)
        self.assert_usage_error(result, "input directory does not exist")
        self.assertFalse(self.outputs.exists())

    def test_input_that_is_a_file(self) -> None:
        result = self.run_script(self.write("a.pdf"), self.outputs)
        self.assert_usage_error(result, "input path is not a directory")

    def test_non_positive_byte_limit(self) -> None:
        result = self.run_script(self.inputs, self.outputs, "--max-bytes", "0")
        self.assert_usage_error(result, "--max-bytes must be positive")

    def test_missing_positional_arguments(self) -> None:
        result = self.run_script(self.inputs)
        self.assert_usage_error(result, "usage:")

    def test_unimportable_markitdown_is_reported_with_the_setup_hint(self) -> None:
        _ = self.write("a.pdf")
        _ = (self.fake / "markitdown" / "__init__.py").write_text("raise ModuleNotFoundError('markitdown')\n")
        result = self.run_script(self.inputs, self.outputs)
        self.assert_usage_error(result, "markitdown is not importable by this interpreter")
        self.assertIn("references/markitdown_setup.md", result.stderr)

    @unittest.skipIf(importlib.util.find_spec("markitdown"), "the real markitdown is installed in this interpreter")
    @unittest.expectedFailure
    def test_missing_markitdown_install_is_reported_with_the_setup_hint(self) -> None:
        # Defect: version("markitdown") runs before the guarded import, so an interpreter with no MarkItDown
        # install dies with a PackageNotFoundError traceback (exit 1) instead of the hint (exit 2).
        _ = self.write("a.pdf")
        result = self.run_script(self.inputs, self.outputs, with_fake=False)
        self.assertEqual(result.returncode, EXIT_USAGE, result.stderr[-300:])
        self.assertRegex(result.stderr, re.escape("markitdown is not importable by this interpreter"))


if __name__ == "__main__":
    unittest.main()
