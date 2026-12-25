"""Behavioral tests for the mermaid-diagrams skill's check-mermaid.py, run as the command agents call."""

from __future__ import annotations

import json
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from skill_locator import skill_directory

SCRIPT = skill_directory("mermaid-diagrams") / "scripts" / "check-mermaid.py"

EXIT_CLEAN = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
MAX_MESSAGE_CHARS = 1000  # the cap on a reported message, before the truncation marker

# Stands in for mermaidx. A diagram containing BROKEN fails the way mermaidx reports a parse error on line 2 of the
# diagram. A mindmap whose child lines lost their indentation fails the way mermaidx reports a flattened mindmap.
FAKE_MERMAIDX_BODY = r"""
import sys
source = sys.stdin.read()
if "BROKEN" in source:
    sys.stderr.write(
        "Traceback (most recent call last):\n"
        "RuntimeError: Mermaid rendering failed: Error: Parse error on line 2:\n"
        "...A --> BROKEN\n"
        "---------^\n"
        "Expecting 'NODE_STRING', got 'EOF'\n"
    )
    sys.exit(1)
if source.startswith("mindmap") and "\n    Child" not in source:
    sys.stderr.write("RuntimeError: Mermaid rendering failed: Error: There can be only one root.\n")
    sys.exit(1)
sys.stdout.write("<svg/>")
"""

# Fails unless its standard output is /dev/null, so the script cannot be collecting the SVG it discards.
STDOUT_CHECKING_MERMAIDX_BODY = r"""
import os
import sys
sys.stdin.read()
if not os.path.samestat(os.fstat(1), os.stat(os.devnull)):
    sys.stderr.write("RuntimeError: Mermaid rendering failed: Error: stdout is not /dev/null\n")
    sys.exit(1)
sys.stdout.write("<svg/>")
"""

# Fails when the source it is given holds a carriage return.
CARRIAGE_RETURN_REJECTING_MERMAIDX_BODY = r"""
import sys
if "\r" in sys.stdin.read():
    sys.stderr.write("RuntimeError: Mermaid rendering failed: Error: carriage return\n")
    sys.exit(1)
"""

# The script refuses a file over 8 MiB; the tests write one just over it and one exactly at it.
MAX_FILE_BYTES = 8 * 1024 * 1024

BROKEN_WORD = "BROKEN"

# Line numbers matter here: the second fence opens on line 10, so its body starts on line 11.
BROKEN_MARKDOWN = f"""# Title

```mermaid
flowchart LR
  A --> B
```

Some prose.

~~~~mermaid
flowchart LR
  A --> {BROKEN_WORD}
~~~~

```python
print("not a diagram")
```
"""
CLEAN_MARKDOWN = BROKEN_MARKDOWN.replace(BROKEN_WORD, "C")

MINDMAP = "mindmap\n  root((Root))\n    Child A\n    Child B\n"


