"""The renames that fold a skill's former names into its current one."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from sessionlib import renames

BODY = "".join(f"Step {number} of the skill.\n" for number in range(20))


def git(repository: Path, *arguments: str) -> None:
    identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
    subprocess.run(
        ["git", "-C", str(repository), *identity, "-c", "commit.gpgsign=false", *arguments],
        check=True,
        capture_output=True,
    )


def commit(repository: Path) -> None:
    git(repository, "add", "--all")
    git(repository, "commit", "--no-verify", "-m", "change")


def add_skill(repository: Path, folder: str, body: str = BODY) -> None:
    path = repository / folder / "SKILL.md"
    path.parent.mkdir(parents=True)
    path.write_text(body, encoding="utf-8")
    commit(repository)


def move_skill(repository: Path, old: str, new: str) -> None:
    (repository / new).parent.mkdir(parents=True, exist_ok=True)
    (repository / old).rename(repository / new)
    commit(repository)


@pytest.fixture
def repository(tmp_path: Path) -> Path:
    path = tmp_path / "skills-repo"
    path.mkdir()
    git(path, "init")
    return path


def test_history_follows_a_chain_and_ignores_a_move_between_groups(repository: Path) -> None:
    add_skill(repository, "writing/first")
    move_skill(repository, "writing/first", "writing/second")
    move_skill(repository, "writing/second", "docs/second")
    move_skill(repository, "docs/second", "docs/third")
    assert renames.from_history(repository) == {"first": "third", "second": "third"}


def test_a_former_name_used_by_a_new_skill_is_current_again(repository: Path) -> None:
    add_skill(repository, "notes")
    move_skill(repository, "notes", "ledger")
    add_skill(repository, "notes", "Something else entirely.\n")
    assert renames.from_history(repository) == {}


def test_a_history_without_skills_is_refused(repository: Path) -> None:
    """An empty answer would read as "nothing was renamed", which is a different fact."""
    (repository / "README.md").write_text("No skills here.\n", encoding="utf-8")
    commit(repository)
    with pytest.raises(renames.HistoryUnavailableError, match="no SKILL.md"):
        renames.from_history(repository)


def test_a_shallow_clone_is_refused(repository: Path, tmp_path: Path) -> None:
    add_skill(repository, "first")
    move_skill(repository, "first", "second")
    shallow = tmp_path / "shallow"
    git(tmp_path, "clone", "--depth=1", repository.as_uri(), str(shallow))
    with pytest.raises(renames.HistoryUnavailableError, match="shallow"):
        renames.from_history(shallow)


def test_a_chain_of_renames_ends_at_the_current_name() -> None:
    assert renames.resolve({"a": "b", "b": "c"}) == {"a": "c", "b": "c"}


def test_a_loop_of_renames_is_refused() -> None:
    with pytest.raises(ValueError, match="loop"):
        renames.resolve({"a": "b", "b": "a"})


def test_the_shipped_list_resolves() -> None:
    assert renames.resolve(renames.listed())
