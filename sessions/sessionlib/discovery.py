"""Where session history lives, asked of the environment rather than derived from a path.

Each harness owns the answer to where its own data is. This module asks, in one place, and
fails closed naming the directory it tried — so a wrong answer surfaces as a stated path
rather than as an empty result that reads like "no sessions".
"""

from __future__ import annotations

import os
from pathlib import Path

import attrs


@attrs.frozen
class HistoryRoot:
    """A harness's history directory and whether it is actually there."""

    harness: str
    path: Path
    source: str

    @property
    def exists(self) -> bool:
        return self.path.is_dir()


def claude_root() -> HistoryRoot:
    """`CLAUDE_CONFIG_DIR/projects`, falling back to the documented default.

    The variable is what this machine sets; the fallback is what an unconfigured install
    uses. Both are named in the result so an empty run can say which one it looked in.
    """
    configured = os.environ.get("CLAUDE_CONFIG_DIR")
    if configured:
        return HistoryRoot("claude", Path(configured).expanduser() / "projects", "CLAUDE_CONFIG_DIR")
    return HistoryRoot("claude", Path.home() / ".claude" / "projects", "default")


def codex_root() -> HistoryRoot:
    """`CODEX_HOME/sessions`, falling back to the documented default.

    Both are named in the result for the same reason as the Claude side: an empty run must be
    able to say which directory it looked in.
    """
    configured = os.environ.get("CODEX_HOME")
    if configured:
        return HistoryRoot("codex", Path(configured).expanduser() / "sessions", "CODEX_HOME")
    return HistoryRoot("codex", Path.home() / ".codex" / "sessions", "default")


def omp_root() -> HistoryRoot:
    """`PI_CODING_AGENT_DIR/sessions`, falling back to the documented default.

    Oh-My-Pi reads that variable as its agent directory (`omp --help`, "Session storage
    directory"). It also moves the directory with `PI_CONFIG_DIR`, with `XDG_DATA_HOME` once
    `omp config migrate` has run, and with a named profile; none of those is followed here, so
    a machine using one needs `PI_CODING_AGENT_DIR` set to see its history.
    """
    configured = os.environ.get("PI_CODING_AGENT_DIR")
    if configured:
        return HistoryRoot("omp", Path(configured).expanduser() / "sessions", "PI_CODING_AGENT_DIR")
    return HistoryRoot("omp", Path.home() / ".omp" / "agent" / "sessions", "default")


def claude_session_files(root: HistoryRoot) -> list[Path]:
    """Main-session transcripts only.

    The `subagents/` path is the primary filter, because the `isSidechain` flag is not
    written by every version: some sessions carry it on every record, and others omit it
    entirely. The reader's flag check is the backstop for a layout
    change, not the thing that decides.
    """
    if not root.exists:
        return []
    return sorted(p for p in root.path.glob("*/*.jsonl") if "subagents" not in p.parts)


def claude_transcript_files(root: HistoryRoot) -> list[Path]:
    """Every transcript, subagents included, for the readers' context mode.

    Subagent transcripts sit below their parent session as `<session>/subagents/*.jsonl`.
    """
    if not root.exists:
        return []
    return sorted(root.path.rglob("*.jsonl"))


def codex_session_files(root: HistoryRoot) -> list[Path]:
    """Every rollout, at whatever depth Codex's date-partitioned layout puts it.

    Unlike the Claude side there is no path filter for subagents: Codex names those files the
    same way, and only the record inside identifies one. The reader drops them.
    """
    if not root.exists:
        return []
    return sorted(root.path.rglob("rollout-*.jsonl"))


def omp_session_files(root: HistoryRoot) -> list[Path]:
    """Main-session transcripts only, one level under each encoded-cwd folder.

    Oh-My-Pi keeps a subagent's transcript at `<encoded-cwd>/<session-stem>/<AgentId>.jsonl`, so
    the layout separates them and the reader's `session_init` check is the backstop. Sessions
    that omp's `gc` has compressed to `.jsonl.gz` are not read.
    """
    if not root.exists:
        return []
    return sorted(root.path.glob("*/*.jsonl"))


