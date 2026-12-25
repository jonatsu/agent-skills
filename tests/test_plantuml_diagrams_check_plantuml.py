"""Behavioral tests for the plantuml-diagrams skill's check-plantuml.py, run as the command agents call.

The script renders through `--plantuml`, which these tests point at `fake_plantuml.py`, or through a fake `podman` or
`docker` that `fake_container_engine.py` backs, so no test starts a container or a real PlantUML.
"""

from __future__ import annotations

import json
import os
import shlex
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from skill_locator import skill_directory

SCRIPT = skill_directory("plantuml-diagrams") / "scripts" / "check-plantuml.py"
TESTS_DIRECTORY = Path(__file__).resolve().parent
FAKE_PLANTUML = TESTS_DIRECTORY / "fake_plantuml.py"
FAKE_ENGINE = TESTS_DIRECTORY / "fake_container_engine.py"
FAKE_COMMAND = shlex.join([sys.executable, str(FAKE_PLANTUML)])
IMAGE = "example.com/plantuml@sha256:" + "a" * 64
DEFAULT_IMAGE = "localhost/plantuml-diagrams:1.2026.10-1"
SKILL_DIRECTORY = SCRIPT.resolve().parent.parent


def build_command(engine: str) -> str:
    """The command the script prints for building the bundled image with `engine`."""
    return shlex.join(
        [
            engine,
            "build",
            "-t",
            DEFAULT_IMAGE,
            "-f",
            str(SKILL_DIRECTORY / "container" / "Dockerfile"),
            str(SKILL_DIRECTORY / "container"),
        ]
    )


EXIT_IN_SYNC = 0
EXIT_DIAGRAM_PROBLEM = 1
EXIT_USAGE = 2

SIMPLE_SOURCE = "@startuml\nA -> B\n@enduml\n"
SIMPLE_SVG = "<svg>\n@startuml\nA -> B\n@enduml\n</svg>\n"
CHANGED_SOURCE = "@startuml\nA -> C\n@enduml\n"
CHANGED_SVG = "<svg>\n@startuml\nA -> C\n@enduml\n</svg>\n"
INCLUDING_SOURCE = "@startuml\n!include part.iuml\nA -> B\n@enduml\n"
INCLUDED_FIRST = "skinparam monochrome true\n"
INCLUDED_SECOND = "skinparam monochrome false\n"
INCLUDING_SVG_FIRST = "<svg>\n@startuml\nskinparam monochrome true\nA -> B\n@enduml\n</svg>\n"
BROKEN_SOURCE = "@startuml\nSYNTAX_ERROR\n@enduml\n"
CRASHING_SOURCE = "@startuml\nRENDERER_CRASH\n@enduml\n"
FAILING_SOURCE = "@startuml\nFAIL_AFTER_OUTPUT\n@enduml\n"
FAILING_SVG = "<svg>\n@startuml\nFAIL_AFTER_OUTPUT\n@enduml\n</svg>\n"
NEWPAGE_SOURCE = "@startuml\nA -> B\nNEWPAGE\nB -> C\n@enduml\n"
NEWPAGE_SVG = "<svg>\n@startuml\nA -> B\nNEWPAGE\nB -> C\n@enduml\n</svg>\n"
NAMED_SOURCE = "@startuml other\nA -> B\n@enduml\n"
NAMED_MESSAGE = "remove the name after the start line, so the SVG takes the file's name"
NAMING_B_SOURCE = "@startuml b\nA -> B\n@enduml\n"
NAMING_A_SOURCE = "@startuml a\nB -> C\n@enduml\n"
COMMENTED_START_SOURCE = "@startuml ' sequence of the update\nA -> B\n@enduml\n"
COMMENTED_START_SVG = "<svg>\n@startuml ' sequence of the update\nA -> B\n@enduml\n</svg>\n"
MIXED_CASE_NAMED_SOURCE = "@StartUML name\nA -> B\n@enduml\n"
MINDMAP_NAMED_SOURCE = "@startmindmap name\n* root\n@endmindmap\n"
NAMED_AFTER_COMMENT_SOURCE = "\n' about this diagram\n@startuml name\nA -> B\n@enduml\n"
SHARED_STYLE_SOURCE = "@startuml\n!include ../styles/common.iuml\nA -> B\n@enduml\n"
SHARED_STYLE_FIRST = "skinparam shadowing false\n"
SHARED_STYLE_SECOND = "skinparam shadowing true\n"
SHARED_STYLE_SVG_FIRST = "<svg>\n@startuml\nskinparam shadowing false\nA -> B\n@enduml\n</svg>\n"


class CheckPlantumlTestCase(unittest.TestCase):
    root: Path

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="check-plantuml-test-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()

    def write(self, relative: str, content: str) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        _ = path.write_text(content, encoding="utf-8")
        return path

    def run_script(
        self,
        *args: str | Path,
        env: dict[str, str] | None = None,
        local: bool = True,
        cwd: Path | None = None,
    ) -> subprocess.CompletedProcess[str]:
        """Run the script from `cwd`, default the fixture root, rendering through the fake PlantUML unless `local` is false."""
        command = [sys.executable, str(SCRIPT), *map(str, args)]
        if local:
            command += ["--plantuml", FAKE_COMMAND]
        environment = env if env is not None else {k: v for k, v in os.environ.items() if k != "PLANTUML_IMAGE"}
        return subprocess.run(
            command, check=False, capture_output=True, text=True, env=environment, cwd=cwd or self.root, timeout=60
        )


