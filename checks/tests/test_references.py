"""Planted references that the outside-reference check must reject or accept."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from skill_checks.outside_references import check_packages


def make_package(root: Path, name: str, files: dict[str, str]) -> Path:
    package = root / "group" / name
    package.mkdir(parents=True)
    (package / "SKILL.md").write_text(f"---\nname: {name}\n---\n", "utf-8")
    for relative, text in files.items():
        path = package / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, "utf-8")
    return package


@pytest.mark.parametrize(
    ("relative", "text"),
    [
        ("references/a.md", "See [other](../../other/SKILL.md).\n"),
        ("references/a.md", "![diagram](../../../shared.png)\n"),
        ("references/a.md", "[ref]: ../../other/references/x.md\n"),
        ("references/a.md", "See [abs](/home/someone/repo/file.md).\n"),
        ("references/a.md", "See [home](~/repo/file.md).\n"),
        ("references/a.md", "See [url](file:///etc/hosts).\n"),
        ("scripts/run.py", "ROOT = Path(__file__).parent.parent.parent\n"),
        ("scripts/run.py", "ROOT = Path(__file__).resolve().parents[2]\n"),
        ("scripts/run.sh", 'source "$(dirname "$0")/../../other/lib.sh"\n'),
        ("scripts/run.py", 'LIB = HERE / "../../other/lib.py"\n'),
        ("references/a.md", "See [missing](missing.md).\n"),
        ("references/a.md", "See [missing](../scripts/gone.py#main).\n"),
        ("SKILL.md", "---\nname: skill\n---\nRead [it](references/absent.md).\n"),
    ],
)
def test_a_reference_out_of_the_package_fails(tmp_path: Path, relative: str, text: str) -> None:
    make_package(tmp_path, "skill", {relative: text})

    assert len(check_packages((tmp_path,))) == 1


@pytest.mark.parametrize(
    ("relative", "text"),
    [
        ("references/a.md", "See [up](../SKILL.md#usage) and [dir](../references/).\n"),
        ("references/a.md", "See [spaced](my%20notes.md).\n"),
        ("assets/README.template.md", "See [licence](LICENSE) and [guide](CONTRIBUTING.md).\n"),
        ("references/a.md", "See [site](https://example.com/x) and [anchor](#top).\n"),
        ("references/a.md", "```\n[not a link](../../../x.md)\n```\n"),
        ("ATTRIBUTIONS.md", "Drew on docs/research/elsewhere/notes.md in another repository.\n"),
        ("scripts/run.py", "ROOT = Path(__file__).parent.parent\n"),
        ("scripts/run.py", 'DATA = HERE / "../references/data.md"\n'),
    ],
)
def test_a_reference_inside_the_package_or_plain_prose_passes(tmp_path: Path, relative: str, text: str) -> None:
    make_package(tmp_path, "skill", {relative: text, "references/my notes.md": "Notes.\n"})

    assert check_packages((tmp_path,)) == ()


def test_a_shorter_fence_inside_a_longer_one_does_not_close_it(tmp_path: Path) -> None:
    text = "````markdown\n```\n[not a link](../../../x.md)\n```\n````\n"
    make_package(tmp_path, "skill", {"references/a.md": text})

    assert check_packages((tmp_path,)) == ()


def test_a_closing_fence_with_an_info_string_does_not_close(tmp_path: Path) -> None:
    text = "```\n```text\n[not a link](../../../x.md)\n```\n"
    make_package(tmp_path, "skill", {"references/a.md": text})

    assert check_packages((tmp_path,)) == ()


def test_a_code_span_naming_another_package_file_fails(tmp_path: Path) -> None:
    make_package(tmp_path, "other", {"references/x.md": "Other.\n"})
    make_package(tmp_path, "skill", {"SKILL.md": "---\nname: skill\n---\n| `../other/references/x.md` | When |\n"})

    assert len(check_packages((tmp_path,))) == 1


def test_a_code_span_inside_the_package_or_to_nothing_passes(tmp_path: Path) -> None:
    make_package(
        tmp_path,
        "skill",
        {
            "references/a.md": "Fill `../assets/t.md`, or clone to `../<repo>-worktrees/main`.\n",
            "assets/t.md": "Template.\n",
        },
    )

    assert check_packages((tmp_path,)) == ()


def test_a_working_copy_under_scratch_is_not_checked(tmp_path: Path) -> None:
    scratch = tmp_path / ".scratch" / "research"
    scratch.mkdir(parents=True)
    make_package(scratch, "upstream", {"references/a.md": "See [other](../../other/SKILL.md).\n"})

    assert check_packages((tmp_path,)) == ()


def git(root: Path, *arguments: str) -> None:
    subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)


def test_a_link_to_an_unstaged_file_fails_until_it_is_staged(tmp_path: Path) -> None:
    package = make_package(tmp_path, "skill", {"SKILL.md": "---\nname: skill\n---\nRead [it](references/new.md).\n"})
    git(tmp_path, "init", "--quiet")
    git(tmp_path, "add", "group/skill/SKILL.md")
    (package / "references").mkdir()
    (package / "references" / "new.md").write_text("New.\n", "utf-8")

    violations = check_packages((tmp_path,))

    assert [(violation.reference, violation.reason) for violation in violations] == [
        ("references/new.md", "target is not tracked by Git")
    ]

    git(tmp_path, "add", "group/skill/references/new.md")

    assert check_packages((tmp_path,)) == ()


def test_a_link_to_a_directory_needs_a_tracked_file_inside_it(tmp_path: Path) -> None:
    package = make_package(tmp_path, "skill", {"SKILL.md": "---\nname: skill\n---\nSee [the folder](references/).\n"})
    git(tmp_path, "init", "--quiet")
    git(tmp_path, "add", "group/skill/SKILL.md")
    (package / "references").mkdir()
    (package / "references" / "new.md").write_text("New.\n", "utf-8")

    assert [violation.reason for violation in check_packages((tmp_path,))] == ["target is not tracked by Git"]

    git(tmp_path, "add", "group/skill/references/new.md")

    assert check_packages((tmp_path,)) == ()