class CheckMermaidTestCase(unittest.TestCase):
    directory: Path
    fake: Path

    def setUp(self) -> None:
        self.directory = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.directory)
        self.fake = self.install_renderer("fake-mermaidx", FAKE_MERMAIDX_BODY)

    def install_renderer(self, name: str, body: str) -> Path:
        """Write an executable Python script `name` that stands in for mermaidx, and return its path."""
        renderer = self.directory / name
        _ = renderer.write_text(f"#!{sys.executable}{body}", encoding="utf-8")
        renderer.chmod(renderer.stat().st_mode | stat.S_IXUSR)
        return renderer

    def write(self, name: str, text: str) -> Path:
        path = self.directory / name
        _ = path.write_text(text, encoding="utf-8")
        return path

    def diagrams_found(self, markdown: str) -> list[tuple[int, str]]:
        """Return (first source line in the file, source sent to the renderer) for each diagram found."""
        log = self.directory / "sources.jsonl"
        log.unlink(missing_ok=True)
        recorder = self.directory / "recording-mermaidx"
        _ = recorder.write_text(f"#!{sys.executable}\nLOG = {str(log)!r}\n{RECORDING_MERMAIDX_BODY}", encoding="utf-8")
        recorder.chmod(recorder.stat().st_mode | stat.S_IXUSR)
        path = self.write("doc.md", markdown)
        result = self.run_check(str(path), mermaidx=str(recorder))
        sources = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []
        lines = [int(line.removeprefix(f"{path}:").split(":")[0]) for line in result.stdout.splitlines()]
        self.assertEqual(result.returncode, EXIT_FAILED if sources else EXIT_CLEAN, result.stderr)
        self.assertEqual(len(lines), len(sources), result.stdout)
        return list(zip(lines, sources, strict=True))

    def run_check(
        self,
        *arguments: str,
        mermaidx: str | None = None,
        script: Path = SCRIPT,
        cwd: Path | None = None,
    ) -> subprocess.CompletedProcess[str]:
        renderer = ["--mermaidx", mermaidx if mermaidx is not None else str(self.fake)]
        return subprocess.run(
            [sys.executable, "-I", str(script), *renderer, *arguments],
            capture_output=True,
            text=True,
            check=False,
            cwd=cwd,
        )


class ChecksDiagrams(CheckMermaidTestCase):
    def test_a_noisy_renderer_keeps_the_final_parse_error_and_its_file_line(self) -> None:
        renderer = self.install_renderer(
            "noisy-renderer",
            r"""
import sys
sys.stdin.read()
sys.stderr.write("irrelevant renderer output\n" * 10000)
sys.stderr.write("RuntimeError: Mermaid rendering failed: Error: Parse error on line 2:\n")
sys.stderr.write("Expecting 'NODE_STRING', got 'EOF'\n")
sys.exit(1)
""",
        )
        path = self.write("doc.md", "# Title\n\n```mermaid\nflowchart LR\n  A -->\n```\n")
        result = self.run_check(str(path), mermaidx=str(renderer))
        self.assertEqual(result.returncode, EXIT_FAILED, result.stderr)
        self.assertEqual(result.stdout, f"{path}:5: Parse error on line 2: Expecting 'NODE_STRING', got 'EOF'\n")

    def test_an_oversized_renderer_diagnostic_is_bounded(self) -> None:
        renderer = self.install_renderer(
            "verbose-renderer",
            r"""
import sys
sys.stdin.read()
sys.stderr.write("x" * (1024 * 1024) + "\n")
sys.exit(1)
""",
        )
        path = self.write("diagram.mmd", "flowchart LR\n  A -->\n")
        result = self.run_check(str(path), mermaidx=str(renderer))
        self.assertEqual(result.returncode, EXIT_FAILED, result.stderr)
        self.assertEqual(result.stdout, f"{path}:1: " + "x" * MAX_MESSAGE_CHARS + " (truncated)\n")

    @unittest.skipUnless(sys.platform == "linux", "the checker memory bound uses Linux RLIMIT_AS")
    def test_renderer_stderr_is_drained_with_bounded_memory(self) -> None:
        renderer = self.install_renderer(
            "noisy-renderer",
            r"""
import sys
sys.stdin.read()
chunk = b"x" * (64 * 1024)
for _ in range(2048):
    sys.stderr.buffer.write(chunk)
sys.stderr.buffer.write(b"\nRuntimeError: Mermaid rendering failed: Error: Parse error on line 2:\n")
sys.exit(1)
""",
        )
        checker = self.install_renderer(
            "memory-limited-checker",
            f"""
import resource
import runpy

limit = 96 * 1024 * 1024
resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
runpy.run_path({str(SCRIPT)!r}, run_name="__main__")
""",
        )
        path = self.write("diagram.mmd", "flowchart LR\n  A -->\n")
        result = self.run_check(str(path), script=checker, mermaidx=str(renderer))
        self.assertEqual(result.returncode, EXIT_FAILED, result.stderr)
        self.assertEqual(result.stdout, f"{path}:2: Parse error on line 2:\n", result.stderr)

    def test_a_broken_block_is_reported_at_its_file_line(self) -> None:
        path = self.write("doc.md", BROKEN_MARKDOWN)
        result = self.run_check(str(path))
        self.assertEqual(result.returncode, EXIT_FAILED, result.stderr)
        # The body starts on line 11, so Mermaid's line 2 of the diagram is file line 12.
        self.assertEqual(
            result.stdout,
            f"{path}:12: Parse error on line 2: Expecting 'NODE_STRING', got 'EOF'\n",
        )
        self.assertIn("2 diagram(s) checked, 1 failed", result.stderr)

    def test_clean_markdown_exits_zero_with_empty_stdout(self) -> None:
        path = self.write("ok.md", CLEAN_MARKDOWN)
        result = self.run_check(str(path))
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_a_mmd_file_is_one_diagram(self) -> None:
        path = self.write("flow.mmd", f"flowchart LR\n  A --> {BROKEN_WORD}\n")
        result = self.run_check(str(path))
        self.assertEqual(result.returncode, EXIT_FAILED)
        self.assertTrue(result.stdout.startswith(f"{path}:2: "), result.stdout)

    def test_a_file_without_diagrams_is_clean(self) -> None:
        path = self.write("plain.md", "# Nothing here\n")
        result = self.run_check(str(path))
        self.assertEqual(result.returncode, EXIT_CLEAN)
        self.assertIn("0 diagram(s) checked", result.stderr)


