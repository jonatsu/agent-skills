"""Behavioral tests for the document-conversion skill's inspect-installation.py, run as the command agents call.

Each run sees only a fake `PATH` directory, so which converters exist is decided by the fixture: a stand-in `anydoc`
script, a fake `markitdown` package, and plugin entry points declared in synthetic distribution metadata.
"""

from __future__ import annotations

import importlib.metadata
import importlib.util
import json
import os
import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType
from unittest import mock

from fake_markitdown import FAKE_VERSION, install_fake
from skill_locator import skill_directory

SCRIPT = skill_directory("document-conversion") / "scripts" / "inspect-installation.py"

EXIT_USABLE = 0
EXIT_NO_CONVERTER = 1
EXIT_USAGE = 2

NO_CONVERTER_LINE = "No usable converter: install anydoc or MarkItDown."


def _markitdown_is_installed_here() -> bool:
    try:
        _ = importlib.metadata.version("markitdown")
    except importlib.metadata.PackageNotFoundError:
        return False
    return True


needs_no_real_markitdown = unittest.skipIf(
    _markitdown_is_installed_here(), "the real markitdown is installed in this interpreter"
)


class InspectInstallationTestCase(unittest.TestCase):
    bin_dir: Path
    site: Path
    root: Path

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.bin_dir = self.root / "bin"
        self.site = self.root / "site"
        self.bin_dir.mkdir()
        self.site.mkdir()
        self.npx_marker = self.root / "npx-was-run"

    def add_executable(self, name: str, body: str, shebang: str | None = None) -> Path:
        """Put a Python script on the fake PATH; `shebang` overrides the interpreter line."""
        path = self.bin_dir / name
        _ = path.write_text(f"#!{shebang or sys.executable}\n{body}", encoding="utf-8")
        path.chmod(0o755)
        return path

    def add_anydoc(self, *, stdout: str = "", stderr: str = "", status: int = 0) -> Path:
        body = f"import sys\nsys.stdout.write({stdout!r})\nsys.stderr.write({stderr!r})\nsys.exit({status})\n"
        return self.add_executable("anydoc", body)

    def add_npx(self) -> Path:
        """A stand-in npx that records any run, since the script must only locate it."""
        return self.add_executable("npx", f"open({str(self.npx_marker)!r}, 'w').close()\n")

    def add_distribution(self, name: str, version: str, entry_points: str | None = None) -> None:
        dist_info = self.site / f"{name.replace('-', '_')}-{version}.dist-info"
        dist_info.mkdir()
        _ = (dist_info / "METADATA").write_text(f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n")
        if entry_points is not None:
            _ = (dist_info / "entry_points.txt").write_text(entry_points)

    def run_script(self, *args: str) -> subprocess.CompletedProcess[str]:
        env = {"PATH": str(self.bin_dir), "HOME": str(self.root / "home"), "PYTHONPATH": str(self.site)}
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args], check=False, capture_output=True, text=True, env=env, cwd=self.root
        )

    def report(self) -> dict[str, object]:
        result = self.run_script("--json")
        self.assertEqual(result.returncode, EXIT_USABLE, result.stderr)
        return json.loads(result.stdout)  # type: ignore[no-any-return]


