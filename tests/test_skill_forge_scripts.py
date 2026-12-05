"""Behavioral tests for Skill Forge's bundled command-line scripts."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType
from unittest import mock

import yaml
from skill_locator import REPOSITORY_ROOT, skill_directory

# The repository root carries the mise.toml that pins the Python and uv the scripts run under.
SKILLS_ROOT = REPOSITORY_ROOT
SCRIPT_ROOT = skill_directory("skill-forge") / "scripts"
INIT_SCRIPT = SCRIPT_ROOT / "init-skill.py"
VALIDATE_SCRIPT = SCRIPT_ROOT / "quick-validate.py"


def _run_python(
    script: Path,
    *arguments: str,
    env: dict[str, str] | None = None,
    cwd: Path | str | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *arguments],
        check=False,
        capture_output=True,
        text=True,
        env=env,
        cwd=cwd,
    )


class InitSkillTests(unittest.TestCase):
    def test_help_exits_successfully(self) -> None:
        result = _run_python(INIT_SCRIPT, "--help")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("usage:", result.stdout)

    def test_valid_request_creates_minimal_skill(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            result = _run_python(
                INIT_SCRIPT,
                "sample-skill",
                "--path",
                temporary_directory,
                "--author",
                "Test Author",
                "--license",
                "MIT",
            )

            skill_md = Path(temporary_directory) / "sample-skill" / "SKILL.md"
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(skill_md.is_file())
            self.assertIn("name: sample-skill", skill_md.read_text())

    def test_invalid_name_reports_the_constraint(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            result = _run_python(
                INIT_SCRIPT,
                "Invalid_Name",
                "--path",
                temporary_directory,
                "--author",
                "Test Author",
                "--license",
                "MIT",
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("lowercase letters, digits, and single hyphens", result.stderr)

    def test_missing_author_reports_configuration_failure(self) -> None:
        environment = os.environ.copy()
        environment["GIT_CONFIG_GLOBAL"] = os.devnull
        environment["GIT_CONFIG_SYSTEM"] = os.devnull
        with tempfile.TemporaryDirectory() as temporary_directory:
            result = _run_python(
                INIT_SCRIPT,
                "sample-skill",
                "--path",
                temporary_directory,
                "--license",
                "MIT",
                env=environment,
                # Outside any repository, so git cannot read a repository-local user.name.
                cwd=temporary_directory,
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("Pass --author or set git config user.name", result.stderr)


class QuickValidateTests(unittest.TestCase):
    def test_help_exits_successfully(self) -> None:
        result = _run_python(VALIDATE_SCRIPT, "--help")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("usage:", result.stdout)

    def test_mise_managed_uv_run_resolves_declared_dependency(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            skill_directory.mkdir()
            (skill_directory / "SKILL.md").write_text(
                "---\n"
                "name: sample-skill\n"
                "description: Use for a sample task.\n"
                "license: MIT\n"
                "metadata:\n"
                "  author: Test Author\n"
                "---\n"
            )

            result = subprocess.run(
                [
                    "mise",
                    "exec",
                    "-C",
                    str(SKILLS_ROOT),
                    "--",
                    "uv",
                    "run",
                    "--script",
                    str(VALIDATE_SCRIPT),
                    str(skill_directory),
                ],
                check=False,
                capture_output=True,
                text=True,
                env={
                    **os.environ,
                    # Keep mise's state out of the repository: its trusted-configs
                    # entries are symlinks to config roots, including the repository
                    # itself, and a link cycle inside the tree hangs tools that follow
                    # symlinks while walking it, such as markdownlint-cli2.
                    "MISE_CACHE_DIR": str(Path(temporary_directory) / "mise" / "cache"),
                    "MISE_STATE_DIR": str(Path(temporary_directory) / "mise" / "state"),
                },
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Skill Forge local policy is valid", result.stdout)

    def test_missing_skill_returns_policy_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            result = _run_python(VALIDATE_SCRIPT, temporary_directory)

            self.assertEqual(result.returncode, 1)
            self.assertIn("SKILL.md not found", result.stdout)

    def test_malformed_frontmatter_returns_policy_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory)
            (skill_directory / "SKILL.md").write_text("---\nname: [\n---\n")

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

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

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("Skill Forge local policy is valid", result.stdout)

    def test_missing_argument_returns_usage_failure(self) -> None:
        result = _run_python(VALIDATE_SCRIPT)

        self.assertEqual(result.returncode, 2)
        self.assertIn("usage:", result.stderr.lower())

    def test_absent_dependency_names_itself_and_the_runner(self) -> None:
        """Without a PEP 723-aware runner the script must say so, not traceback.

        `-S` drops site-packages, which is where the declared dependency lives,
        so this reproduces the plain-interpreter case without uninstalling
        anything. Exit 2 rather than 1, because a gate must not record a broken
        invocation as a policy failure.
        """
        result = subprocess.run(
            [sys.executable, "-S", str(VALIDATE_SCRIPT), str(SCRIPT_ROOT.parent)],
            check=False,
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("PyYAML is required", result.stderr)
        self.assertIn("uv run", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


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

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 1)
            self.assertIn("references/guide.md", result.stdout)
            self.assertIn("no such file ships with the skill", result.stdout)

    def test_missing_bare_path_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Run scripts/verify.sh before delivery.")

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 1)
            self.assertIn("scripts/verify.sh", result.stdout)

    def test_existing_reference_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the guide](references/guide.md).")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "guide.md").write_text("# Guide\n", encoding="utf-8")

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_anchor_resolves_to_the_file_it_points_into(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [part two](references/guide.md#two).")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "guide.md").write_text("# Guide\n", encoding="utf-8")

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_fenced_example_path_is_not_a_promise(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "```bash\ncat references/example-output.md\n```")

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_reference_outside_the_skill_directory_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [shared](../shared/references/x.md).")
            sibling = Path(temporary_directory) / "shared" / "references"
            sibling.mkdir(parents=True)
            (sibling / "x.md").write_text("# X\n", encoding="utf-8")

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 1)
            self.assertIn("leaves the skill directory", result.stdout)

    def test_external_url_is_not_checked(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(
                skill_directory,
                "See the [specification](https://agentskills.io/specification) and the [heading](#sample-skill).",
            )

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_unreadable_skill_md_reports_a_policy_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            skill_directory.mkdir()
            (skill_directory / "SKILL.md").write_bytes(b"---\nname: \xff\n---\n")

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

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

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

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

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_dangling_symlink_inside_the_skill_fails_as_missing(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the alias](references/alias.md).")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "alias.md").symlink_to("gone.md")

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 1)
            self.assertIn("no such file ships with the skill", result.stdout)

    def test_angle_bracket_destination_with_a_space_is_checked(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the guide](<references/my file.md>).")

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("references/my file.md", result.stdout)
            self.assertIn("no such file ships with the skill", result.stdout)

    def test_template_placeholder_destination_is_not_a_promise(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "List each area as [`<dir>/AGENTS.md`](<dir>/AGENTS.md) or [x](<path>.md).")

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_existing_angle_bracket_destination_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the guide](<references/my file.md#top>).")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "my file.md").write_text("# Guide\n", encoding="utf-8")

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_angle_bracket_destination_outside_the_skill_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [shared](<../shared notes.md>).")
            (Path(temporary_directory) / "shared notes.md").write_text("# X\n", encoding="utf-8")

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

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

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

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

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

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

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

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

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)

    def test_fenced_link_in_a_linked_markdown_file_is_not_a_promise(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Read [the guide](references/guide.md).")
            (skill_directory / "references").mkdir()
            (skill_directory / "references" / "guide.md").write_text(
                "```markdown\n[example](nowhere.md)\n```\n", encoding="utf-8"
            )

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)


class MetadataValueTests(unittest.TestCase):
    """Provenance fields must hold real strings; a YAML null is not a name or a license."""

    def _validate(self, **fields: str) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Body.", **fields)
            return _run_python(VALIDATE_SCRIPT, str(skill_directory))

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
    """Every placeholder the attribution template ships must fail a package that kept it."""

    TEMPLATE = skill_directory("skill-forge") / "assets" / "ATTRIBUTIONS.template.md"

    def _validate_attribution(self, text: str) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Body.")
            (skill_directory / "ATTRIBUTIONS.md").write_text(text, encoding="utf-8")
            return _run_python(VALIDATE_SCRIPT, str(skill_directory))

    def test_current_author_placeholder_fails(self) -> None:
        result = self._validate_attribution("# Attributions\n\n- Author: `<current-author>`\n")

        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("<current-author>", result.stdout)

    def test_every_template_placeholder_fails(self) -> None:
        placeholders = re.findall(r"<[^<>\n]+>", self.TEMPLATE.read_text(encoding="utf-8"))
        self.assertGreater(len(placeholders), 1)

        for placeholder in placeholders:
            with self.subTest(placeholder=placeholder):
                result = self._validate_attribution(f"# Attributions\n\n`{placeholder}`\n")

                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("scaffold placeholder", result.stdout)

    def test_prose_about_angle_brackets_in_the_skill_body_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            skill_directory = Path(temporary_directory) / "sample-skill"
            _write_skill(skill_directory, "Pass the address as `<URL>` and the writer as `<Author>`.")

            result = _run_python(VALIDATE_SCRIPT, str(skill_directory))

            self.assertEqual(result.returncode, 0, result.stdout)


def _load_init_module() -> ModuleType:
    """Import init-skill.py, whose hyphenated name rules out a plain import statement."""
    specification = importlib.util.spec_from_file_location("init_skill_under_test", INIT_SCRIPT)
    assert specification is not None and specification.loader is not None
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


def _frontmatter(skill_md: Path) -> dict[str, object]:
    return yaml.safe_load(skill_md.read_text(encoding="utf-8").split("---\n")[1])


class InitSkillFrontmatterTests(unittest.TestCase):
    AWKWARD_VALUES = (
        "Docs: Platform",
        "Smith # Co",
        '"Quoted" Name',
        "null",
        "- dash first",
        "back\\slash",
        "Ångström Ünïcode",
        "{braces}, [brackets]",
    )

    def test_awkward_author_and_license_round_trip(self) -> None:
        for value in self.AWKWARD_VALUES:
            with self.subTest(value=value), tempfile.TemporaryDirectory() as temporary_directory:
                result = _run_python(
                    INIT_SCRIPT,
                    "sample-skill",
                    "--path",
                    temporary_directory,
                    "--author",
                    value,
                    "--license",
                    value,
                )

                self.assertEqual(result.returncode, 0, result.stderr)
                frontmatter = _frontmatter(Path(temporary_directory) / "sample-skill" / "SKILL.md")
                self.assertEqual(frontmatter["metadata"]["author"], value)
                self.assertEqual(frontmatter["license"], value)

    def test_scaffold_with_an_awkward_author_passes_the_policy_scan_apart_from_its_placeholders(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            _run_python(
                INIT_SCRIPT,
                "sample-skill",
                "--path",
                temporary_directory,
                "--author",
                "Docs: Platform",
                "--license",
                "MIT",
            )

            result = _run_python(VALIDATE_SCRIPT, str(Path(temporary_directory) / "sample-skill"))

            self.assertNotIn("metadata.author", result.stdout)
            self.assertNotIn("cannot inspect local policy", result.stdout)

    def test_repo_local_scaffold_keeps_its_scope(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            result = _run_python(
                INIT_SCRIPT,
                "sample-skill",
                "--path",
                temporary_directory,
                "--author",
                "Docs: Platform",
                "--license",
                "MIT",
                "--scope",
                "repo-local",
                "--repository",
                "example/project",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            frontmatter = _frontmatter(Path(temporary_directory) / "sample-skill" / "SKILL.md")
            self.assertEqual(frontmatter["metadata"], {"author": "Docs: Platform", "scope": "repo-local"})


class InitSkillAtomicityTests(unittest.TestCase):
    """A refused or failed run leaves the disk as it found it, so a retry can succeed."""

    def setUp(self) -> None:
        self.init_module = _load_init_module()

    def _init(self, parent: Path, *, scope: str = "portable") -> tuple[Path | None, str]:
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), contextlib.redirect_stdout(io.StringIO()):
            created = self.init_module.init_skill("sample-skill", parent, "Test Author", "MIT", scope)
        return created, stderr.getvalue()

    def test_failed_write_leaves_no_directory_and_a_retry_succeeds(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            parent = Path(temporary_directory)
            with mock.patch.object(Path, "write_text", side_effect=OSError(28, "No space left on device")):
                created, stderr = self._init(parent)

            self.assertIsNone(created)
            self.assertFalse((parent / "sample-skill").exists())
            self.assertEqual(len(stderr.strip().splitlines()), 1, stderr)
            self.assertIn("No space left on device", stderr)
            retry, _ = self._init(parent)
            self.assertEqual(retry, (parent / "sample-skill").resolve())

    def test_failed_write_removes_only_the_directories_this_run_created(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            existing = Path(temporary_directory) / "existing"
            existing.mkdir()
            (existing / "keep.txt").write_text("keep\n", encoding="utf-8")
            with mock.patch.object(Path, "write_text", side_effect=OSError(28, "No space left on device")):
                created, _ = self._init(existing / "new" / "deeper")

            self.assertIsNone(created)
            self.assertEqual((existing / "keep.txt").read_text(encoding="utf-8"), "keep\n")
            self.assertFalse((existing / "new").exists())

    def test_failed_write_exits_nonzero_without_a_traceback(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            result_code: list[object] = []
            arguments = [
                "init-skill.py",
                "sample-skill",
                "--path",
                temporary_directory,
                "--author",
                "A",
                "--license",
                "MIT",
            ]
            stderr = io.StringIO()
            with (
                mock.patch.object(sys, "argv", arguments),
                mock.patch.object(Path, "write_text", side_effect=OSError(5, "Input/output error")),
                contextlib.redirect_stderr(stderr),
                self.assertRaises(SystemExit) as raised,
            ):
                self.init_module.main()
            result_code.append(raised.exception.code)

            self.assertEqual(result_code, [1])
            self.assertNotIn("Traceback", stderr.getvalue())

    @unittest.skipIf(os.name != "posix" or os.geteuid() == 0, "needs a POSIX permission check root bypasses")
    def test_unwritable_parent_reports_one_line_and_exits_one(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            parent = Path(temporary_directory) / "parent"
            parent.mkdir()
            parent.chmod(0o555)
            try:
                result = _run_python(
                    INIT_SCRIPT, "sample-skill", "--path", str(parent), "--author", "A", "--license", "MIT"
                )
            finally:
                parent.chmod(0o755)

            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(len(result.stderr.strip().splitlines()), 1, result.stderr)
            self.assertEqual(list(parent.iterdir()), [])

    def test_existing_target_directory_is_refused_and_left_untouched(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            target = Path(temporary_directory) / "sample-skill"
            target.mkdir()
            (target / "notes.txt").write_text("mine\n", encoding="utf-8")

            result = _run_python(
                INIT_SCRIPT, "sample-skill", "--path", temporary_directory, "--author", "A", "--license", "MIT"
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("skill directory already exists", result.stderr)
            self.assertEqual([entry.name for entry in target.iterdir()], ["notes.txt"])
            self.assertEqual((target / "notes.txt").read_text(encoding="utf-8"), "mine\n")

    def test_dangling_symlink_target_is_refused_and_left_untouched(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            target = Path(temporary_directory) / "sample-skill"
            target.symlink_to(Path(temporary_directory) / "gone")

            result = _run_python(
                INIT_SCRIPT, "sample-skill", "--path", temporary_directory, "--author", "A", "--license", "MIT"
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("skill directory already exists", result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertTrue(target.is_symlink())
            self.assertFalse((Path(temporary_directory) / "gone").exists())

    def test_unencodable_author_is_rejected_before_anything_is_created(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            parent = Path(temporary_directory)
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                created = self.init_module.init_skill("sample-skill", parent, "bad\udcff", "MIT", "portable")

            self.assertIsNone(created)
            self.assertEqual(list(parent.iterdir()), [])
            self.assertEqual(len(stderr.getvalue().strip().splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