class DoesNotCollectTheRenderedSvg(CheckMermaidTestCase):
    def test_the_renderer_output_goes_to_dev_null(self) -> None:
        renderer = self.install_renderer("stdout-checking-mermaidx", STDOUT_CHECKING_MERMAIDX_BODY)
        path = self.write("doc.md", CLEAN_MARKDOWN)
        result = self.run_check(str(path), mermaidx=str(renderer))
        self.assertEqual((result.returncode, result.stdout), (EXIT_CLEAN, ""), result.stderr)

    def test_a_file_with_windows_line_endings_reaches_the_renderer_with_unix_ones(self) -> None:
        renderer = self.install_renderer("cr-rejecting-mermaidx", CARRIAGE_RETURN_REJECTING_MERMAIDX_BODY)
        path = self.directory / "flow.mmd"
        _ = path.write_bytes(b"flowchart LR\r\n  A --> B\r\n")
        result = self.run_check(str(path), mermaidx=str(renderer))
        self.assertEqual((result.returncode, result.stdout), (EXIT_CLEAN, ""), result.stderr)


class KeepsDiagramIndentation(CheckMermaidTestCase):
    """A fence hands the renderer its body with the fence's own indentation removed and any other kept.

    The tests read what the renderer received: a mindmap that arrives intact also renders clean when the checker
    skipped its fence, so the exit status alone cannot tell the two apart.
    """

    def test_an_unindented_fence_keeps_the_diagram_indentation(self) -> None:
        self.assertEqual(self.diagrams_found(f"```mermaid\n{MINDMAP}```\n"), [(2, MINDMAP)])

    def test_an_indented_fence_removes_only_its_own_indentation(self) -> None:
        indented = "".join(f"  {line}\n" for line in MINDMAP.splitlines())
        markdown = f"- A list item:\n\n  ```mermaid\n{indented}  ```\n"
        self.assertEqual(self.diagrams_found(markdown), [(4, MINDMAP)])

    def test_an_unclosed_fence_runs_to_the_end_of_the_file(self) -> None:
        path = self.write("open.md", f"# T\n\n```mermaid\nflowchart LR\n  A --> {BROKEN_WORD}\n")
        result = self.run_check(str(path))
        self.assertEqual(result.returncode, EXIT_FAILED)
        self.assertTrue(result.stdout.startswith(f"{path}:5: "), result.stdout)


