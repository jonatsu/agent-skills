"""Discovery: skill sets, repository attribution, and session-file selection.

Each test calls the real function. One that repeats the implementation's loop and asserts on its
own copy would pass with the function deleted.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from sessionlib import discovery


def skill(root: Path, *parts: str) -> None:
    directory = root.joinpath(*parts)
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "SKILL.md").write_text("---\nname: x\n---\n", encoding="utf-8")


def test_a_platform_skill_is_detectable_but_not_ours(tmp_path: Path) -> None:
    """Codex's bundled skills must not be listed as skills of ours that never fire.

    They must stay detectable — a session can genuinely use `imagegen` — while leaving the
    denominator, because their silence says nothing about descriptions we wrote.
    """
    root = tmp_path / "skills"
    skill(root, "ours")
    skill(root, ".system", "imagegen")

    assert discovery.installed_skill_names([root]) == {"ours", "imagegen"}
    assert discovery.owned_skill_names([root]) == {"ours"}


def test_a_domain_nested_skill_is_found_at_either_depth(tmp_path: Path) -> None:
    """Deployment is flat but the source tree nests by domain, so both shapes must resolve."""
    root = tmp_path / "skills"
    skill(root, "flat")
    skill(root, "domain", "nested")
    assert discovery.owned_skill_names([root]) == {"flat", "nested"}


def test_a_directory_without_a_skill_md_is_not_a_skill(tmp_path: Path) -> None:
    root = tmp_path / "skills"
    (root / "empty").mkdir(parents=True)
    assert discovery.owned_skill_names([root]) == frozenset()


def test_no_roots_finds_nothing_rather_than_falling_back() -> None:
    """An explicit empty list means empty, not "go look at the machine"."""
    assert discovery.owned_skill_names([]) == frozenset()


def test_an_empty_dot_git_is_not_a_repository(tmp_path: Path) -> None:
    """The defect: an empty `/tmp/.git` attributed every `/tmp` session to a repo named `tmp`.

    A directory named `.git` is not a work tree. `HEAD` is what makes it one.
    """
    fake = tmp_path / "notarepo"
    (fake / ".git").mkdir(parents=True)
    assert discovery.repo_of(str(fake)) == "(none)"


def test_a_real_work_tree_is_attributed_to_its_root(tmp_path: Path) -> None:
    repo = tmp_path / "myrepo"
    (repo / ".git").mkdir(parents=True)
    (repo / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    nested = repo / "src" / "deep"
    nested.mkdir(parents=True)
    assert discovery.repo_of(str(nested)) == "myrepo"


def test_a_worktree_or_submodule_git_file_counts(tmp_path: Path) -> None:
    """`.git` as a *file* is the worktree and submodule form, and is a real work tree."""
    repo = tmp_path / "linked"
    repo.mkdir()
    (repo / ".git").write_text("gitdir: /elsewhere/.git/worktrees/linked\n", encoding="utf-8")
    assert discovery.repo_of(str(repo)) == "linked"


def test_work_outside_any_repository_is_kept_not_dropped(tmp_path: Path) -> None:
    """Dropping it would bias the global figure toward repository work specifically."""
    loose = tmp_path / "loose"
    loose.mkdir()
    assert discovery.repo_of(str(loose)) == "(none)"


def test_subagent_transcripts_are_excluded_by_path(tmp_path: Path) -> None:
    """The directory is the primary filter; `isSidechain` is not written by every session."""
    projects = tmp_path / "projects"
    (projects / "proj").mkdir(parents=True)
    (projects / "proj" / "main.jsonl").write_text("{}", encoding="utf-8")
    sub = projects / "proj" / "subagents"
    sub.mkdir()
    (sub / "agent-1.jsonl").write_text("{}", encoding="utf-8")

    root = discovery.HistoryRoot("claude", projects, "test")
    found = [p.name for p in discovery.claude_session_files(root)]
    assert found == ["main.jsonl"]


@pytest.mark.parametrize("variable", ["CLAUDE_CONFIG_DIR", "CODEX_HOME"])
def test_a_configured_home_is_honoured_and_reported(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, variable: str
) -> None:
    """The source travels with the path so a "no history" message can say where it looked."""
    monkeypatch.setenv(variable, str(tmp_path))
    root = discovery.claude_root() if variable == "CLAUDE_CONFIG_DIR" else discovery.codex_root()
    assert root.path.is_relative_to(tmp_path)
    assert root.source == variable


def test_skill_dirs_follows_the_configured_homes(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    claude = tmp_path / "c"
    codex = tmp_path / "x"
    skill(claude / "skills", "one")
    skill(codex / "skills", "two")
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(claude))
    monkeypatch.setenv("CODEX_HOME", str(codex))
    # The shared ~/.agents/skills root follows HOME, so keep the real one out of the result.
    monkeypatch.setenv("HOME", str(tmp_path))
    assert discovery.owned_skill_names() == {"one", "two"}
