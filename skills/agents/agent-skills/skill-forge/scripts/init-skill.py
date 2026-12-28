#!/usr/bin/env python3
"""Create a minimal, provenance-aware Agent Skill scaffold.

Standard library only, so the script runs from its deployed location with
nothing around it but its own package. Git is consulted for a default author and
its absence is handled; the target directory always arrives as an argument.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def discover_author() -> str | None:
    """Return the Git-configured author without inventing a fallback identity.

    Returns:
        The ``git config user.name`` value, or None when Git is unavailable or
        the name is unset. A missing author is the caller's decision to report.
    """
    try:
        result = subprocess.run(
            ["git", "config", "user.name"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout.strip() or None


def yaml_quote(value: str) -> str:
    """Return ``value`` as a YAML double-quoted scalar that parses back to the same string.

    Always quoting keeps a value such as ``Docs: Platform``, ``null``, or ``a # b``
    from being read as syntax or as another type. Control characters, line
    separators, and other unprintable characters become escapes, so the scalar
    stays on one line.
    """
    pieces = ['"']
    for character in value:
        if character in '"\\':
            pieces.append("\\" + character)
        elif character.isprintable() and character not in "\u0085\u2028\u2029":
            pieces.append(character)
        elif ord(character) <= 0xFFFF:
            pieces.append(f"\\u{ord(character):04x}")
        else:
            pieces.append(f"\\U{ord(character):08x}")
    pieces.append('"')
    return "".join(pieces)


def render_skill(
    skill_name: str,
    author: str,
    license_id: str,
    scope: str,
    repository: str | None,
) -> str:
    """Return a minimal scaffold for the selected portability scope.

    Args:
        skill_name: Validated skill name, used as both directory and title source.
        author: Current author recorded in ``metadata.author``.
        license_id: Identifier for the specification's top-level ``license`` field.
        scope: Either ``portable`` or ``repo-local``.
        repository: Repository the skill serves; required when scope is repo-local.

    Returns:
        The SKILL.md text, still carrying its scaffold placeholders. Author and
        license are quoted YAML scalars, so any string round-trips.
    """
    metadata = f"  author: {yaml_quote(author)}\n"
    opening = "[TODO: State the skill's purpose and essential instructions.]"
    if scope == "repo-local":
        metadata += "  scope: repo-local\n"
        opening = (
            f"This skill serves the {repository} repository.\n\n[TODO: State its purpose and essential instructions.]"
        )

    title = " ".join(word.capitalize() for word in skill_name.split("-"))
    return f"""---
name: {skill_name}
description: "[TODO: State what the skill does and when to use it.]"
license: {yaml_quote(license_id)}
metadata:
{metadata}---

# {title}

{opening}

## Before Delivery

- [ ] Replace every scaffold placeholder.
- [ ] Run `skills-ref validate` and the target repository's applicable checks.
"""


def init_skill(
    skill_name: str,
    path: str | Path,
    author: str,
    license_id: str,
    scope: str,
    repository: str | None = None,
) -> Path | None:
    """Create the skill directory and SKILL.md.

    Args:
        skill_name: Requested skill name; rejected unless it matches the
            specification's lowercase, single-hyphen form within 64 characters.
        path: Parent directory that will receive the new skill directory.
        author: Current author recorded in ``metadata.author``.
        license_id: Identifier for the specification's top-level ``license`` field.
        scope: Either ``portable`` or ``repo-local``.
        repository: Repository the skill serves; required when scope is repo-local.

    Returns:
        The created skill directory, or None after reporting the failure on stderr.
        An existing directory is never overwritten.
    """
    if not NAME_RE.fullmatch(skill_name) or len(skill_name) > 64:
        print(
            "Error: skill name must be 1-64 lowercase letters, digits, and single "
            "hyphens, with no leading or trailing hyphen.",
            file=sys.stderr,
        )
        return None
    if scope == "repo-local" and not repository:
        print("Error: --repository is required with --scope repo-local.", file=sys.stderr)
        return None

    skill_dir = Path(path).resolve() / skill_name
    # A dangling symlink does not "exist" but still occupies the name.
    if skill_dir.exists() or skill_dir.is_symlink():
        print(f"Error: skill directory already exists: {skill_dir}", file=sys.stderr)
        return None

    # Validate and render before touching the disk, so bad input cannot leave a partial scaffold.
    # A lone surrogate, which undecodable command-line bytes become, is not valid in a YAML document.
    for value in (author, license_id, repository or ""):
        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            print("Error: author, license, and repository must be valid UTF-8 text.", file=sys.stderr)
            return None
    content = render_skill(skill_name, author, license_id, scope, repository)

    missing_directories: list[Path] = []
    probe = skill_dir
    while not probe.exists():
        missing_directories.append(probe)
        probe = probe.parent
    missing_directories.reverse()
    created_directories: list[Path] = []
    skill_md = skill_dir / "SKILL.md"
    try:
        for directory in missing_directories:
            directory.mkdir()
            created_directories.append(directory)
        skill_md.write_text(content, encoding="utf-8")
    except OSError as error:
        _remove_created(created_directories, skill_md)
        print(f"Error: cannot create skill at {skill_dir}: {error}", file=sys.stderr)
        return None
    print(f"Skill '{skill_name}' initialized at {skill_dir}")
    return skill_dir


def _remove_created(directories: list[Path], skill_md: Path) -> None:
    """Undo a failed scaffold, removing only what this run created.

    ``rmdir`` refuses a non-empty directory, so anything another process added
    meanwhile survives, and a directory that already existed is never in the list.
    """
    if skill_md.parent in directories:
        skill_md.unlink(missing_ok=True)
    for directory in reversed(directories):
        try:
            directory.rmdir()
        except OSError:
            break


def main() -> None:
    """Resolve the author, scaffold the skill, and exit 1 on any failure."""
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Exit status: 0 created, 1 refused. Nothing is overwritten.",
    )
    parser.add_argument(
        "skill_name",
        help="1-64 lowercase letters, digits and single hyphens; also the directory name",
    )
    parser.add_argument(
        "--path",
        required=True,
        help="parent directory to create the skill directory in",
    )
    parser.add_argument(
        "--author",
        help="author recorded in metadata.author; defaults to git config user.name",
    )
    parser.add_argument(
        "--license",
        dest="license_id",
        required=True,
        help="identifier for the specification's top-level license field, such as MIT",
    )
    parser.add_argument(
        "--scope",
        choices=("portable", "repo-local"),
        default="portable",
        help="portable omits metadata.scope; repo-local sets it and needs --repository",
    )
    parser.add_argument("--repository", help="repository name; required for repo-local skills")
    args = parser.parse_args()

    author = args.author or discover_author()
    if not author:
        print(
            "Error: no author. Pass --author or set git config user.name.",
            file=sys.stderr,
        )
        sys.exit(1)

    result = init_skill(
        args.skill_name,
        args.path,
        author,
        args.license_id,
        args.scope,
        args.repository,
    )
    sys.exit(0 if result else 1)


if __name__ == "__main__":
    main()
