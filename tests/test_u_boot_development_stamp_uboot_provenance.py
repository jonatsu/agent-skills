"""Behavioral tests for the u-boot-development skill's stamp-uboot-provenance.sh, run as the command agents call."""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from skill_locator import skill_directory

SCRIPT = skill_directory("u-boot-development") / "scripts" / "stamp-uboot-provenance.sh"

EXIT_CLEAN = 0
EXIT_FAILED = 1
EXIT_USAGE = 2

IDENTITY_TEXT = "board=example_defconfig\ntoolchain=example-gcc 1.0\n"
CONFIG_TEXT = "CONFIG_EXAMPLE=y\n"
FIRST_ARTIFACT = b"first artifact bytes"
SECOND_ARTIFACT = b"second artifact bytes"

TIMESTAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@unittest.skipUnless(
    sys.platform.startswith("linux") and all(shutil.which(tool) for tool in ("bash", "git", "sha256sum", "realpath")),
    "needs Linux with bash, git, and GNU coreutils (realpath -e, ln -T)",
)
class StampUbootProvenanceTests(unittest.TestCase):
    """The script writes one new evidence record, or fails with a status and no record."""

    root: Path

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.env = {
            "PATH": os.environ["PATH"],
            "HOME": str(self.root / "home"),
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_SYSTEM": os.devnull,
            "GIT_AUTHOR_NAME": "Fixture",
            "GIT_AUTHOR_EMAIL": "fixture@example.com",
            "GIT_COMMITTER_NAME": "Fixture",
            "GIT_COMMITTER_EMAIL": "fixture@example.com",
        }
        self.source = self.root / "source"
        self.build = self.root / "build"
        self.out = self.root / "out"
        for directory in (self.source, self.build, self.out):
            directory.mkdir()
        self.identity = self.write(self.root / "identity.txt", IDENTITY_TEXT)
        self.config = self.write(self.build / ".config", CONFIG_TEXT)
        self.first = self.write(self.build / "u-boot.bin", FIRST_ARTIFACT)
        self.second = self.write(self.build / "spl.bin", SECOND_ARTIFACT)
        self.record = self.out / "record.txt"
        self.git("init", "--quiet", str(self.source))
        _ = self.write(self.source / "tracked.txt", "tracked\n")
        self.git("-C", str(self.source), "add", "tracked.txt")
        self.git("-C", str(self.source), "commit", "--quiet", "-m", "initial")
        self.head = self.git("-C", str(self.source), "rev-parse", "HEAD").stdout.strip()

    @staticmethod
    def write(path: Path, content: str | bytes) -> Path:
        _ = path.write_bytes(content.encode() if isinstance(content, str) else content)
        return path

    def git(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["git", *args], check=True, capture_output=True, text=True, env=self.env)

    def stamp(self, *operands: str | Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(SCRIPT), *map(str, operands)],
            check=False,
            capture_output=True,
            text=True,
            env=self.env,
        )

    def stamp_defaults(self, **overrides: str | Path) -> subprocess.CompletedProcess[str]:
        """Run with the fixture's own paths, replacing any named operand."""
        operands = {
            "source": self.source,
            "build": self.build,
            "record": self.record,
            "identity": self.identity,
            "artifact": self.first,
        } | overrides
        return self.stamp(*operands.values())

    def record_lines(self) -> list[str]:
        return self.record.read_text(encoding="utf-8").splitlines()

    def assert_failed_without_record(self, result: subprocess.CompletedProcess[str], message: str) -> None:
        self.assertEqual(result.returncode, EXIT_FAILED, result.stdout)
        self.assertIn(f"error: {message}", result.stderr)
        self.assertEqual(sorted(path.name for path in self.out.iterdir()), [])

    def test_record_carries_identity_head_status_and_hashes_in_operand_order(self) -> None:
        result = self.stamp_defaults(artifact=self.first)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(result.stdout, f"wrote {self.record}\n")
        lines = self.record_lines()
        self.assertEqual(lines[0], "u-boot build evidence v1")
        self.assertRegex(lines[1], rf"^captured_at: {TIMESTAMP.pattern}$")
        self.assertEqual(
            lines[2:7],
            [
                f"source_root: {self.source}",
                f"build_dir: {self.build}",
                f"source_head_at_capture: {self.head}",
                "source_status_at_capture: ''",
                "caller_build_identity: $'board=example_defconfig\\ntoolchain=example-gcc 1.0'",
            ],
        )
        self.assertEqual(
            lines[7:],
            [
                "sha256 (identity, effective config, then required artifacts):",
                f"{sha256(IDENTITY_TEXT.encode())}  {self.identity}",
                f"{sha256(CONFIG_TEXT.encode())}  {self.config}",
                f"{sha256(FIRST_ARTIFACT)}  {self.first}",
            ],
        )

    def test_every_artifact_is_hashed_after_the_identity_and_config(self) -> None:
        result = self.stamp(self.source, self.build, self.record, self.identity, self.first, self.second)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(
            self.record_lines()[-2:],
            [f"{sha256(FIRST_ARTIFACT)}  {self.first}", f"{sha256(SECOND_ARTIFACT)}  {self.second}"],
        )

    def test_dirty_source_tree_is_recorded_in_the_status_line(self) -> None:
        _ = self.write(self.source / "new.txt", "untracked\n")
        _ = self.write(self.source / "tracked.txt", "changed\n")
        result = self.stamp_defaults()
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertIn("source_status_at_capture: $' M tracked.txt\\n?? new.txt'", self.record_lines())

    def test_paths_with_spaces_are_quoted_so_the_record_stays_one_line_each(self) -> None:
        spaced = self.write(self.build / "u boot.bin", b"spaced")
        result = self.stamp_defaults(artifact=spaced)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(self.record_lines()[-1], f"{sha256(b'spaced')}  {self.build}/u\\ boot.bin")

    def test_record_is_private_and_leaves_no_temporary_file(self) -> None:
        result = self.stamp_defaults()
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(stat.S_IMODE(self.record.stat().st_mode), 0o600)
        self.assertEqual(sorted(path.name for path in self.out.iterdir()), ["record.txt"])

    def test_fewer_than_five_operands_is_a_usage_error(self) -> None:
        result = self.stamp(self.source, self.build, self.record, self.identity)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("Usage: stamp-uboot-provenance.sh SOURCE_ROOT BUILD_DIR NEW_RECORD", result.stderr)
        self.assertFalse(self.record.exists())

    def test_no_operands_is_a_usage_error(self) -> None:
        self.assertEqual(self.stamp().returncode, EXIT_USAGE)

    def test_relative_path_is_refused(self) -> None:
        result = self.stamp_defaults(identity="identity.txt")
        self.assert_failed_without_record(result, "all paths must be absolute: identity.txt")

    def test_existing_record_is_never_replaced(self) -> None:
        _ = self.write(self.record, "earlier evidence\n")
        result = self.stamp_defaults()
        self.assertEqual(result.returncode, EXIT_FAILED)
        self.assertIn(f"error: output already exists: {self.record}", result.stderr)
        self.assertEqual(self.record.read_text(), "earlier evidence\n")

    def test_dangling_symlink_at_the_record_path_is_refused(self) -> None:
        self.record.symlink_to(self.root / "nowhere")
        result = self.stamp_defaults()
        self.assertEqual(result.returncode, EXIT_FAILED)
        self.assertIn("output already exists", result.stderr)
        self.assertFalse((self.root / "nowhere").exists())

    def test_missing_output_parent_is_refused(self) -> None:
        result = self.stamp_defaults(record=self.out / "absent" / "record.txt")
        self.assertEqual(result.returncode, EXIT_FAILED)
        self.assertIn("output parent does not exist", result.stderr)

    def test_source_that_is_not_a_git_tree_is_refused(self) -> None:
        plain = self.root / "plain"
        plain.mkdir()
        result = self.stamp_defaults(source=plain)
        self.assert_failed_without_record(result, f"not a Git source tree: {plain}")

    def test_source_below_the_git_root_is_refused(self) -> None:
        subdirectory = self.source / "sub"
        subdirectory.mkdir()
        result = self.stamp_defaults(source=subdirectory)
        self.assert_failed_without_record(result, f"source must be the Git root: {self.source}")

    def test_source_without_a_commit_is_refused(self) -> None:
        empty = self.root / "empty-repo"
        self.git("init", "--quiet", str(empty))
        result = self.stamp_defaults(source=empty)
        self.assert_failed_without_record(result, "cannot resolve source HEAD")

    def test_empty_build_identity_is_refused(self) -> None:
        result = self.stamp_defaults(identity=self.write(self.root / "empty-identity.txt", ""))
        self.assertEqual(result.returncode, EXIT_FAILED)
        self.assertIn("build identity must be a nonempty readable file", result.stderr)
        self.assertFalse(self.record.exists())

    def test_missing_build_identity_is_refused(self) -> None:
        result = self.stamp_defaults(identity=self.root / "absent.txt")
        self.assertEqual(result.returncode, EXIT_FAILED)
        self.assertIn("build identity must be a nonempty readable file", result.stderr)

    def test_missing_effective_config_is_refused(self) -> None:
        self.config.unlink()
        result = self.stamp_defaults()
        self.assert_failed_without_record(result, f"effective config must be a nonempty readable file: {self.config}")

    def test_empty_effective_config_is_refused(self) -> None:
        _ = self.write(self.config, "")
        result = self.stamp_defaults()
        self.assert_failed_without_record(result, f"effective config must be a nonempty readable file: {self.config}")

    def test_missing_artifact_is_refused_and_no_record_is_written(self) -> None:
        missing = self.build / "absent.bin"
        result = self.stamp(self.source, self.build, self.record, self.identity, self.first, missing)
        self.assert_failed_without_record(result, f"required input is not a readable regular file: {missing}")

    def test_directory_artifact_is_refused(self) -> None:
        result = self.stamp_defaults(artifact=self.build)
        self.assert_failed_without_record(result, f"required input is not a readable regular file: {self.build}")

    def test_missing_build_directory_is_refused(self) -> None:
        result = self.stamp_defaults(build=self.root / "no-build")
        self.assert_failed_without_record(result, f"cannot resolve build directory: {self.root / 'no-build'}")


if __name__ == "__main__":
    unittest.main()