class CheckReportTests(CheckPlantumlTestCase):
    """`check` prints one line per missing, stale, or broken diagram and exits 1; an in-sync tree exits 0 silently."""

    def test_in_sync_folder_exits_zero_and_prints_nothing(self) -> None:
        _ = self.write("a.puml", SIMPLE_SOURCE)
        _ = self.write("a.svg", SIMPLE_SVG)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_missing_svg_is_reported_as_missing(self) -> None:
        _ = self.write("a.puml", SIMPLE_SOURCE)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(result.stdout, f"missing: {self.root / 'a.svg'}\n")

    def test_svg_older_than_a_changed_source_is_reported_as_stale(self) -> None:
        source = self.write("a.puml", SIMPLE_SOURCE)
        _ = self.write("a.svg", SIMPLE_SVG)
        self.assertEqual(self.run_script("check", self.root).returncode, EXIT_IN_SYNC)
        _ = source.write_text(CHANGED_SOURCE, encoding="utf-8")
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(result.stdout, f"stale: {self.root / 'a.svg'}\n")

    def test_hand_edited_svg_with_unchanged_source_is_reported_as_stale(self) -> None:
        _ = self.write("a.puml", SIMPLE_SOURCE)
        _ = self.write("a.svg", SIMPLE_SVG + "\n")
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(result.stdout, f"stale: {self.root / 'a.svg'}\n")

    def test_changed_included_file_makes_the_includer_stale(self) -> None:
        _ = self.write("main.puml", INCLUDING_SOURCE)
        included = self.write("part.iuml", INCLUDED_FIRST)
        _ = self.write("main.svg", INCLUDING_SVG_FIRST)
        self.assertEqual(self.run_script("check", self.root).returncode, EXIT_IN_SYNC)
        _ = included.write_text(INCLUDED_SECOND, encoding="utf-8")
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(result.stdout, f"stale: {self.root / 'main.svg'}\n")

    def test_source_that_does_not_render_is_broken_and_its_sibling_is_still_checked(self) -> None:
        bad = self.write("bad.puml", BROKEN_SOURCE)
        _ = self.write("good.puml", SIMPLE_SOURCE)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(
            result.stdout,
            f"broken: {bad} does not render to bad.svg\nmissing: {self.root / 'good.svg'}\n",
        )

    def test_only_source_with_a_syntax_error_is_broken_not_a_usage_error(self) -> None:
        bad = self.write("bad.puml", BROKEN_SOURCE)
        _ = self.write("bad.svg", SIMPLE_SVG)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(result.stdout, f"broken: {bad} does not render to bad.svg\n")

    def test_sources_in_nested_folders_are_found_and_checked(self) -> None:
        _ = self.write("top.puml", SIMPLE_SOURCE)
        _ = self.write("top.svg", SIMPLE_SVG)
        _ = self.write("one/two/deep.puml", SIMPLE_SOURCE)
        _ = self.write("one/other.puml", SIMPLE_SOURCE)
        _ = self.write("one/other.svg", SIMPLE_SVG)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(result.stdout, f"missing: {self.root / 'one' / 'two' / 'deep.svg'}\n")


