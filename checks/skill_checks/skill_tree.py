"""Find skill packages and their files under a skills tree.

This module answers which directories under given roots are packages and which files belong to each, for the
checks that read package contents. `catalog` answers a different question, which skills are deployable, and owns
the file name and the excluded top-level directories both share. A fixture skill under `evals/fixtures/` is
outside the catalog but is still a package here.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from pathlib import Path

from skill_checks.catalog import EXCLUDED_TOP_LEVEL, SKILL_FILE_NAME
from skill_checks.git_index import candidate_files

# Directories never holding packages to check: version control and tool caches.
IGNORED_DIRECTORY_NAMES = frozenset(
    {".git", "__pycache__", ".venv", "node_modules", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
)


def skill_packages(roots: Sequence[Path]) -> tuple[Path, ...]:
    """Return every directory under `roots` that holds a `SKILL.md`, outermost first.

    A package nested inside another package is not a separate package: its files belong to the outer one.
    """
    found: list[Path] = []
    for root in roots:
        for skill_file in candidate_files(root, SKILL_FILE_NAME):
            package = skill_file.parent
            relative = package.relative_to(root).parts
            if _is_ignored(package, root) or (relative[:1] and relative[0] in EXCLUDED_TOP_LEVEL):
                continue
            if any(package.is_relative_to(outer) for outer in found):
                continue
            found.append(package)
    return tuple(found)


def package_files(package: Path) -> Iterator[Path]:
    """Yield every regular file inside one package that Git tracks or has staged, in a stable order."""
    for path in candidate_files(package, "*"):
        if path.is_file() and not path.is_symlink() and not _is_ignored(path, package):
            yield path


def _is_ignored(path: Path, root: Path) -> bool:
    return any(part in IGNORED_DIRECTORY_NAMES for part in path.relative_to(root).parts)