# Stands in for mermaidx and records what the checker sends it. Every diagram "fails" on its line 1, so the checker
# prints one `path:line:` per diagram, and that line is the file line the diagram's source starts on.
RECORDING_MERMAIDX_BODY = r"""
import json
import sys

with open(LOG, "a", encoding="utf-8") as log:
    log.write(json.dumps(sys.stdin.read()) + "\n")
sys.stderr.write("RuntimeError: Mermaid rendering failed: Error: Parse error on line 1:\n")
sys.exit(1)
"""


class FindsFencedDiagrams(CheckMermaidTestCase):
    """Which fences in a Markdown file are diagrams, what source they hand to the renderer, and on which line."""

    def test_a_fence_in_a_blockquote_is_a_diagram_without_its_markers(self) -> None:
        markdown = "# T\n> Note:\n>\n> ```mermaid\n> flowchart LR\n>   A --> B\n> ```\n"
        self.assertEqual(self.diagrams_found(markdown), [(5, "flowchart LR\n  A --> B\n")])

    def test_a_fence_in_a_nested_blockquote_is_a_diagram_without_its_markers(self) -> None:
        markdown = "Intro\n> > ```mermaid\n> > flowchart LR\n> >   A --> B\n> > ```\n"
        self.assertEqual(self.diagrams_found(markdown), [(3, "flowchart LR\n  A --> B\n")])

    def test_the_end_of_a_blockquote_ends_the_fence_inside_it(self) -> None:
        markdown = "> ```mermaid\n> flowchart LR\nUnquoted paragraph.\n\n```mermaid\nflowchart TD\n```\n"
        self.assertEqual(
            self.diagrams_found(markdown),
            [(2, "flowchart LR\n"), (6, "flowchart TD\n")],
        )

    def test_a_fence_quoted_inside_a_longer_fence_is_not_a_diagram(self) -> None:
        lines = [
            "````markdown",  # 1: a four-backtick fence, so the three-backtick lines below do not close it
            "```mermaid",  # 2
            "flowchart LR",  # 3
            "```",  # 4
            "````",  # 5
            "",  # 6
            "```mermaid",  # 7
            "flowchart TD",  # 8
            "```",  # 9
        ]
        self.assertEqual(self.diagrams_found("\n".join(lines) + "\n"), [(8, "flowchart TD\n")])

    def test_only_the_mermaid_language_word_makes_a_fence_a_diagram(self) -> None:
        lines = [
            "```mermaid-example",  # 1
            "flowchart LR",  # 2
            "```",  # 3
            "",  # 4
            "```mermaidjs",  # 5
            "flowchart LR",  # 6
            "```",  # 7
            "",  # 8
            "```mermaid title",  # 9: extra info words after the language word do not matter
            "flowchart TD",  # 10
            "```",  # 11
        ]
        self.assertEqual(self.diagrams_found("\n".join(lines) + "\n"), [(10, "flowchart TD\n")])

    def test_a_line_starting_with_a_marker_outside_a_blockquote_keeps_its_text(self) -> None:
        markdown = "```mermaid\nflowchart LR\n> not a quote\n```\n"
        self.assertEqual(self.diagrams_found(markdown), [(2, "flowchart LR\n> not a quote\n")])