class ExtraOutputTests(CheckPlantumlTestCase):
    """An output file that belongs to no source is a problem, because the committed SVGs would not match the source."""

    def test_newpage_output_is_reported_as_extra(self) -> None:
        _ = self.write("paged.puml", NEWPAGE_SOURCE)
        _ = self.write("paged.svg", NEWPAGE_SVG)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(len(result.stdout.splitlines()), 1, result.stdout)
        self.assertTrue(result.stdout.startswith(f"extra: {self.root / 'paged_001.svg'} "), result.stdout)

    def test_named_diagram_is_reported_with_its_line_and_not_rendered(self) -> None:
        named = self.write("named.puml", NAMED_SOURCE)
        result = self.run_script("render", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [f"named: {named}:1: {NAMED_MESSAGE}"])
        self.assertEqual(sorted(path.name for path in self.root.iterdir()), ["named.puml"])

    def test_extra_output_in_a_nested_folder_names_that_folder(self) -> None:
        _ = self.write("deep/paged.puml", NEWPAGE_SOURCE)
        _ = self.write("deep/paged.svg", NEWPAGE_SVG)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertTrue(result.stdout.startswith(f"extra: {self.root / 'deep' / 'paged_001.svg'} "), result.stdout)

    def test_named_output_cannot_supply_the_missing_svg_for_another_source(self) -> None:
        _ = self.write("a.puml", NAMED_SOURCE)
        _ = self.write("other.puml", BROKEN_SOURCE)
        result = self.run_script("render", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertIn(f"named: {self.root / 'a.puml'}:1: ", result.stdout)
        self.assertIn(f"broken: {self.root / 'other.puml'}", result.stdout)
        self.assertFalse((self.root / "other.svg").exists())


class NamedStartLineTests(CheckPlantumlTestCase):
    """A name after the start keyword is reported and the source is not rendered; its siblings still are."""

    def test_sources_that_name_each_other_are_both_reported_and_neither_gets_an_svg(self) -> None:
        a = self.write("a.puml", NAMING_B_SOURCE)
        b = self.write("b.puml", NAMING_A_SOURCE)
        result = self.run_script("render", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(
            sorted(result.stdout.splitlines()), [f"named: {a}:1: {NAMED_MESSAGE}", f"named: {b}:1: {NAMED_MESSAGE}"]
        )
        self.assertEqual(sorted(path.name for path in self.root.iterdir()), ["a.puml", "b.puml"])

    def test_start_line_followed_only_by_a_comment_is_not_named_and_renders(self) -> None:
        _ = self.write("a.puml", COMMENTED_START_SOURCE)
        rendered = self.run_script("render", self.root)
        self.assertEqual(rendered.returncode, EXIT_IN_SYNC, rendered.stdout + rendered.stderr)
        self.assertEqual(rendered.stdout, f"rendered: {self.root / 'a.svg'}\n")
        self.assertEqual((self.root / "a.svg").read_text(encoding="utf-8"), COMMENTED_START_SVG)
        checked = self.run_script("check", self.root)
        self.assertEqual(checked.returncode, EXIT_IN_SYNC, checked.stdout + checked.stderr)
        self.assertEqual(checked.stdout, "")

    def test_start_keyword_is_matched_whatever_its_case(self) -> None:
        named = self.write("named.puml", MIXED_CASE_NAMED_SOURCE)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(result.stdout, f"named: {named}:1: {NAMED_MESSAGE}\n")

    def test_start_keyword_of_another_diagram_family_is_matched(self) -> None:
        named = self.write("named.puml", MINDMAP_NAMED_SOURCE)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(result.stdout, f"named: {named}:1: {NAMED_MESSAGE}\n")

    def test_reported_line_is_the_start_line_when_blank_lines_and_comments_come_first(self) -> None:
        named = self.write("named.puml", NAMED_AFTER_COMMENT_SOURCE)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(result.stdout, f"named: {named}:3: {NAMED_MESSAGE}\n")

    def test_unnamed_source_beside_a_named_one_is_still_rendered(self) -> None:
        named = self.write("named.puml", NAMED_SOURCE)
        _ = self.write("plain.puml", SIMPLE_SOURCE)
        result = self.run_script("render", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(
            sorted(result.stdout.splitlines()),
            sorted([f"named: {named}:1: {NAMED_MESSAGE}", f"rendered: {self.root / 'plain.svg'}"]),
        )
        self.assertEqual((self.root / "plain.svg").read_text(encoding="utf-8"), SIMPLE_SVG)
        self.assertEqual(sorted(path.name for path in self.root.iterdir()), ["named.puml", "plain.puml", "plain.svg"])

    def test_check_of_an_in_sync_source_beside_a_named_one_reports_only_the_named_line(self) -> None:
        named = self.write("named.puml", NAMED_SOURCE)
        _ = self.write("plain.puml", SIMPLE_SOURCE)
        _ = self.write("plain.svg", SIMPLE_SVG)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(result.stdout, f"named: {named}:1: {NAMED_MESSAGE}\n")


class PageNameCollisionTests(CheckPlantumlTestCase):
    """PlantUML writes extra pages of `a.puml` as `a_001.svg`, so a source named `a_001.puml` cannot be told apart."""

    def collision_line(self, source: Path, owner: str) -> str:
        return (
            f"collides: {source}: PlantUML writes extra pages of {owner} as {source.stem}.svg, which is this file's "
            + "SVG; rename one of the two sources"
        )

    def test_source_named_like_a_page_of_a_sibling_is_rejected_even_when_its_own_render_fails(self) -> None:
        _ = self.write("a.puml", NEWPAGE_SOURCE)
        _ = self.write("a.svg", NEWPAGE_SVG)
        page = self.write("a_001.puml", BROKEN_SOURCE)
        _ = self.write("a_001.svg", NEWPAGE_SVG)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stdout + result.stderr)
        lines = result.stdout.splitlines()
        self.assertEqual(lines[0], self.collision_line(page, "a.puml"))
        self.assertEqual(len(lines), 2, result.stdout)
        self.assertTrue(lines[1].startswith(f"extra: {self.root / 'a_001.svg'} "), result.stdout)

    def test_rejected_page_named_source_gets_no_svg_and_its_sibling_still_renders(self) -> None:
        _ = self.write("a.puml", SIMPLE_SOURCE)
        page = self.write("a_001.puml", SIMPLE_SOURCE)
        result = self.run_script("render", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stdout + result.stderr)
        self.assertEqual(
            sorted(result.stdout.splitlines()),
            sorted([self.collision_line(page, "a.puml"), f"rendered: {self.root / 'a.svg'}"]),
        )
        self.assertEqual(sorted(path.name for path in self.root.iterdir()), ["a.puml", "a.svg", "a_001.puml"])

    def test_page_collision_is_matched_within_one_folder_only(self) -> None:
        _ = self.write("one/a.puml", SIMPLE_SOURCE)
        _ = self.write("one/a.svg", SIMPLE_SVG)
        _ = self.write("two/a_001.puml", SIMPLE_SOURCE)
        _ = self.write("two/a_001.svg", SIMPLE_SVG)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")

    def test_stems_that_only_resemble_a_page_name_are_not_rejected(self) -> None:
        for name in ("a_01", "a_0001", "a_001x", "a-001", "b_001"):
            _ = self.write(f"{name}.puml", SIMPLE_SOURCE)
            _ = self.write(f"{name}.svg", SIMPLE_SVG)
        _ = self.write("a.puml", SIMPLE_SOURCE)
        _ = self.write("a.svg", SIMPLE_SVG)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")


class OptionLikeNameTests(CheckPlantumlTestCase):
    """The renderer reads a file name that starts with a dash as an option, so such a source is never passed to it."""

    def test_source_whose_name_starts_with_a_dash_is_rejected_and_its_sibling_still_renders(self) -> None:
        option_like = self.write("-version.puml", SIMPLE_SOURCE)
        _ = self.write("plain.puml", SIMPLE_SOURCE)
        result = self.run_script("render", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stdout + result.stderr)
        self.assertEqual(
            sorted(result.stdout.splitlines()),
            sorted(
                [
                    f"option-like: {option_like}: the file name starts with '-', which the renderer would read as "
                    + "an option; rename the file",
                    f"rendered: {self.root / 'plain.svg'}",
                ]
            ),
        )
        self.assertEqual(
            sorted(path.name for path in self.root.iterdir()), ["-version.puml", "plain.puml", "plain.svg"]
        )

    def test_dash_inside_a_name_or_a_folder_is_accepted(self) -> None:
        _ = self.write("a-b.puml", SIMPLE_SOURCE)
        _ = self.write("a-b.svg", SIMPLE_SVG)
        _ = self.write("-dir/c.puml", SIMPLE_SOURCE)
        _ = self.write("-dir/c.svg", SIMPLE_SVG)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")


class IncludeTests(CheckPlantumlTestCase):
    def test_include_from_a_sibling_folder_is_rendered_and_a_change_makes_the_includer_stale(self) -> None:
        _ = self.write("docs/diagrams/x.puml", SHARED_STYLE_SOURCE)
        style = self.write("docs/styles/common.iuml", SHARED_STYLE_FIRST)
        _ = self.write("docs/diagrams/x.svg", SHARED_STYLE_SVG_FIRST)
        in_sync = self.run_script("check", self.root / "docs" / "diagrams", "--root", self.root)
        self.assertEqual(in_sync.returncode, EXIT_IN_SYNC, in_sync.stderr)
        self.assertEqual(in_sync.stdout, "")
        _ = style.write_text(SHARED_STYLE_SECOND, encoding="utf-8")
        stale = self.run_script("check", self.root / "docs" / "diagrams", "--root", self.root)
        self.assertEqual(stale.returncode, EXIT_DIAGRAM_PROBLEM, stale.stderr)
        self.assertEqual(stale.stdout, f"stale: {self.root / 'docs' / 'diagrams' / 'x.svg'}\n")


class RenderTests(CheckPlantumlTestCase):
    def test_render_leaves_a_neighbour_with_the_old_fixed_temporary_name_alone(self) -> None:
        source = self.write("a.puml", SIMPLE_SOURCE)
        neighbour = self.write(".a.svg.tmp", "mine")
        result = self.run_script("render", source)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stdout + result.stderr)
        self.assertEqual(neighbour.read_text(encoding="utf-8"), "mine")
        self.assertEqual(source.with_suffix(".svg").read_text(encoding="utf-8"), SIMPLE_SVG)

    def test_render_refuses_a_symbolic_link_and_leaves_its_target_alone(self) -> None:
        _ = self.write("a.puml", SIMPLE_SOURCE)
        target = self.write("target.svg", "precious")
        link = self.root / "a.svg"
        link.symlink_to(target)
        result = self.run_script("render", self.root / "a.puml")
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(result.stdout, f"refused: {link} is a symbolic link\n")
        self.assertTrue(link.is_symlink())
        self.assertEqual(target.read_text(encoding="utf-8"), "precious")

    def test_render_replaces_the_svg_without_writing_through_a_hard_link(self) -> None:
        _ = self.write("a.puml", SIMPLE_SOURCE)
        committed = self.write("a.svg", "old")
        other_name = self.root / "elsewhere.svg"
        os.link(committed, other_name)
        result = self.run_script("render", self.root / "a.puml")
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stderr)
        self.assertEqual(committed.read_text(encoding="utf-8"), SIMPLE_SVG)
        self.assertEqual(other_name.read_text(encoding="utf-8"), "old")
        self.assertEqual(sorted(path.name for path in self.root.iterdir()), ["a.puml", "a.svg", "elsewhere.svg"])

    def test_render_writes_missing_and_stale_svgs_and_a_following_check_passes(self) -> None:
        _ = self.write("missing.puml", SIMPLE_SOURCE)
        _ = self.write("stale.puml", CHANGED_SOURCE)
        _ = self.write("stale.svg", SIMPLE_SVG)
        _ = self.write("nested/deep.puml", SIMPLE_SOURCE)
        result = self.run_script("render", self.root)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stderr)
        self.assertEqual(
            sorted(result.stdout.splitlines()),
            sorted(f"rendered: {self.root / name}" for name in ("missing.svg", "stale.svg", "nested/deep.svg")),
        )
        self.assertEqual((self.root / "missing.svg").read_text(encoding="utf-8"), SIMPLE_SVG)
        self.assertEqual((self.root / "stale.svg").read_text(encoding="utf-8"), CHANGED_SVG)
        follow_up = self.run_script("check", self.root)
        self.assertEqual(follow_up.returncode, EXIT_IN_SYNC, follow_up.stderr)
        self.assertEqual(follow_up.stdout, "")


