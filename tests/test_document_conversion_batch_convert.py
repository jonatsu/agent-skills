"""Behavioral tests for the document-conversion skill's batch-convert.py, run against a fake MarkItDown."""

from __future__ import annotations

import json
import subprocess
import unittest

from fake_markitdown import FAKE_VERSION, ConversionScriptTestCase
from skill_locator import skill_directory

SCRIPT = skill_directory("document-conversion") / "scripts" / "batch-convert.py"

EXIT_CLEAN = 0
EXIT_FAILED = 1
EXIT_USAGE = 2


class BatchConvertTestCase(ConversionScriptTestCase):
    script = SCRIPT


class ConversionTests(BatchConvertTestCase):
    """Matching files become Markdown under the output directory; the exit status reports failures."""

    def test_matching_files_are_converted_and_others_ignored(self) -> None:
        _ = self.write("notes.txt", "hello")
        _ = self.write("data.json", "{}")
        _ = self.write("skip.xyz", "ignored")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(
            result.stdout,
            "converted data.json data.json.md\nconverted notes.txt notes.txt.md\n"
            "Summary: 2 converted, 0 skipped, 0 failed\n",
        )
        self.assertEqual(self.output_files(), ["data.json.md", "notes.txt.md"])
        self.assertEqual((self.outputs / "notes.txt.md").read_text(encoding="utf-8"), "# Converted\nhello")

    def test_files_sharing_a_stem_do_not_collide_because_the_source_suffix_is_kept(self) -> None:
        _ = self.write("paper.txt", "from text")
        _ = self.write("paper.json", "from json")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual((self.outputs / "paper.txt.md").read_text(encoding="utf-8"), "# Converted\nfrom text")
        self.assertEqual((self.outputs / "paper.json.md").read_text(encoding="utf-8"), "# Converted\nfrom json")

    def test_subdirectories_are_ignored_unless_recursive(self) -> None:
        _ = self.write("top.txt")
        _ = self.write("nested/deep.txt")
        flat = self.run_script(self.inputs, self.outputs)
        self.assertEqual(flat.returncode, EXIT_CLEAN, flat.stderr)
        self.assertEqual(self.output_files(), ["top.txt.md"])

    def test_recursive_run_keeps_the_relative_directories(self) -> None:
        _ = self.write("top.txt")
        _ = self.write("nested/deep.txt")
        result = self.run_script(self.inputs, self.outputs, "--recursive")
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(self.output_files(), ["nested/deep.txt.md", "top.txt.md"])

    def test_extensions_option_is_normalized_and_replaces_the_default_list(self) -> None:
        _ = self.write("a.txt")
        _ = self.write("b.CSV")
        result = self.run_script(self.inputs, self.outputs, "--extensions", "csv", " .TXT ")
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(self.output_files(), ["a.txt.md", "b.CSV.md"])

    def test_no_matching_file_is_reported_and_exits_zero(self) -> None:
        _ = self.write("skip.xyz")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertIn("Summary: 0 converted, 0 skipped, 0 failed", result.stdout)
        self.assertIn("No matching files found for: ", result.stdout)

    def test_failed_conversion_exits_one_but_the_other_files_still_convert(self) -> None:
        _ = self.write("a-bad.txt", "FAIL")
        _ = self.write("b-good.txt", "fine")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_FAILED, result.stderr)
        self.assertIn("failed    a-bad.txt RuntimeError: cannot parse", result.stdout)
        self.assertIn("Summary: 1 converted, 0 skipped, 1 failed", result.stdout)
        self.assertEqual(self.output_files(), ["b-good.txt.md"])

    def test_fail_fast_stops_after_the_first_failure(self) -> None:
        _ = self.write("a-bad.txt", "FAIL")
        _ = self.write("b-good.txt", "fine")
        result = self.run_script(self.inputs, self.outputs, "--fail-fast")
        self.assertEqual(result.returncode, EXIT_FAILED, result.stderr)
        self.assertEqual(self.converted_names(), ["a-bad.txt"])
        self.assertEqual(self.output_files(), [])

    def test_empty_conversion_is_a_failure_unless_allowed(self) -> None:
        _ = self.write("blank.txt", "EMPTY")
        refused = self.run_script(self.inputs, self.outputs)
        self.assertEqual(refused.returncode, EXIT_FAILED, refused.stderr)
        self.assertIn("conversion produced empty Markdown", refused.stdout)
        self.assertEqual(self.output_files(), [])
        allowed = self.run_script(self.inputs, self.outputs, "--allow-empty")
        self.assertEqual(allowed.returncode, EXIT_CLEAN, allowed.stderr)
        self.assertEqual((self.outputs / "blank.txt.md").read_text(encoding="utf-8"), "")


