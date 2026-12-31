"""Behavioral tests for the session-retrospective skill's extract-transcript.py, run as the command agents call."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from skill_locator import skill_directory

SCRIPT = skill_directory("session-retrospective") / "scripts" / "extract-transcript.py"

EXIT_CLEAN = 0
EXIT_NO_FILE = 1
EXIT_USAGE = 2


def user(content: object, timestamp: str = "2026-01-01T10:00:00Z", **flags: bool) -> dict[str, object]:
    return {"type": "user", "timestamp": timestamp, "message": {"content": content}, **flags}


def assistant(*blocks: dict[str, object]) -> dict[str, object]:
    return {"type": "assistant", "message": {"content": list(blocks)}}


def text(value: str) -> dict[str, object]:
    return {"type": "text", "text": value}


def tool_result(value: object) -> dict[str, object]:
    return {"type": "tool_result", "tool_use_id": "t1", "content": value}


class ExtractTranscriptTests(unittest.TestCase):
    directory: Path

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)

    def run_script(self, *args: str | Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            check=False,
            capture_output=True,
            text=True,
        )

    def extract(self, *lines: object) -> subprocess.CompletedProcess[str]:
        """Write the records, one JSON document per line (a string is written as is), and extract them."""
        path = self.directory / "transcript.jsonl"
        _ = path.write_text("\n".join(line if isinstance(line, str) else json.dumps(line) for line in lines) + "\n")
        return self.run_script(path)

    def test_no_argument_is_a_usage_error(self) -> None:
        result = self.run_script()
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("usage: python3 extract-transcript.py <transcript.jsonl>", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_extra_argument_is_a_usage_error(self) -> None:
        path = self.directory / "transcript.jsonl"
        _ = path.write_text("")
        result = self.run_script(path, path)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("usage:", result.stderr)

    def test_missing_file_exits_one_and_names_it(self) -> None:
        missing = self.directory / "absent.jsonl"
        result = self.run_script(missing)
        self.assertEqual(result.returncode, EXIT_NO_FILE)
        self.assertIn(f"no such file: {missing}", result.stderr)

    def test_directory_is_not_a_transcript(self) -> None:
        result = self.run_script(self.directory)
        self.assertEqual(result.returncode, EXIT_NO_FILE)
        self.assertIn("no such file", result.stderr)

    def test_empty_transcript_exits_zero_with_no_output(self) -> None:
        result = self.extract()
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_user_turn_is_printed_with_the_assistant_text_before_it(self) -> None:
        result = self.extract(
            assistant(text("I will fix the parser.")),
            user("Please also add a test.", timestamp="2026-01-01T10:05:00Z"),
        )
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(
            result.stdout,
            "=== USER 2026-01-01T10:05:00Z\n"
            "[assistant before] ...I will fix the parser.\n"
            "[user] Please also add a test.\n"
            "\n",
        )

    def test_first_user_turn_has_no_assistant_context(self) -> None:
        result = self.extract(user([text("Start here.")]))
        self.assertEqual(result.stdout, "=== USER 2026-01-01T10:00:00Z\n[user] Start here.\n\n")

    def test_only_the_latest_assistant_text_is_kept_and_a_tool_only_turn_does_not_erase_it(self) -> None:
        result = self.extract(
            assistant(text("older reply")),
            assistant(text("newer reply")),
            assistant({"type": "tool_use", "id": "t1", "name": "Bash", "input": {}}),
            user("next"),
        )
        self.assertIn("[assistant before] ...newer reply\n", result.stdout)
        self.assertNotIn("older reply", result.stdout)

    def test_assistant_context_is_cut_to_its_last_600_characters(self) -> None:
        result = self.extract(assistant(text("A" * 100 + "B" * 600)), user("go"))
        self.assertIn(f"[assistant before] ...{'B' * 600}\n", result.stdout)
        self.assertNotIn("A", result.stdout)

    def test_user_text_is_cut_to_4000_characters(self) -> None:
        result = self.extract(user("x" * 4000 + "TAIL"))
        self.assertIn(f"[user] {'x' * 4000}\n", result.stdout)
        self.assertNotIn("TAIL", result.stdout)

    def test_meta_and_compaction_turns_are_dropped(self) -> None:
        result = self.extract(
            user("injected skill text", isMeta=True),
            user("This session is being continued from a summary", isCompactSummary=True),
            user("what a person typed"),
        )
        self.assertEqual(result.stdout.count("=== USER"), 1)
        self.assertIn("what a person typed", result.stdout)
        self.assertNotIn("injected", result.stdout)
        self.assertNotIn("summary", result.stdout)

    def test_local_command_and_clear_turns_are_dropped(self) -> None:
        result = self.extract(
            user("<local-command-stdout>ok</local-command-stdout>"),
            user("<command-name>/clear</command-name>"),
            user("   "),
        )
        self.assertEqual(result.stdout, "")

    def test_tool_output_without_a_denial_marker_is_dropped(self) -> None:
        result = self.extract(user([tool_result("ls output: file.txt")]))
        self.assertEqual(result.stdout, "")

    def test_denied_tool_call_is_printed_and_not_treated_as_a_user_turn(self) -> None:
        result = self.extract(
            assistant(text("running it")),
            user([tool_result("The user doesn't want to proceed: permission to use Bash was denied")]),
        )
        self.assertEqual(
            result.stdout,
            "--- DENIED 2026-01-01T10:00:00Z\nThe user doesn't want to proceed: permission to use Bash was denied\n\n",
        )

    def test_each_denial_marker_is_recognized(self) -> None:
        for marker in ("denied", "blocked by", "BLOCKED", "permission to use"):
            with self.subTest(marker):
                result = self.extract(user([tool_result(f"call failed: {marker} here")]))
                self.assertIn("--- DENIED", result.stdout)

    def test_denial_in_a_text_block_result_is_found_and_cut_to_400_characters(self) -> None:
        result = self.extract(user([tool_result([text("blocked by hook " + "y" * 500)])]))
        self.assertIn(f"blocked by hook {'y' * 384}\n", result.stdout)
        self.assertNotIn("y" * 385, result.stdout)

    def test_malformed_lines_are_skipped_and_the_rest_is_extracted(self) -> None:
        result = self.extract("{not json", "", user("still here"))
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertIn("[user] still here", result.stdout)

    def test_turns_come_out_in_transcript_order(self) -> None:
        result = self.extract(
            user("first", timestamp="t1"),
            user([tool_result("denied")], timestamp="t2"),
            user("third", timestamp="t3"),
        )
        positions = [result.stdout.index(marker) for marker in ("USER t1", "DENIED t2", "USER t3")]
        self.assertEqual(positions, sorted(positions))


if __name__ == "__main__":
    unittest.main()
