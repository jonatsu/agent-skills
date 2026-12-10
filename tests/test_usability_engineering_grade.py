"""Check the usability evaluation grader's command-line contract."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from skill_locator import skill_directory

GRADER = skill_directory("usability-engineering") / "evals" / "grade.py"


class UsabilityGraderTest(unittest.TestCase):
    def grade(self, case: str, report: str) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "usability-review.md").write_text(report, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(GRADER), case, directory],
                capture_output=True,
                text=True,
                check=False,
                timeout=10,
            )

    def test_canonical_case_id_runs_the_word_count(self) -> None:
        for count, expected in ((400, "PASS"), (401, "FAIL")):
            with self.subTest(count=count):
                result = self.grade("u3-proportionate", "word " * count)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"P2 {expected}", result.stdout)

    def test_short_case_id_still_works(self) -> None:
        result = self.grade("u3", "Short report.")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("P2 PASS", result.stdout)

    def test_unknown_case_is_a_usage_error(self) -> None:
        result = self.grade("u30", "Short report.")
        self.assertEqual(result.returncode, 2)
        self.assertIn("u30", result.stderr)

    def test_score_and_timing_claims_go_to_a_reader(self) -> None:
        examples = (
            ("u1", "Overall usability score: 9/10.", "M3"),
            ("u1", "The review gives no overall score.", "M3"),
            ("u4", "The spec shows a timeout of 3 seconds.", "W3"),
        )
        for case, report, outcome in examples:
            with self.subTest(report=report):
                result = self.grade(case, report)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"{outcome} MANUAL", result.stdout)
                self.assertNotIn(f"{outcome} FAIL", result.stdout)
