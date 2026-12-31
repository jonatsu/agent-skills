"""Behavioral tests for the policy validator, run as the command that the checks call."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from skill_checks.policy import ATTRIBUTION_PLACEHOLDERS


def _run_policy(*arguments: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "skill_checks.policy", *arguments],
        check=False,
        capture_output=True,
        text=True,
        cwd=cwd,
    )


class PolicyCommandTests(unittest.TestCase):
    def test_help_exits_successfully(self) -> None:
        result = _run_policy("--help")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("usage:", result.stdout)

    def test_missing_skill_returns_policy_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            result = _run_policy(temporary_directory)

            self.assertEqual(result.returncode, 1)
            self.assertIn("SKILL.md not found", result.stdout)

    def test_malformed_frontmatter_returns_policy_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory)
            (skill_directory / "SKILL.md").write_text("---\nname: [\n---\n")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 1)
            self.assertIn("cannot inspect local policy", result.stdout)

    def test_idea_source_attribution_does_not_require_upstream_license(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory)
            (skill_directory / "SKILL.md").write_text(
                "---\n"
                "name: sample-skill\n"
                "description: Use for a sample task.\n"
                "license: MIT\n"
                "metadata:\n"
                "  author: Test Author\n"
                "---\n"
            )
            (skill_directory / "ATTRIBUTIONS.md").write_text(
                "# Attributions\n\nAn external source influenced one independently expressed idea.\n"
            )

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("The skill policy is met", result.stdout)

    def test_missing_argument_returns_usage_failure(self) -> None:
        result = _run_policy()

        self.assertEqual(result.returncode, 2)
        self.assertIn("usage:", result.stderr.lower())


def _write_skill(
    skill_directory: Path,
    body: str,
    *,
    author_yaml: str = "Test Author",
    license_yaml: str = "MIT",
) -> None:
    """Write a policy-clean SKILL.md whose only variable parts are its body and two raw YAML values."""
    skill_directory.mkdir(parents=True, exist_ok=True)
    (skill_directory / "SKILL.md").write_text(
        "---\n"
        "name: sample-skill\n"
        "description: Use for a sample task.\n"
        f"license: {license_yaml}\n"
        "metadata:\n"
        f"  author: {author_yaml}\n"
        "---\n"
        f"\n# Sample Skill\n\n{body}\n",
        encoding="utf-8",
    )
    (skill_directory / "ATTRIBUTIONS.md").write_text("# Attributions\n\nIndependently written.\n", encoding="utf-8")


class BundledReferenceTests(unittest.TestCase):
    """A deployed skill is copied alone, so every path it names must ship with it."""

    def test_missing_markdown_link_target_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the guide](references/guide.md).")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 1)
            self.assertIn("references/guide.md", result.stdout)
            self.assertIn("no such file ships with the skill", result.stdout)

    def test_missing_bare_path_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Run scripts/verify.sh before delivery.")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 1)
            self.assertIn("scripts/verify.sh", result.stdout)

    def test_existing_reference_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the guide](references/guide.md).")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "guide.md").write_text("# Guide\n", encoding="utf-8")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_anchor_resolves_to_the_file_it_points_into(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [part two](references/guide.md#two).")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "guide.md").write_text("# Guide\n", encoding="utf-8")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_fenced_example_path_is_not_a_promise(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "```bash\ncat references/example-output.md\n```")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_reference_outside_the_skill_directory_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [shared](../shared/references/x.md).")
            sibling = Path(temporary_directory) / "shared" / "references"
            sibling.mkdir(parents=True)
            (sibling / "x.md").write_text("# X\n", encoding="utf-8")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 1)
            self.assertIn("leaves the skill directory", result.stdout)

    def test_external_url_is_not_checked(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(
                skill_directory,
                "See the [specification](https://agentskills.io/specification) and the [heading](#sample-skill).",
            )

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_unreadable_skill_md_reports_a_policy_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            skill_directory.mkdir()
            (skill_directory / "SKILL.md").write_bytes(b"---\nname: \xff\n---\n")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 1)
            self.assertIn("cannot read SKILL.md", result.stdout)


class ReferenceResolutionTests(unittest.TestCase):
    """References resolve against the file that holds them, following symlinks, and stay in the package."""

    def test_symlink_pointing_outside_the_skill_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the guide](references/guide.md).")
            outside = Path(temporary_directory) / "outside.md"
            outside.write_text("# Outside\n", encoding="utf-8")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "guide.md").symlink_to(outside)

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("references/guide.md", result.stdout)
            self.assertIn("leaves the skill directory", result.stdout)

    def test_symlink_inside_the_skill_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the alias](references/alias.md).")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "guide.md").write_text("# Guide\n", encoding="utf-8")
            (skill_directory / "references" / "alias.md").symlink_to("guide.md")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_dangling_symlink_inside_the_skill_fails_as_missing(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the alias](references/alias.md).")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "alias.md").symlink_to("gone.md")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 1)
            self.assertIn("no such file ships with the skill", result.stdout)

    def test_angle_bracket_destination_with_a_space_is_checked(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the guide](<references/my file.md>).")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("references/my file.md", result.stdout)
            self.assertIn("no such file ships with the skill", result.stdout)

    def test_template_placeholder_destination_is_not_a_promise(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "List each area as [`<dir>/AGENTS.md`](<dir>/AGENTS.md) or [x](<path>.md).")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_existing_angle_bracket_destination_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the guide](<references/my file.md#top>).")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "my file.md").write_text("# Guide\n", encoding="utf-8")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_angle_bracket_destination_outside_the_skill_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [shared](<../shared notes.md>).")
            (Path(temporary_directory) / "shared notes.md").write_text("# X\n", encoding="utf-8")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 1)
            self.assertIn("leaves the skill directory", result.stdout)

    def test_broken_link_in_a_linked_markdown_file_fails_naming_that_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the guide](references/guide.md).")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "guide.md").write_text(
                "# Guide\n\nSee [the details](details.md).\n", encoding="utf-8"
            )

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("references/guide.md", result.stdout)
            self.assertIn("details.md", result.stdout)
            self.assertIn("no such file ships with the skill", result.stdout)

    def test_second_hop_link_resolves_against_the_linking_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the guide](references/guide.md).")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "guide.md").write_text(
                "# Guide\n\nSee [the details](details.md) and [the skill](../SKILL.md#sample-skill).\n",
                encoding="utf-8",
            )
            (skill_directory / "references" / "details.md").write_text("# Details\n", encoding="utf-8")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_second_hop_link_leaving_the_skill_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the guide](references/guide.md).")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "guide.md").write_text(
                "# Guide\n\nSee [shared](../../shared.md).\n", encoding="utf-8"
            )
            (Path(temporary_directory) / "shared.md").write_text("# Shared\n", encoding="utf-8")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 1)
            self.assertIn("references/guide.md", result.stdout)
            self.assertIn("leaves the skill directory", result.stdout)

    def test_links_beyond_the_second_hop_are_not_followed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the guide](references/guide.md).")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "guide.md").write_text("[details](details.md)\n", encoding="utf-8")
            (skill_directory / "references" / "details.md").write_text("[gone](gone.md)\n", encoding="utf-8")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_fenced_link_in_a_linked_markdown_file_is_not_a_promise(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the guide](references/guide.md).")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "guide.md").write_text(
                "```markdown\n[example](nowhere.md)\n```\n", encoding="utf-8"
            )

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)


class MetadataValueTests(unittest.TestCase):
    """Provenance fields must hold real strings; a YAML null is not a name or a license."""

    def _validate(self, **fields: str) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Body.", **fields)
            return _run_policy(str(skill_directory))

    def test_null_author_fails(self) -> None:
        result = self._validate(author_yaml="null")

        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("metadata.author must name the current author", result.stdout)

    def test_non_string_author_fails(self) -> None:
        result = self._validate(author_yaml="42")

        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("metadata.author must name the current author", result.stdout)

    def test_null_license_fails(self) -> None:
        result = self._validate(license_yaml="null")

        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("top-level license must identify the applicable license", result.stdout)

    def test_blank_license_fails(self) -> None:
        result = self._validate(license_yaml='"   "')

        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("top-level license must identify the applicable license", result.stdout)

    def test_string_author_and_license_pass(self) -> None:
        result = self._validate(author_yaml='"Docs: Platform"', license_yaml="Apache-2.0")

        self.assertEqual(result.returncode, 0, result.stdout)


class AttributionPlaceholderTests(unittest.TestCase):
    """Every placeholder of an unfinished attribution must fail a package that kept it."""

    def _validate_attribution(self, text: str) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Body.")
            (skill_directory / "ATTRIBUTIONS.md").write_text(text, encoding="utf-8")
            return _run_policy(str(skill_directory))

    def test_current_author_placeholder_fails(self) -> None:
        result = self._validate_attribution("# Attributions\n\n- Author: `<current-author>`\n")

        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("<current-author>", result.stdout)

    def test_every_attribution_placeholder_fails(self) -> None:
        for placeholder in ATTRIBUTION_PLACEHOLDERS:
            with self.subTest(placeholder=placeholder):
                result = self._validate_attribution(f"# Attributions\n\n`{placeholder}`\n")

                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("scaffold placeholder", result.stdout)

    def test_prose_about_angle_brackets_in_the_skill_body_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Pass the address as `<URL>` and the writer as `<Author>`.")

            result = _run_policy(str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)


class OtherSkillReferenceTests(unittest.TestCase):
    """A path that belongs to another skill, or to a quoted example, is not a promise of this skill."""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repository = Path(folder.name)
        self.skill = self.repository / "skills" / "group" / "sample-skill"
        other = self.repository / "skills" / "group" / "other-skill"
        _write_skill(other, "Body.")
        (other / "references").mkdir()
        (other / "references" / "guide.md").write_text("# Guide\n", encoding="utf-8")

    def _validate(self, body: str) -> subprocess.CompletedProcess[str]:
        _write_skill(self.skill, body)
        subprocess.run(["git", "init", "-q", str(self.repository)], check=True)
        skill_files = [str(path) for path in self.repository.rglob("SKILL.md")]
        subprocess.run(["git", "-C", str(self.repository), "add", "--", *skill_files], check=True)
        return _run_policy(str(self.skill), cwd=self.repository)

    def test_a_file_of_the_skill_named_in_the_same_list_passes(self) -> None:
        result = self._validate("Read these files of `other-skill`:\n- `references/guide.md`")

        self.assertEqual(result.returncode, 0, result.stdout)

    def test_a_file_that_the_other_skill_lacks_fails(self) -> None:
        result = self._validate("Read `references/gone.md` of `other-skill`.")

        self.assertIn("references/gone.md", result.stdout)
        self.assertEqual(result.returncode, 1)

    def test_the_other_skill_must_be_named_in_the_same_block(self) -> None:
        result = self._validate("It works with `other-skill`.\n\nRead `references/guide.md`.")

        self.assertEqual(result.returncode, 1, result.stdout)

    def test_a_link_to_the_other_skills_file_still_fails(self) -> None:
        result = self._validate("Read [the guide](references/guide.md) of `other-skill`.")

        self.assertEqual(result.returncode, 1, result.stdout)

    def test_a_path_in_a_quoted_example_passes(self) -> None:
        result = self._validate('Say when to read a file: "For old rows, read `references/rows.md`."')

        self.assertEqual(result.returncode, 0, result.stdout)