class SkipTests(BatchConvertTestCase):
    """Files the script declines to convert are skipped, not failed, so the run still exits 0."""

    def test_symbolic_link_is_skipped_and_never_handed_to_the_converter(self) -> None:
        target = self.write("real.txt", "real")
        (self.inputs / "link.txt").symlink_to(target)
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertIn("skipped   link.txt symbolic links are disabled", result.stdout)
        self.assertEqual(self.converted_names(), ["real.txt"])
        self.assertEqual(self.output_files(), ["real.txt.md"])

    def test_existing_output_is_kept_unless_overwrite_is_given(self) -> None:
        _ = self.write("a.txt", "new text")
        self.outputs.mkdir()
        _ = (self.outputs / "a.txt.md").write_text("old output", encoding="utf-8")
        kept = self.run_script(self.inputs, self.outputs)
        self.assertEqual(kept.returncode, EXIT_CLEAN, kept.stderr)
        self.assertIn("skipped   a.txt a.txt.md", kept.stdout)
        self.assertEqual((self.outputs / "a.txt.md").read_text(encoding="utf-8"), "old output")
        replaced = self.run_script(self.inputs, self.outputs, "--overwrite")
        self.assertEqual(replaced.returncode, EXIT_CLEAN, replaced.stderr)
        self.assertEqual((self.outputs / "a.txt.md").read_text(encoding="utf-8"), "# Converted\nnew text")

    def test_source_larger_than_the_byte_limit_is_skipped(self) -> None:
        _ = self.write("big.txt", "x" * 11)
        _ = self.write("small.txt", "x" * 10)
        result = self.run_script(self.inputs, self.outputs, "--max-bytes", "10")
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertIn("source exceeds byte limit (11 > 10)", result.stdout)
        self.assertEqual(self.output_files(), ["small.txt.md"])


class ManifestTests(BatchConvertTestCase):
    def test_manifest_lists_each_record_without_the_source_contents(self) -> None:
        _ = self.write("a.txt", "TITLE: A Title\nsecret body")
        _ = self.write("b.txt", "FAIL")
        manifest = self.root / "manifest.json"
        result = self.run_script(self.inputs, self.outputs, "--manifest", manifest)
        self.assertEqual(result.returncode, EXIT_FAILED, result.stderr)
        payload = json.loads(manifest.read_text(encoding="utf-8"))
        self.assertEqual(payload["markitdown_version"], FAKE_VERSION)
        self.assertEqual(payload["input_dir"], str(self.inputs))
        self.assertEqual(payload["output_dir"], str(self.outputs))
        self.assertEqual(
            [(r["source"], r["output"], r["status"], r["title"]) for r in payload["records"]],
            [("a.txt", "a.txt.md", "converted", "A Title"), ("b.txt", None, "failed", None)],
        )
        self.assertEqual(payload["records"][1]["error"], "RuntimeError: cannot parse")
        self.assertNotIn("secret body", manifest.read_text(encoding="utf-8"))


class PluginAndServiceTests(BatchConvertTestCase):
    def test_plugins_are_off_by_default(self) -> None:
        _ = self.write("a.txt")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(self.init_lines(), ["init enable_plugins=False"])
        self.assertNotIn("WARNING", result.stderr)

    def test_plugins_flag_enables_them_with_a_warning(self) -> None:
        _ = self.write("a.txt")
        result = self.run_script(self.inputs, self.outputs, "--plugins")
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(self.init_lines(), ["init enable_plugins=True"])
        self.assertIn("WARNING: loading installed MarkItDown plugins", result.stderr)

    def test_audio_extension_needs_the_external_service_flag(self) -> None:
        _ = self.write("talk.wav")
        refused = self.run_script(self.inputs, self.outputs, "--extensions", ".wav")
        self.assertEqual(refused.returncode, EXIT_USAGE)
        self.assertIn("can invoke an external transcription service: .wav", refused.stderr)
        self.assertEqual(self.converted_names(), [])
        allowed = self.run_script(self.inputs, self.outputs, "--extensions", ".wav", "--allow-external-services")
        self.assertEqual(allowed.returncode, EXIT_CLEAN, allowed.stderr)
        self.assertEqual(self.converted_names(), ["talk.wav"])

    def test_default_extensions_never_include_audio(self) -> None:
        _ = self.write("talk.mp3")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(self.converted_names(), [])


class UsageErrorTests(BatchConvertTestCase):
    """A bad invocation exits 2 before any conversion or output directory."""

    def assert_usage_error(self, result: subprocess.CompletedProcess[str], message: str) -> None:
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn(message, result.stderr)
        self.assertFalse(self.outputs.exists())
        self.assertEqual(self.converted_names(), [])

    def test_missing_input_directory(self) -> None:
        result = self.run_script(self.root / "absent", self.outputs)
        self.assert_usage_error(result, "input directory does not exist")

    def test_input_that_is_a_file(self) -> None:
        file = self.write("a.txt")
        result = self.run_script(file, self.outputs)
        self.assert_usage_error(result, "input path is not a directory")

    def test_non_positive_byte_limit(self) -> None:
        result = self.run_script(self.inputs, self.outputs, "--max-bytes", "0")
        self.assert_usage_error(result, "--max-bytes must be positive")

    def test_extension_that_is_only_a_dot(self) -> None:
        result = self.run_script(self.inputs, self.outputs, "--extensions", ".")
        self.assert_usage_error(result, "A file extension cannot be only '.'")

    def test_blank_extension_list(self) -> None:
        result = self.run_script(self.inputs, self.outputs, "--extensions", " ")
        self.assert_usage_error(result, "At least one file extension is required")

    def test_missing_positional_arguments(self) -> None:
        result = self.run_script(self.inputs)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("usage:", result.stderr)

    def test_unimportable_markitdown_is_reported_with_the_setup_hint(self) -> None:
        _ = self.write("a.txt")
        _ = (self.fake / "markitdown" / "__init__.py").write_text("raise ModuleNotFoundError('markitdown')\n")
        result = self.run_script(self.inputs, self.outputs)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("markitdown is not importable by this interpreter", result.stderr)
        self.assertIn("references/markitdown_setup.md", result.stderr)


if __name__ == "__main__":
    unittest.main()
