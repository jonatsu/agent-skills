"""Behavioral tests for writing-changelogs' collect-release-material.sh against throwaway Git repositories."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from skill_locator import skill_directory

SCRIPT = skill_directory("writing-changelogs") / "scripts" / "collect-release-material.sh"

EXIT_NOT_A_REPOSITORY = 2
EXIT_USAGE = 64

# Set by git while a hook runs; left in place, they would send the fixture's commands to the real repository.
REPOSITORY_LOCATION_VARIABLES = frozenset({"GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE"})

COMMIT_DATE = "2026-03-04T12:00:00Z"
GIT_ENV = {
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "Fixture Author",
    "GIT_AUTHOR_EMAIL": "author@example.com",
    "GIT_COMMITTER_NAME": "Fixture Author",
    "GIT_COMMITTER_EMAIL": "author@example.com",
    "GIT_AUTHOR_DATE": COMMIT_DATE,
    "GIT_COMMITTER_DATE": COMMIT_DATE,
}


def _environment() -> dict[str, str]:
    """Return the process environment with fixed identities and without variables that point git at another repository."""
    inherited = {key: value for key, value in os.environ.items() if key not in REPOSITORY_LOCATION_VARIABLES}
    return {**inherited, **GIT_ENV}


def _git(repo: Path, *args: str) -> str:
    env = _environment()
    result = subprocess.run(
        ["git", "-C", str(repo), "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args],
        check=True,
        capture_output=True,
        text=True,
        env=env,
    )
    return result.stdout.strip()


def _commit(repo: Path, filename: str, subject: str) -> None:
    _ = (repo / filename).write_text(subject + "\n", encoding="utf-8")
    _git(repo, "add", filename)
    _git(repo, "commit", "-q", "-m", subject)


def _new_repository() -> Path:
    repo = Path(tempfile.mkdtemp())
    _git(repo, "init", "-q", "-b", "main")
    return repo


def _section(stdout: str, title: str) -> list[str]:
    """Return the lines under `=== title ===`, up to the next blank line."""
    lines = stdout.splitlines()
    start = lines.index(f"=== {title} ===") + 1
    end = start
    while end < len(lines) and lines[end]:
        end += 1
    return lines[start:end]


@unittest.skipUnless(shutil.which("git"), "needs git")
class CollectReleaseMaterialTests(unittest.TestCase):
    """The script prints the range's material, never changes the repository, and rejects bad input with a status."""

    repo: Path
    head: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.repo = _new_repository()
        _commit(cls.repo, "a.txt", "feat: initial release")
        _git(cls.repo, "tag", "v1.0.0")
        _commit(cls.repo, "b.txt", "feat: add stream()")
        _git(cls.repo, "checkout", "-q", "-b", "sessions")
        _commit(cls.repo, "c.txt", "fix: handle expired sessions")
        _git(cls.repo, "checkout", "-q", "main")
        _git(cls.repo, "merge", "-q", "--no-ff", "-m", "Merge pull request #7 from acme/sessions", "sessions")
        _commit(cls.repo, "d.txt", "feat(api)!: reject payloads over 1 MB")
        _commit(cls.repo, "e.txt", "chore: remove support for Node 18")
        _git(cls.repo, "tag", "v1.1.0")
        _commit(cls.repo, "f.txt", "docs: explain retries")
        cls.head = _git(cls.repo, "rev-parse", "HEAD")

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.repo)

    def _run(self, *args: str, repo: Path | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(SCRIPT), "--repo", str(repo or self.repo), *args],
            check=False,
            capture_output=True,
            text=True,
            env=_environment(),
        )

    def test_default_range_starts_at_the_latest_tag_before_head(self) -> None:
        result = self._run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(_section(result.stdout, "RANGE")[0], "v1.1.0..HEAD")
        commits = _section(result.stdout, "COMMITS (oldest first)")
        self.assertEqual(len(commits), 1)
        self.assertIn("docs: explain retries", commits[0])

    def test_tagged_end_of_range_starts_at_the_previous_tag(self) -> None:
        result = self._run("--to", "v1.1.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(_section(result.stdout, "RANGE")[0], "v1.0.0..v1.1.0")
        commits = "\n".join(_section(result.stdout, "COMMITS (oldest first)"))
        self.assertIn("feat: add stream()", commits)
        self.assertNotIn("feat: initial release", commits)
        self.assertNotIn("docs: explain retries", commits)

    def test_merge_subjects_list_pull_requests(self) -> None:
        result = self._run("--from", "v1.0.0", "--to", "v1.1.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        merges = _section(result.stdout, "MERGE SUBJECTS (pull requests)")
        self.assertEqual(len(merges), 1)
        self.assertIn("Merge pull request #7", merges[0])

    def test_breaking_section_lists_bang_marker_and_removal_commits_only(self) -> None:
        result = self._run("--from", "v1.0.0", "--to", "v1.1.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        breaking = "\n".join(_section(result.stdout, "COMMITS MENTIONING BREAKING CHANGES"))
        self.assertIn("feat(api)!: reject payloads over 1 MB", breaking)
        self.assertIn("remove support for Node 18", breaking)
        self.assertNotIn("add stream()", breaking)

    def test_changed_files_cover_exactly_the_range(self) -> None:
        result = self._run("--from", "v1.0.0", "--to", "v1.1.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        files = sorted(line.split("\t")[1] for line in _section(result.stdout, "CHANGED FILES"))
        self.assertEqual(files, ["b.txt", "c.txt", "d.txt", "e.txt"])

    def test_repository_without_tags_covers_the_whole_history(self) -> None:
        repo = _new_repository()
        self.addCleanup(shutil.rmtree, repo)
        _commit(repo, "first.txt", "feat: first")
        _commit(repo, "second.txt", "feat: second")
        result = self._run(repo=repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            _section(result.stdout, "RANGE"),
            ["HEAD", "from: start of history", "to:   HEAD (2026-03-04)", "commits: 2"],
        )
        files = sorted(line.split("\t")[1] for line in _section(result.stdout, "CHANGED FILES"))
        self.assertEqual(files, ["first.txt", "second.txt"])

    def test_running_the_script_leaves_the_repository_unchanged(self) -> None:
        result = self._run("--from", "v1.0.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(_git(self.repo, "rev-parse", "HEAD"), self.head)
        self.assertEqual(_git(self.repo, "status", "--porcelain"), "")

    def test_help_prints_usage_and_succeeds(self) -> None:
        result = self._run("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Usage:", result.stdout)

    def test_directory_that_is_not_a_repository_fails_with_status_two(self) -> None:
        with tempfile.TemporaryDirectory() as plain:
            result = self._run(repo=Path(plain))
        self.assertEqual(result.returncode, EXIT_NOT_A_REPOSITORY)
        self.assertIn("not a git repository", result.stderr)

    def test_unknown_ref_fails_with_status_64(self) -> None:
        result = self._run("--from", "no-such-tag")
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("unknown ref: no-such-tag", result.stderr)

    def test_ref_that_looks_like_an_option_fails_with_status_64(self) -> None:
        result = self._run("--from", "--output=should-not-exist")
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("must not start with a dash", result.stderr)
        self.assertFalse((self.repo / "should-not-exist").exists())

    def test_unknown_argument_fails_with_status_64(self) -> None:
        result = self._run("--bogus")
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("unknown argument: --bogus", result.stderr)

    def test_option_without_a_value_fails_with_status_64(self) -> None:
        result = self._run("--from")
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("--from needs a value", result.stderr)


if __name__ == "__main__":
    unittest.main()