class UsageErrorTests(CheckPlantumlTestCase):
    """Exit 2 means the run could not happen, which is different from a diagram being out of date."""

    def test_nonexistent_path_exits_two(self) -> None:
        result = self.run_script("check", self.root / "absent")
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("no such file or folder", result.stderr)

    def test_folder_without_puml_files_exits_two(self) -> None:
        _ = self.write("notes.txt", "not a diagram")
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("no .puml files found", result.stderr)

    def test_root_that_does_not_contain_the_source_exits_two(self) -> None:
        _ = self.write("diagrams/a.puml", SIMPLE_SOURCE)
        elsewhere = self.root / "elsewhere"
        elsewhere.mkdir()
        result = self.run_script("check", self.root / "diagrams", "--root", elsewhere)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("does not contain", result.stderr)

    def test_no_image_no_local_command_and_no_engine_exits_two(self) -> None:
        _ = self.write("a.puml", SIMPLE_SOURCE)
        empty_path = self.root / "empty-bin"
        empty_path.mkdir()
        result = self.run_script("check", self.root, env={"PATH": str(empty_path)}, local=False)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("no container engine found", result.stderr)

    def test_no_container_engine_exits_two(self) -> None:
        _ = self.write("a.puml", SIMPLE_SOURCE)
        empty_path = self.root / "empty-bin"
        empty_path.mkdir()
        result = self.run_script(
            "check",
            self.root / "a.puml",
            "--image",
            IMAGE,
            env={"PATH": str(empty_path)},
            local=False,
        )
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("no container engine found", result.stderr)

    def test_renderer_failing_with_no_output_exits_two(self) -> None:
        _ = self.write("a.puml", CRASHING_SOURCE)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("renderer failed with exit status 125", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_renderer_failing_after_it_wrote_an_svg_exits_two(self) -> None:
        _ = self.write("a.puml", FAILING_SOURCE)
        _ = self.write("a.svg", FAILING_SVG)
        result = self.run_script("check", self.root)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("renderer failed with exit status 1", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_renderer_that_cannot_start_exits_two(self) -> None:
        _ = self.write("a.puml", SIMPLE_SOURCE)
        result = self.run_script("check", self.root, "--plantuml", self.root / "no-such-command", local=False)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("cannot run", result.stderr)

    def test_renderer_that_is_not_executable_exits_two(self) -> None:
        _ = self.write("a.puml", SIMPLE_SOURCE)
        command = self.write("not-executable", "#!/bin/sh\n")
        command.chmod(stat.S_IRUSR | stat.S_IWUSR)
        result = self.run_script("check", self.root / "a.puml", "--plantuml", command, local=False)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("cannot run", result.stderr)


class DefaultRootTests(CheckPlantumlTestCase):
    """`--root` defaults to the folder the command runs in, so a diagram elsewhere cannot reach files outside it."""

    def test_source_outside_the_working_folder_exits_two(self) -> None:
        source = self.write("project/a.puml", SIMPLE_SOURCE)
        _ = self.write("project/a.svg", SIMPLE_SVG)
        elsewhere = self.root / "elsewhere"
        elsewhere.mkdir()
        result = self.run_script("check", source, cwd=elsewhere)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("does not contain", result.stderr)

    def test_source_inside_the_working_folder_is_checked(self) -> None:
        source = self.write("project/a.puml", SIMPLE_SOURCE)
        _ = self.write("project/a.svg", SIMPLE_SVG)
        result = self.run_script("check", source, cwd=self.root / "project")
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stderr)
        self.assertEqual(result.stdout, "")


class ContainerEngineTests(CheckPlantumlTestCase):
    """The container command carries the isolation options and the paths the engine needs, whichever engine runs it."""

    bin_directory: Path
    log: Path

    def setUp(self) -> None:
        super().setUp()
        self.bin_directory = self.root / "bin"
        self.bin_directory.mkdir()
        self.log = self.root / "engine.log"

    def install_engine(self, name: str) -> None:
        """Put an executable `name` on the fake PATH that runs the fake container engine under that name."""
        wrapper = self.bin_directory / name
        _ = wrapper.write_text(
            f'#!/bin/sh\nexec {shlex.quote(sys.executable)} {shlex.quote(str(FAKE_ENGINE))} {name} "$@"\n',
            encoding="utf-8",
        )
        wrapper.chmod(stat.S_IRWXU)

    def run_with_engines(
        self,
        *args: str | Path,
        rootless_docker: bool = False,
        run_sleeps: bool = False,
        rm_fails: bool = False,
    ) -> subprocess.CompletedProcess[str]:
        env = {"PATH": str(self.bin_directory), "FAKE_ENGINE_LOG": str(self.log)}
        if rootless_docker:
            env["FAKE_DOCKER_ROOTLESS"] = "1"
        if run_sleeps:
            env["FAKE_ENGINE_RUN_SLEEPS"] = "1"
        if rm_fails:
            env["FAKE_ENGINE_RM_FAILS"] = "1"
        return self.run_script(*args, "--image", IMAGE, env=env, local=False)

    def recorded(self) -> list[dict[str, str | list[str]]]:
        """Return every call the fake engine logged, in order, each as its engine name and argument list."""
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]

    def run_commands(self) -> list[list[str]]:
        """Return the argument list of each `run` call, without the leading `run`."""
        runs = [call["argv"][1:] for call in self.recorded() if call["argv"][0] == "run"]
        return [argv for argv in runs if isinstance(argv, list)]

    @staticmethod
    def value_after(argv: list[str], option: str) -> list[str]:
        """Return the values that follow each occurrence of `option`."""
        return [argv[index + 1] for index, argument in enumerate(argv) if argument == option]

    def remove_commands(self) -> list[list[str]]:
        """Return the argument list of each `rm` call, without the leading `rm`."""
        removals = [call["argv"][1:] for call in self.recorded() if call["argv"][0] == "rm"]
        return [argv for argv in removals if isinstance(argv, list)]

    def write_nested_project(self) -> None:
        """One source in the root folder and two in a nested one, a name with a space among them, each with its SVG."""
        _ = self.write("top.puml", SIMPLE_SOURCE)
        _ = self.write("top.svg", SIMPLE_SVG)
        _ = self.write("docs/sub/my diagram.puml", SIMPLE_SOURCE)
        _ = self.write("docs/sub/my diagram.svg", SIMPLE_SVG)
        _ = self.write("docs/sub/second.puml", SIMPLE_SOURCE)
        _ = self.write("docs/sub/second.svg", SIMPLE_SVG)

    def test_podman_runs_isolated_with_the_source_mounted_read_only(self) -> None:
        self.install_engine("podman")
        self.write_nested_project()
        result = self.run_with_engines("check", self.root)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stderr)
        self.assertEqual(result.stdout, "")
        commands = self.run_commands()
        self.assertEqual(len(commands), 2)
        for command in commands:
            self.assertEqual(command[0], "--rm")
            self.assertIn("--network=none", command)
            self.assertIn("--pull=never", command)
            self.assertIn(f"{self.root}:/data:ro", self.value_after(command, "--volume"))
            self.assertEqual(len([v for v in self.value_after(command, "--volume") if v.endswith(":/out")]), 1)
            self.assertIn("--userns=keep-id", command)
            # keep-id alone leaves an image's own USER in force, which cannot write the caller's output folder.
            self.assertEqual(self.value_after(command, "--user"), [f"{os.getuid()}:{os.getgid()}"])
            self.assertIn(IMAGE, command)
            self.assertEqual(
                command[command.index(IMAGE) + 1 : command.index("--output-dir")], ["--svg", "--no-error-image"]
            )
            self.assertEqual(self.value_after(command, "--output-dir"), ["/out"])

    def test_every_container_run_gets_its_own_check_plantuml_name(self) -> None:
        self.install_engine("podman")
        self.write_nested_project()
        result = self.run_with_engines("check", self.root)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stderr)
        commands = self.run_commands()
        self.assertEqual(len(commands), 2)
        names = [self.value_after(command, "--name") for command in commands]
        for name in names:
            self.assertEqual(len(name), 1, commands)
            self.assertTrue(name[0].startswith("check-plantuml-"), name)
        self.assertNotEqual(names[0], names[1])

    def test_successful_container_run_removes_nothing(self) -> None:
        self.install_engine("podman")
        self.write_nested_project()
        result = self.run_with_engines("check", self.root)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stderr)
        self.assertEqual(self.remove_commands(), [])

    def test_timed_out_container_run_is_removed_by_its_name(self) -> None:
        self.install_engine("podman")
        _ = self.write("a.puml", SIMPLE_SOURCE)
        result = self.run_with_engines("render", self.root, "--timeout", "1", run_sleeps=True)
        self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
        self.assertIn("renderer timed out after 1 s", result.stderr)
        (command,) = self.run_commands()
        (name,) = self.value_after(command, "--name")
        self.assertEqual(self.remove_commands(), [["--force", name]])

    def test_failed_removal_of_a_timed_out_container_warns_with_the_command_and_keeps_the_timeout_exit(self) -> None:
        self.install_engine("podman")
        _ = self.write("a.puml", SIMPLE_SOURCE)
        result = self.run_with_engines("render", self.root, "--timeout", "1", run_sleeps=True, rm_fails=True)
        self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
        self.assertIn("renderer timed out after 1 s", result.stderr)
        (command,) = self.run_commands()
        (name,) = self.value_after(command, "--name")
        self.assertIn(f"could not remove container {name}", result.stderr)
        self.assertIn(f"podman rm --force {name}", result.stderr)

    def test_each_source_folder_runs_in_its_own_working_folder_and_a_space_stays_in_one_argument(self) -> None:
        self.install_engine("podman")
        self.write_nested_project()
        result = self.run_with_engines("check", self.root)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stderr)
        names_by_workdir = {
            self.value_after(command, "--workdir")[0]: command[command.index("/out") + 1 :]
            for command in self.run_commands()
        }
        self.assertEqual(
            names_by_workdir,
            {"/data": ["top.puml"], "/data/docs/sub": ["my diagram.puml", "second.puml"]},
        )

    def test_over_limit_folder_is_refused_before_the_engine_runs(self) -> None:
        self.install_engine("podman")
        for index in range(101):
            _ = self.write(f"diagrams/diagram-{index}.puml", SIMPLE_SOURCE)
        result = self.run_with_engines("render", self.root)
        self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
        self.assertIn("at most 100 .puml sources per run; split the paths into several runs", result.stderr)
        self.assertFalse(self.log.exists())

    def test_exactly_the_limit_of_sources_is_rendered(self) -> None:
        self.install_engine("podman")
        for index in range(100):
            _ = self.write(f"diagrams/diagram-{index}.puml", SIMPLE_SOURCE)
        result = self.run_with_engines("render", self.root)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stdout + result.stderr)
        self.assertEqual(len(self.run_commands()), 1)

    def test_repeated_paths_count_as_one_source_against_the_limit(self) -> None:
        self.install_engine("podman")
        source = self.write("a.puml", SIMPLE_SOURCE)
        result = self.run_with_engines("render", *([source] * 101))
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stdout + result.stderr)
        self.assertEqual(len(self.run_commands()), 1)

    def run_with_image(self, image: str) -> subprocess.CompletedProcess[str]:
        """Render one source through the fake Podman with `--image=IMAGE`, which also lets an image start with a dash."""
        self.install_engine("podman")
        source = self.write("a.puml", SIMPLE_SOURCE)
        env = {"PATH": str(self.bin_directory), "FAKE_ENGINE_LOG": str(self.log)}
        return self.run_script("render", source, f"--image={image}", env=env, local=False)

    def test_container_image_tag_runs_with_one_warning_that_it_is_not_pinned_by_digest(self) -> None:
        result = self.run_with_image("example.com/plantuml:test")
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stdout + result.stderr)
        self.assertEqual(result.stderr.count("not pinned by digest"), 1, result.stderr)
        self.assertIn("warning", result.stderr)
        self.assertIn("when the tag moves", result.stderr)
        (command,) = self.run_commands()
        self.assertIn("example.com/plantuml:test", command)

    def test_container_image_pinned_by_digest_prints_no_warning(self) -> None:
        result = self.run_with_image(IMAGE)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stdout + result.stderr)
        self.assertEqual(result.stderr, "")

    def test_container_image_that_starts_with_a_dash_is_refused_before_the_engine_runs(self) -> None:
        for image in ("--privileged", "-v", "-" + IMAGE):
            with self.subTest(image):
                self.log.unlink(missing_ok=True)
                result = self.run_with_image(image)
                self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
                self.assertIn("must not start with '-'", result.stderr)
                self.assertFalse(self.log.exists())

    def test_selinux_label_adds_shared_labels_and_keeps_source_read_only(self) -> None:
        self.install_engine("podman")
        source = self.write("a.puml", SIMPLE_SOURCE)
        result = self.run_with_engines("render", source, "--selinux-label")
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stdout + result.stderr)
        [command] = self.run_commands()
        volumes = self.value_after(command, "--volume")
        self.assertIn(f"{self.root}:/data:ro,z", volumes)
        self.assertEqual(len([v for v in volumes if v.endswith(":/out:z")]), 1)

    def test_rendering_through_the_engine_reports_a_stale_svg(self) -> None:
        self.install_engine("podman")
        _ = self.write("a.puml", CHANGED_SOURCE)
        _ = self.write("a.svg", SIMPLE_SVG)
        result = self.run_with_engines("check", self.root)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(result.stdout, f"stale: {self.root / 'a.svg'}\n")

    def test_rootful_docker_runs_as_the_caller(self) -> None:
        self.install_engine("docker")
        self.write_nested_project()
        result = self.run_with_engines("check", self.root)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stderr)
        for command in self.run_commands():
            self.assertEqual(self.value_after(command, "--user"), [f"{os.getuid()}:{os.getgid()}"])
            self.assertNotIn("--userns=keep-id", command)
            self.assertIn("--network=none", command)
            self.assertIn("--pull=never", command)
            self.assertIn(f"{self.root}:/data:ro", self.value_after(command, "--volume"))

    def test_rootless_docker_runs_as_container_root(self) -> None:
        self.install_engine("docker")
        self.write_nested_project()
        result = self.run_with_engines("check", self.root, rootless_docker=True)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stderr)
        self.assertIn("info", [call["argv"][0] for call in self.recorded()])
        commands = self.run_commands()
        self.assertEqual(len(commands), 2)
        for command in commands:
            self.assertEqual(self.value_after(command, "--user"), ["0:0"])
            self.assertNotIn("--userns=keep-id", command)
            self.assertIn("--network=none", command)

    def test_failed_rootless_detection_warns_and_assumes_rootful_mapping(self) -> None:
        self.install_engine("docker")
        _ = self.write("a.puml", SIMPLE_SOURCE)
        _ = self.write("a.svg", SIMPLE_SVG)
        env = {"PATH": str(self.bin_directory), "FAKE_ENGINE_LOG": str(self.log), "FAKE_ENGINE_INFO_FAILS": "1"}
        result = self.run_script("check", self.root, "--image", IMAGE, env=env, local=False)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stdout + result.stderr)
        self.assertEqual(result.stderr.count("rootless detection failed"), 1, result.stderr)
        self.assertIn("warning", result.stderr)
        self.assertIn("assuming rootful user mapping", result.stderr)
        self.assertIn("Cannot connect to the Docker daemon", result.stderr)
        (command,) = self.run_commands()
        self.assertEqual(self.value_after(command, "--user"), [f"{os.getuid()}:{os.getgid()}"])

    def test_successful_rootless_detection_prints_no_warning(self) -> None:
        self.install_engine("docker")
        _ = self.write("a.puml", SIMPLE_SOURCE)
        _ = self.write("a.svg", SIMPLE_SVG)
        for rootless in (False, True):
            with self.subTest(rootless=rootless):
                result = self.run_with_engines("check", self.root, rootless_docker=rootless)
                self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stdout + result.stderr)
                self.assertEqual(result.stderr, "")

    def test_podman_is_preferred_when_both_engines_are_installed(self) -> None:
        self.install_engine("docker")
        self.install_engine("podman")
        _ = self.write("a.puml", SIMPLE_SOURCE)
        _ = self.write("a.svg", SIMPLE_SVG)
        result = self.run_with_engines("check", self.root)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stderr)
        self.assertEqual({call["engine"] for call in self.recorded()}, {"podman"})

    def test_engine_option_selects_docker_when_both_are_installed(self) -> None:
        self.install_engine("docker")
        self.install_engine("podman")
        _ = self.write("a.puml", SIMPLE_SOURCE)
        _ = self.write("a.svg", SIMPLE_SVG)
        result = self.run_with_engines("check", self.root, "--engine", "docker")
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stderr)
        self.assertEqual({call["engine"] for call in self.recorded()}, {"docker"})

    def run_with_default_image(
        self, *args: str, built_images: tuple[str, ...] = (DEFAULT_IMAGE,)
    ) -> subprocess.CompletedProcess[str]:
        """Check one in-sync source with neither `--image` nor `PLANTUML_IMAGE`, the fake engine holding `built_images`."""
        _ = self.write("a.puml", SIMPLE_SOURCE)
        _ = self.write("a.svg", SIMPLE_SVG)
        env = {
            "PATH": str(self.bin_directory),
            "FAKE_ENGINE_LOG": str(self.log),
            "FAKE_ENGINE_IMAGES": " ".join(built_images),
        }
        return self.run_script("check", self.root, *args, env=env, local=False)

    def test_bundled_image_is_the_default_when_no_image_is_given(self) -> None:
        self.install_engine("podman")
        result = self.run_with_default_image()
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stdout + result.stderr)
        self.assertEqual(result.stderr, "")
        (command,) = self.run_commands()
        self.assertIn(DEFAULT_IMAGE, command)

    def test_podman_without_the_bundled_image_exits_two_and_gives_the_build_command(self) -> None:
        self.install_engine("podman")
        result = self.run_with_default_image(built_images=())
        self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
        self.assertIn(build_command("podman"), result.stderr)
        self.assertEqual(self.run_commands(), [])

    def test_docker_without_the_bundled_image_exits_two_and_gives_the_build_command(self) -> None:
        self.install_engine("docker")
        result = self.run_with_default_image(built_images=())
        self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
        self.assertIn(build_command("docker"), result.stderr)
        self.assertEqual(self.run_commands(), [])

    def test_missing_bundled_image_is_reported_for_the_engine_the_option_selects(self) -> None:
        self.install_engine("podman")
        self.install_engine("docker")
        result = self.run_with_default_image("--engine", "docker", built_images=())
        self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
        self.assertIn(build_command("docker"), result.stderr)
        self.assertEqual({call["engine"] for call in self.recorded()}, {"docker"})

    def run_with_absent_image(self, engine: str, image: str) -> subprocess.CompletedProcess[str]:
        """Render one source with `--image=IMAGE` through an engine that holds no image, as `--pull=never` would find it."""
        self.install_engine(engine)
        source = self.write("a.puml", SIMPLE_SOURCE)
        env = {
            "PATH": str(self.bin_directory),
            "FAKE_ENGINE_LOG": str(self.log),
            "FAKE_ENGINE_ENFORCE_IMAGES": "1",
            "FAKE_ENGINE_IMAGES": "",
        }
        return self.run_script("render", source, f"--image={image}", "--engine", engine, env=env, local=False)

    def test_absent_image_given_by_option_exits_two_and_names_the_pull_command(self) -> None:
        for engine in ("podman", "docker"):
            with self.subTest(engine):
                result = self.run_with_absent_image(engine, "example.com/plantuml:test")
                self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
                self.assertIn(f"{engine} pull example.com/plantuml:test", result.stderr)
                self.assertFalse((self.root / "a.svg").exists())

    def test_absent_image_given_by_environment_names_the_pull_command(self) -> None:
        self.install_engine("podman")
        source = self.write("a.puml", SIMPLE_SOURCE)
        env = {
            "PATH": str(self.bin_directory),
            "FAKE_ENGINE_LOG": str(self.log),
            "FAKE_ENGINE_ENFORCE_IMAGES": "1",
            "PLANTUML_IMAGE": IMAGE,
        }
        result = self.run_script("render", source, env=env, local=False)
        self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
        self.assertIn(f"podman pull {IMAGE}", result.stderr)

    def test_present_image_given_by_option_renders_with_pulls_forbidden(self) -> None:
        self.install_engine("podman")
        source = self.write("a.puml", SIMPLE_SOURCE)
        env = {
            "PATH": str(self.bin_directory),
            "FAKE_ENGINE_LOG": str(self.log),
            "FAKE_ENGINE_ENFORCE_IMAGES": "1",
            "FAKE_ENGINE_IMAGES": IMAGE,
        }
        result = self.run_script("render", source, f"--image={IMAGE}", env=env, local=False)
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stdout + result.stderr)
        self.assertEqual(result.stdout, f"rendered: {self.root / 'a.svg'}\n")

    def test_renderer_failure_with_the_image_present_is_not_blamed_on_the_image(self) -> None:
        self.install_engine("podman")
        _ = self.write("a.puml", CRASHING_SOURCE)
        env = {
            "PATH": str(self.bin_directory),
            "FAKE_ENGINE_LOG": str(self.log),
            "FAKE_ENGINE_IMAGES": IMAGE,
        }
        result = self.run_script("render", self.root, f"--image={IMAGE}", env=env, local=False)
        self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
        self.assertIn("renderer failed with exit status 125", result.stderr)
        self.assertNotIn("pull", result.stderr)

    def test_absent_bundled_image_still_gets_the_build_command_not_a_pull(self) -> None:
        self.install_engine("podman")
        result = self.run_with_default_image(built_images=())
        self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
        self.assertIn(build_command("podman"), result.stderr)
        self.assertNotIn("pull", result.stderr)

    def test_local_image_prints_no_digest_warning(self) -> None:
        result = self.run_with_image("localhost/my-plantuml:1")
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stdout + result.stderr)
        self.assertEqual(result.stderr, "")

    def test_image_given_by_option_is_not_checked_for_a_local_copy(self) -> None:
        result = self.run_with_image("example.com/plantuml:test")
        self.assertEqual(result.returncode, EXIT_IN_SYNC, result.stdout + result.stderr)
        self.assertNotIn("image", {call["argv"][0] for call in self.recorded()})


if __name__ == "__main__":
    unittest.main()