class FindsFencedDiagramsInListItems(CheckMermaidTestCase):
    """A fence inside a list item is a diagram when it sits at the item's content column, however wide the marker.

    CommonMark (https://spec.commonmark.org/0.31.2/#list-items) puts that column after the marker and the one to four
    spaces that follow it; five or more spaces, or nothing, put it one column after the marker.
    """

    DIAGRAM = "flowchart LR\n  A --> B\n"

    def fence_in_item(self, first_line: str, indent: int) -> str:
        """An item whose first line is `first_line`, then a blank line and a mermaid fence indented by `indent`."""
        pad = " " * indent
        return f"{first_line}\n\n{pad}```mermaid\n{pad}flowchart LR\n{pad}  A --> B\n{pad}```\n"

    def test_a_fence_at_the_content_column_of_each_marker_is_a_diagram(self) -> None:
        cases = {
            "- Text": 2,
            "* Text": 2,
            "+ Text": 2,
            "1. Text": 3,
            "9) Text": 3,
            "10. Text": 4,
            "123456789. Text": 11,
            "-   Text": 4,
            "10.  Text": 5,
            "-     code in the item": 2,
            "  - Text": 4,
            "   10. Text": 7,
        }
        for first_line, indent in cases.items():
            with self.subTest(first_line):
                found = self.diagrams_found(self.fence_in_item(first_line, indent))
                self.assertEqual(found, [(4, self.DIAGRAM)])

    def test_a_fence_in_a_nested_list_item_follows_both_content_columns(self) -> None:
        markdown = "- Outer\n\n  10. Inner\n\n      ```mermaid\n      flowchart LR\n        A --> B\n      ```\n"
        self.assertEqual(self.diagrams_found(markdown), [(6, self.DIAGRAM)])

    def test_a_fence_in_a_list_item_in_a_blockquote_is_a_diagram(self) -> None:
        markdown = "> 10. Text\n>\n>     ```mermaid\n>     flowchart LR\n>       A --> B\n>     ```\n"
        self.assertEqual(self.diagrams_found(markdown), [(4, self.DIAGRAM)])

    def test_a_fence_indented_past_the_content_column_keeps_the_extra_indentation_out_of_the_fence(self) -> None:
        markdown = "- Text\n\n   ```mermaid\n   flowchart LR\n     A --> B\n   ```\n"
        self.assertEqual(self.diagrams_found(markdown), [(4, self.DIAGRAM)])

    def test_a_less_indented_line_ends_the_item_and_the_fence_inside_it(self) -> None:
        markdown = "10. Text\n\n    ```mermaid\n    flowchart LR\nplain text\n\n```mermaid\nflowchart TD\n```\n"
        self.assertEqual(self.diagrams_found(markdown), [(4, "flowchart LR\n"), (8, "flowchart TD\n")])

    def test_a_fence_indented_four_spaces_outside_any_list_is_code_not_a_diagram(self) -> None:
        markdown = "Text\n\n    ```mermaid\n    flowchart LR\n    ```\n"
        self.assertEqual(self.diagrams_found(markdown), [])

    def test_a_fence_indented_four_spaces_after_a_thematic_break_is_code_not_a_diagram(self) -> None:
        markdown = "* * *\n\n    ```mermaid\n    flowchart LR\n    ```\n"
        self.assertEqual(self.diagrams_found(markdown), [])

    def test_a_number_other_than_one_cannot_start_a_list_inside_a_paragraph(self) -> None:
        # `10. not a list` continues the paragraph, so the indented line after it continues it too.
        markdown = "Paragraph\n10. not a list\n    ```mermaid\n    flowchart LR\n    ```\n"
        self.assertEqual(self.diagrams_found(markdown), [])

    def test_a_number_other_than_one_cannot_start_a_nested_list_inside_a_paragraph_either(self) -> None:
        markdown = "- Outer\n  10. not an item\n      ```mermaid\n      flowchart LR\n      ```\n"
        self.assertEqual(self.diagrams_found(markdown), [])

    def test_an_empty_item_followed_by_a_blank_line_ends_so_an_indented_fence_after_it_is_code(self) -> None:
        markdown = "-\n\n    ```mermaid\n    flowchart LR\n    ```\n"
        self.assertEqual(self.diagrams_found(markdown), [])

    def test_a_lazy_continuation_line_keeps_the_item_open(self) -> None:
        markdown = "10. Text\ncontinued lazily\n\n    ```mermaid\n    flowchart LR\n      A --> B\n    ```\n"
        self.assertEqual(self.diagrams_found(markdown), [(5, self.DIAGRAM)])