def skill_dirs() -> list[Path]:
    """Every directory an installed skill could be deployed into on this machine."""
    roots: list[Path] = []
    configured = os.environ.get("CLAUDE_CONFIG_DIR")
    roots.append(Path(configured).expanduser() / "skills" if configured else Path.home() / ".claude" / "skills")
    codex = os.environ.get("CODEX_HOME")
    roots.append(Path(codex).expanduser() / "skills" if codex else Path.home() / ".codex" / "skills")
    # The user-global folder Codex and Oh-My-Pi read.
    roots.append(Path.home() / ".agents" / "skills")
    return [root for root in roots if root.is_dir()]


# An installed skill normally sits one level under its root. A source tree that groups its
# skills by subject, mounted as a root, puts one a level deeper, so both depths are searched.
SKILL_MD_PATTERNS = ("*/SKILL.md", "*/*/SKILL.md")

# Codex ships its own bundled skills here. A session can genuinely use one, so they stay
# detectable — but they are not ours, and counting their silence against this setup is
# measuring the platform's catalogue.
PLATFORM_OWNED = (".system",)


def _is_platform_owned(skill_md: Path) -> bool:
    return any(part in PLATFORM_OWNED for part in skill_md.parts)


def _skill_names(roots: list[Path], *, include_platform: bool) -> frozenset[str]:
    """Skill names under `roots`. Roots are a parameter so that tests can set them."""
    names: set[str] = set()
    for root in roots:
        for pattern in SKILL_MD_PATTERNS:
            for skill_md in root.glob(pattern):
                if include_platform or not _is_platform_owned(skill_md):
                    names.add(skill_md.parent.name)
    return frozenset(names)


def installed_skill_names(roots: list[Path] | None = None) -> frozenset[str]:
    """Every skill name this machine could load — the **detection** vocabulary.

    A directory holding a SKILL.md is a skill. Platform-owned directories such as Codex's
    `.system` are included, because a session can genuinely use one and excluding them would
    under-report what happened.

    Use `owned_skill_names()` for any question about *this setup's* skills. Silence in a
    platform skill is not a finding about our descriptions.
    """
    return _skill_names(skill_dirs() if roots is None else roots, include_platform=True)


def owned_skill_names(roots: list[Path] | None = None) -> frozenset[str]:
    """Skills this setup is answerable for — the **reporting** denominator.

    Excludes platform-owned directories. Otherwise the report would list
    Codex's own bundled skills as silent, which reads as so many description defects.
    """
    return _skill_names(skill_dirs() if roots is None else roots, include_platform=False)


def repo_of(cwd: str | None) -> str:
    """Attribute a session to a repository by walking up to a Git work tree.

    Containment only: a directory is the repo it sits inside, never one that merely shares
    its basename. Matching on name would pull an unrelated `backend` or `app` into a run.
    Returns `(none)` for work outside any repository, which is still real work and is
    counted rather than dropped.
    """
    if not cwd:
        return "(none)"
    root = work_tree_root(Path(cwd).expanduser())
    return root.name if root is not None else "(none)"


def work_tree_root(path: Path) -> Path | None:
    """The nearest Git work tree at or above `path`, or None outside any repository."""
    for candidate in (path, *path.parents):
        if _is_work_tree(candidate):
            return candidate
    return None


def _is_work_tree(candidate: Path) -> bool:
    """Whether `.git` is a real repository rather than a directory that happens to be named so.

    An empty `/tmp/.git`, for example, would otherwise attribute
    every session run under `/tmp` to a repository called `tmp`. A work tree has a `HEAD`;
    a worktree or submodule checkout has `.git` as a file pointing elsewhere.
    """
    dot_git = candidate / ".git"
    if dot_git.is_file():
        return True
    return (dot_git / "HEAD").is_file()


def installed_skill_mtimes() -> dict[str, float]:
    """When each deployed skill's `SKILL.md` last changed, as a POSIX timestamp.

    An installer that leaves an unchanged file alone keeps its mtime at the last real content
    change. That makes it a usable proxy for "when was this skill last rewritten" — good enough to say
    whether a skill has had any opportunity to fire, which is the question it answers here.
    Not good enough to date a skill's original installation, and it is not used for that.
    """
    mtimes: dict[str, float] = {}
    for root in skill_dirs():
        for pattern in SKILL_MD_PATTERNS:
            for skill_md in root.glob(pattern):
                try:
                    stamp = skill_md.stat().st_mtime
                except OSError:
                    continue
                name = skill_md.parent.name
                # Deployed to several agents; the most recent change is the one that
                # decides whether older sessions could have used the current version.
                mtimes[name] = max(mtimes.get(name, 0.0), stamp)
    return mtimes