class ExitStatusTests(InspectInstallationTestCase):
    """The script exits 1 only when neither anydoc nor MarkItDown is usable."""

    @needs_no_real_markitdown
    def test_neither_converter_exits_one_and_reports_both_as_absent(self) -> None:
        result = self.run_script()
        self.assertEqual(result.returncode, EXIT_NO_CONVERTER, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertIn("anydoc: not usable\n  anydoc is not on PATH\n", result.stdout)
        self.assertIn("MarkItDown: not installed\n  import health: PackageNotFoundError", result.stdout)
        self.assertTrue(result.stdout.endswith(NO_CONVERTER_LINE + "\n"))

    def test_working_anydoc_alone_is_enough(self) -> None:
        _ = self.add_anydoc(stdout="1.2.3\n")
        result = self.run_script()
        self.assertEqual(result.returncode, EXIT_USABLE, result.stderr)
        self.assertIn("anydoc: 1.2.3\n", result.stdout)
        self.assertNotIn(NO_CONVERTER_LINE, result.stdout)

    def test_anydoc_that_starts_slowly_is_still_accepted(self) -> None:
        _ = self.add_executable("anydoc", "import time\ntime.sleep(0.5)\nprint('1.2.3')\n")
        result = self.run_script()
        self.assertEqual(result.returncode, EXIT_USABLE, result.stderr)
        self.assertIn("anydoc: 1.2.3\n", result.stdout)

    def test_importable_markitdown_alone_is_enough(self) -> None:
        _ = install_fake(self.site)
        result = self.run_script()
        self.assertEqual(result.returncode, EXIT_USABLE, result.stderr)
        self.assertIn(f"MarkItDown: {FAKE_VERSION}\n  import health: OK\n", result.stdout)
        self.assertIn("anydoc: not usable\n", result.stdout)

    def test_markitdown_that_fails_to_import_does_not_count_as_usable(self) -> None:
        _ = install_fake(self.site)
        _ = (self.site / "markitdown" / "__init__.py").write_text("raise ImportError('missing extra')\n")
        result = self.run_script()
        self.assertEqual(result.returncode, EXIT_NO_CONVERTER, result.stderr)
        self.assertIn("import health: ImportError: missing extra\n", result.stdout)

    def test_failing_anydoc_is_reported_with_its_stderr_and_does_not_count_as_usable(self) -> None:
        _ = self.add_anydoc(stderr="  needs a newer node\n", status=3)
        _ = install_fake(self.site)
        _ = (self.site / "markitdown" / "__init__.py").write_text("raise ImportError('x')\n")
        result = self.run_script()
        self.assertEqual(result.returncode, EXIT_NO_CONVERTER, result.stderr)
        self.assertIn("anydoc: not usable\n  needs a newer node\n", result.stdout)

    def test_anydoc_failing_silently_is_reported_by_its_exit_code(self) -> None:
        _ = self.add_anydoc(status=7)
        _ = install_fake(self.site)
        report = self.report()
        self.assertEqual(report["anydoc"]["error"], "exit 7")  # type: ignore[index]
        self.assertIsNone(report["anydoc"]["version"])  # type: ignore[index]

    def test_anydoc_that_cannot_be_launched_is_reported_rather_than_raised(self) -> None:
        _ = self.add_executable("anydoc", "", shebang="/nonexistent/interpreter")
        _ = install_fake(self.site)
        error = self.report()["anydoc"]["error"]  # type: ignore[index]
        self.assertRegex(error, r"^(FileNotFoundError|OSError|PermissionError): ")

    def test_unknown_option_is_a_usage_error(self) -> None:
        result = self.run_script("--frobnicate")
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("usage:", result.stderr)


class ReportTests(InspectInstallationTestCase):
    """The JSON report names versions, extras, plugins, and executables without running anything else."""

    def test_report_describes_both_converters(self) -> None:
        anydoc = self.add_anydoc(stdout="1.2.3\n")
        _ = install_fake(self.site)
        report = self.report()
        self.assertEqual(report["python"], platform.python_version())
        self.assertEqual(
            report["anydoc"],
            {"version": "1.2.3", "executable": str(anydoc), "npx_fallback": None, "error": None},
        )
        self.assertEqual(
            report["markitdown"],
            {"version": FAKE_VERSION, "import_error": None, "declared_extras": ["docx", "pdf"]},
        )

    def test_optional_distributions_are_listed_with_versions_or_null(self) -> None:
        _ = self.add_anydoc(stdout="1.0\n")
        self.add_distribution("openai", "1.5.0")
        optional = self.report()["optional_distributions"]
        self.assertEqual(optional["openai"], "1.5.0")  # type: ignore[index]
        self.assertIsNone(optional["markitdown-ocr"])  # type: ignore[index]

    def test_executables_on_the_path_are_located(self) -> None:
        anydoc = self.add_anydoc(stdout="1.0\n")
        npx = self.add_npx()
        executables = self.report()["executables"]
        self.assertEqual(executables["anydoc"], str(anydoc))  # type: ignore[index]
        self.assertEqual(executables["npx"], str(npx))  # type: ignore[index]
        self.assertIsNone(executables["ffmpeg"])  # type: ignore[index]

    def test_npx_fallback_is_named_when_anydoc_is_missing_but_never_run(self) -> None:
        _ = self.add_npx()
        _ = install_fake(self.site)
        result = self.run_script()
        self.assertEqual(result.returncode, EXIT_USABLE, result.stderr)
        self.assertIn(
            "anydoc is not on PATH\n  npx is available: `npx -y @firecrawl/anydoc` can stand in", result.stdout
        )
        self.assertFalse(self.npx_marker.exists(), "inspecting must not run npx, which could download a package")

    def test_plugins_are_listed_without_being_imported(self) -> None:
        marker = self.root / "plugin-imported"
        _ = (self.site / "fake_plugin_module.py").write_text(f"open({str(marker)!r}, 'w').close()\n")
        self.add_distribution("fake-plugin", "1.0", "[markitdown.plugin]\nzeta = fake_plugin_module:register\n")
        self.add_distribution("other-plugin", "2.0", "[markitdown.plugin]\nalpha = other_module:main\n")
        _ = self.add_anydoc(stdout="1.0\n")
        report = self.report()
        self.assertEqual(
            report["plugins"],
            [
                {"name": "alpha", "module": "other_module:main", "distribution": "other-plugin"},
                {"name": "zeta", "module": "fake_plugin_module:register", "distribution": "fake-plugin"},
            ],
        )
        self.assertFalse(marker.exists(), "listing plugins must not import them")

    def test_human_report_lists_plugins_and_extras(self) -> None:
        self.add_distribution("fake-plugin", "1.0", "[markitdown.plugin]\nzeta = fake_plugin_module:register\n")
        _ = install_fake(self.site)
        output = self.run_script().stdout
        self.assertIn("  declared extras: docx, pdf\n", output)
        self.assertIn("Discovered plugins (not loaded):\n  zeta: fake_plugin_module:register (fake-plugin)\n", output)

    @needs_no_real_markitdown
    @unittest.expectedFailure
    def test_json_output_stays_machine_readable_when_no_converter_is_usable(self) -> None:
        # Defect: the "No usable converter" sentence is printed to stdout after the JSON document.
        result = self.run_script("--json")
        self.assertEqual(result.returncode, EXIT_NO_CONVERTER)
        _ = json.loads(result.stdout)


class AnydocTimeoutTests(unittest.TestCase):
    """A hung `anydoc --version` is reported after the bounded wait, not waited on forever."""

    def test_hung_anydoc_is_reported_as_timed_out(self) -> None:
        spec = importlib.util.spec_from_file_location("inspect_installation_under_test", SCRIPT)
        assert spec is not None and spec.loader is not None
        module: ModuleType = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as directory:
            anydoc = Path(directory) / "anydoc"
            _ = anydoc.write_text(f"#!{sys.executable}\nimport time\ntime.sleep(30)\n", encoding="utf-8")
            anydoc.chmod(0o755)
            with (
                mock.patch.dict(os.environ, {"PATH": directory}),
                mock.patch.object(module, "ANYDOC_VERSION_TIMEOUT", 0.3),
            ):
                report = module.inspect_anydoc()
        self.assertEqual(report["error"], "timed out after 0.3s")
        self.assertIsNone(report["version"])


if __name__ == "__main__":
    unittest.main()