class SkipsFencesInHtmlComments(CheckMermaidTestCase):
    """A fence inside an HTML comment block is hidden from readers, so it is not a diagram to check.

    A comment block starts with `<!--` at the start of a line, up to three spaces in, and ends on the first line that
    holds `-->`, which may be the same line (https://spec.commonmark.org/0.31.2/#html-blocks, start condition 2).
    """

    def test_a_fence_inside_a_multi_line_comment_is_not_a_diagram(self) -> None:
        markdown = "<!--\n```mermaid\nflowchart LR\n```\n-->\n"
        self.assertEqual(self.diagrams_found(markdown), [])

    def test_a_fence_after_the_comment_ends_is_a_diagram(self) -> None:
        markdown = "<!-- old\n```mermaid\nflowchart LR\n```\n-->\n\n```mermaid\nflowchart TD\n```\n"
        self.assertEqual(self.diagrams_found(markdown), [(8, "flowchart TD\n")])

    def test_a_comment_that_closes_on_its_opening_line_hides_nothing(self) -> None:
        markdown = "<!-- note -->\n```mermaid\nflowchart LR\n```\n"
        self.assertEqual(self.diagrams_found(markdown), [(3, "flowchart LR\n")])

    def test_text_after_the_closing_marker_ends_the_comment_on_that_line(self) -> None:
        markdown = "<!--\nhidden --> text\n```mermaid\nflowchart LR\n```\n"
        self.assertEqual(self.diagrams_found(markdown), [(4, "flowchart LR\n")])

    def test_an_unclosed_comment_hides_every_fence_to_the_end_of_the_file(self) -> None:
        markdown = "<!--\n```mermaid\nflowchart LR\n```\n"
        self.assertEqual(self.diagrams_found(markdown), [])

    def test_a_comment_indented_three_spaces_still_hides_a_fence(self) -> None:
        markdown = "   <!--\n```mermaid\nflowchart LR\n```\n-->\n"
        self.assertEqual(self.diagrams_found(markdown), [])

    def test_a_comment_indented_four_spaces_is_code_and_hides_nothing(self) -> None:
        markdown = "Text\n\n    <!--\n\n```mermaid\nflowchart LR\n```\n"
        self.assertEqual(self.diagrams_found(markdown), [(6, "flowchart LR\n")])

    def test_a_comment_inside_a_list_item_or_blockquote_hides_the_fence_in_it(self) -> None:
        for markdown in (
            "- Text\n\n  <!--\n  ```mermaid\n  flowchart LR\n  ```\n  -->\n",
            "> <!--\n> ```mermaid\n> flowchart LR\n> ```\n> -->\n",
        ):
            with self.subTest(markdown):
                self.assertEqual(self.diagrams_found(markdown), [])

    def test_leaving_the_container_ends_the_comment(self) -> None:
        markdown = "> <!--\n```mermaid\nflowchart LR\n```\n"
        self.assertEqual(self.diagrams_found(markdown), [(3, "flowchart LR\n")])

    def test_a_comment_marker_inside_another_code_block_is_plain_text(self) -> None:
        markdown = "```text\n<!--\n```\n\n```mermaid\nflowchart LR\n```\n"
        self.assertEqual(self.diagrams_found(markdown), [(6, "flowchart LR\n")])

    def test_a_comment_marker_inside_a_diagram_does_not_hide_the_next_fence(self) -> None:
        markdown = "```mermaid\nflowchart LR\n<!--\n```\n\n```mermaid\nflowchart TD\n```\n"
        self.assertEqual(self.diagrams_found(markdown), [(2, "flowchart LR\n<!--\n"), (7, "flowchart TD\n")])

    def test_a_comment_that_starts_mid_line_does_not_hide_a_fence(self) -> None:
        # The fence line interrupts the paragraph that holds the inline comment, so the fence is live.
        markdown = "Text <!--\n```mermaid\nflowchart LR\n```\n"
        self.assertEqual(self.diagrams_found(markdown), [(3, "flowchart LR\n")])


class RejectsBadInvocations(CheckMermaidTestCase):
    def test_missing_renderer_exits_two_and_names_the_install(self) -> None:
        path = self.write("doc.md", BROKEN_MARKDOWN)
        result = self.run_check(str(path), mermaidx="no-such-mermaidx")
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertTrue(result.stderr.startswith("check-mermaid: error: mermaidx not found"))
        self.assertIn("pipx install mermaidx", result.stderr)

    def test_missing_file_exits_two(self) -> None:
        result = self.run_check(str(self.directory / "absent.md"))
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("cannot read", result.stderr)

    def test_a_file_over_the_size_limit_exits_two_and_names_it_whatever_its_kind(self) -> None:
        for name in ("big.md", "big.mmd"):
            with self.subTest(name):
                path = self.directory / name
                _ = path.write_bytes(b"x" * (MAX_FILE_BYTES + 1))
                result = self.run_check(str(path))
                self.assertEqual(result.returncode, EXIT_USAGE, result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertIn(f"cannot read {path}: the file is larger than 8 MiB", result.stderr)

    def test_a_file_exactly_at_the_size_limit_is_read(self) -> None:
        path = self.directory / "limit.md"
        _ = path.write_bytes(b"x" * MAX_FILE_BYTES)
        result = self.run_check(str(path))
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)

    def test_a_renderer_that_cannot_be_started_exits_two_without_a_traceback(self) -> None:
        renderer = self.directory / "broken-mermaidx"
        _ = renderer.write_text("#!/nonexistent/interpreter\n", encoding="utf-8")
        renderer.chmod(renderer.stat().st_mode | stat.S_IXUSR)
        path = self.write("doc.md", CLEAN_MARKDOWN)
        result = self.run_check(str(path), mermaidx=str(renderer))
        self.assertEqual(result.returncode, EXIT_USAGE, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertIn(f"check-mermaid: error: cannot run {renderer}", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_no_files_is_a_usage_error(self) -> None:
        result = self.run_check()
        self.assertEqual(result.returncode, EXIT_USAGE)


class RunsStandalone(CheckMermaidTestCase):
    def test_a_copy_outside_the_repository_works(self) -> None:
        copy = self.directory / "check-mermaid.py"
        _ = shutil.copy(SCRIPT, copy)
        path = self.write("doc.md", BROKEN_MARKDOWN)
        result = self.run_check(str(path), script=copy, cwd=self.directory)
        self.assertEqual(result.returncode, EXIT_FAILED, result.stderr)


@unittest.skipUnless(shutil.which("mermaidx"), "mermaidx is not installed")
class RendersWithRealMermaidx(CheckMermaidTestCase):
    def test_real_parse_error_is_located(self) -> None:
        lines = [
            "# T",  # 1
            "",  # 2
            "```mermaid",  # 3
            "flowchart LR",  # 4: diagram line 1
            "  A -->",  # 5: diagram line 2
            "  B -->> C[[",  # 6: diagram line 3, where Mermaid fails
            "```",
        ]
        path = self.write("doc.md", "\n".join(lines) + "\n")
        result = self.run_check(str(path), mermaidx="mermaidx")
        self.assertEqual(result.returncode, EXIT_FAILED, result.stderr)
        self.assertTrue(result.stdout.startswith(f"{path}:6: Parse error on line 3"), result.stdout)

    def test_real_valid_diagram_renders(self) -> None:
        path = self.write("ok.md", "```mermaid\nsequenceDiagram\n  Alice->>Bob: hi\n```\n")
        result = self.run_check(str(path), mermaidx="mermaidx")
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)

    def test_real_mindmap_in_markdown_renders(self) -> None:
        path = self.write("mind.md", f"```mermaid\n{MINDMAP}```\n")
        result = self.run_check(str(path), mermaidx="mermaidx")
        self.assertEqual((result.returncode, result.stdout), (EXIT_CLEAN, ""), result.stderr)


if __name__ == "__main__":
    unittest.main()
