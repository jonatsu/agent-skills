---
name: python-style
description: "Writes, reviews, and organizes Python code by one set of preferences, from a single script to a large package. Use when writing, changing, or reviewing Python code, including small scripts, when building a command-line program in Python, when deciding where modules, packages, tests, and entry points go, or when an import is circular. Not for project tooling and dependencies (python-project-tooling), type-checker problems (python-typing), validation and exception design (python-error-handling), asyncio (python-async), threads and processes (python-parallelism), writing tests (python-testing), or choosing an application's architecture (architecture-styles)."
license: MIT
metadata:
  author: Joonas Onatsu
---

# Python style

**In an existing project, follow its conventions first,** including in new files. Keep its command-line library, value
types, docstring style, logging, and layout. Use the preferences below in new projects, and for choices that the project
has not made. If a task needs something else, change only that part, and tell the user.

**If the task is a review,** first read the last section, "How to tell a defect from a preference".

## Preferences for new code

- **Typer** for a proper command that people call, and **`argparse`** for a script with a few arguments. Section
  "Command-line programs" says how to tell them apart.
- **Frozen `attrs` classes** for values with fixed fields, not plain dictionaries or tuples. Use a frozen dataclass only
  if the code has no other third-party dependency.
- **Google-style docstrings** for every public module, class, and function.
- **Annotations** on all parameters and return values, including `-> None`.
- **A thin command function.** Other functions read the input and make the decisions.

Keep these choices if Typer or `attrs` is not installed, because the user can install it later. Add it to the
dependencies and try to install it. If that fails, such as without a network, still write the code with it, test the
parts that run without it, and say in your reply what you could not run.

This module of a small command `playlist` shows them together. Copy its structure, not its subject. In a larger package,
`Track` and the two functions below it stand in a module of their own:

```python
"""Command line of `playlist`, which finds tracks that are too long."""

import json
from pathlib import Path
from typing import Annotated

import typer
from attrs import frozen

app = typer.Typer()


@frozen
class Track:
    """One track of a playlist."""

    title: str
    seconds: int


def read_tracks(path: Path) -> list[Track]:
    """Read the tracks from a JSON file.

    Raises:
        KeyError: An entry has no `title` or no `seconds`.
    """
    entries = json.loads(path.read_text(encoding="utf-8"))
    return [Track(title=entry["title"], seconds=entry["seconds"]) for entry in entries]


def select_long_tracks(tracks: list[Track], max_seconds: int) -> list[Track]:
    """Select the tracks that are longer than a limit.

    Args:
        tracks: Tracks to check.
        max_seconds: Longest allowed length. A track of exactly this length is allowed.

    Returns:
        The tracks above the limit, in their original order.
    """
    return [track for track in tracks if track.seconds > max_seconds]


@app.command()
def main(
    playlist: Path,
    max_seconds: Annotated[int, typer.Option(help="Longest allowed length in seconds.")] = 300,
) -> None:
    """List the tracks of a playlist that are too long."""
    for track in select_long_tracks(read_tracks(playlist), max_seconds):
        print(f"{track.seconds} {track.title}")

```

A package lists its dependencies in `pyproject.toml`. A single script lists them in a `# /// script` block at its top,
which only a runner such as `uv run <script>` reads. Plain `python` ignores it.

## Command-line programs

- **Use Typer for a proper command:** people call it by its own name, with flags, `--help`, or subcommands, such as
  `playlist check --max-seconds 300`.
- **Use `argparse` for a script:** somebody or a program starts the file by its path, and it does one job with a few
  arguments, such as `python convert.py tracks.csv tracks.json`. Without arguments, it needs no library.
- **If both could fit,** take Typer if the program will be installed or people will use it regularly.
- **If the project already has a command-line library,** keep it, including for new commands.
- **If the user or project forbids third-party packages,** use `argparse`, and say so in your reply.

Put hyphens between the words of an option, such as `--dry-run`, in `argparse` too. Typer makes this name from
`dry_run`. Keep the option names of an existing program, because its callers use them.

Typer has three traps:

- `--help` shows the whole docstring of a command, including `Args`. Give a command a short docstring, and explain each
  parameter in `typer.Option` or `typer.Argument`.
- The keyword for that explanation is `help` up to Typer 0.35. From 0.36, it is `description`, and `help` is deprecated.
- An app with one command takes no command name. If users must type one, such as `tool create`, also add an empty
  function with `@app.callback()`.

## Code inside a module

- **Readable code:** use the words of the subject, one for each thing. Prefer guard clauses to deep nesting. Add nothing
  for a later need. Keep error texts and keys in one piece, so that a search finds them.
- **Docstrings:** add `Args`, `Returns`, and `Raises` for what the signature does not say, such as units, limits,
  ownership, side effects, and errors. Leave out a section that only repeats the signature.
- **Annotations:** use the newest syntax that the project's oldest Python version supports.
- **Value types:** write `field(factory=list)`, because `attrs` accepts `= []` and all instances then share the list.
  Change a copy with `attrs.evolve`. Use a mutable class if updates are its purpose, a dictionary if the keys are data,
  and an enum for a closed set of states. Write checks by hand, not as `attrs` validators or converters.
- **Dependencies:** try the standard library first, unless a preference above names a library. Add a package in every
  place that lists them, including the extra dependencies of a type-checker hook.
- **Times:** use aware datetimes, and store and calculate in UTC. Two datetimes with the same `ZoneInfo` subtract as
  wall-clock times, which is wrong across a clock change. Find out the zone of a naive datetime from its source. Never
  guess it, as `astimezone()` does.
- **Dates:** keep a calendar date as a `date`. For a future local event, store the local time and the zone name, and
  decide what happens if a clock change skips or repeats that time.
- **Files and resources:** use `pathlib`, UTF-8, and `with`. Leave open what the caller passed in.
- **Logging:** use `logging.getLogger(__name__)`, and pass values as arguments, as in `logger.info("Read %s", path)`.
  Only the application configures handlers. Print only what the user of a program should read.
- **Subprocesses:** pass a list of arguments, and `check=True` if a nonzero exit is a failure. Use a shell only for its
  own features, and then quote every outside value.

## Modules, packages, and entry points

- **Layout:** use `src/` for a new package that will be installed. A flat layout is valid too, so keep an existing one.
- **Built package:** after a change to the layout or packaging, build the wheel, install it in a fresh environment, and
  import it outside the repository. An editable install does not show that a file is missing.
- **Package names:** name a package for its responsibility, such as `billing`, not `utils`, `common`, or `models`. Split
  it when its modules form groups that do not import each other. Give each part at least two modules.
- **`__init__.py`:** leave it empty, or use it to re-export public names, initialize the package, or choose code for a
  platform. List re-exports in `__all__`, and take them only from modules below. Every import of the package runs this
  file, so put no work into it that can fail.
- **Tests:** mirror the module names in `tests/`, such as `tests/test_billing.py`. Put tests inside the package only if
  they ship with it, and do not mix both.
- **Entry points:** let `[project.scripts]` point to the Typer app or a function, such as `"mytool.cli:app"`, and let
  `__main__.py` call the same object. Give a complex internal algorithm its own module, so that tests can call it.
- **Imports:** let them point in one direction, without wildcards. For the layers of an application, use the skill
  `architecture-styles` if you have it.

**If an import is circular,** or you want to move an import into a function or under `TYPE_CHECKING`, first read
`references/circular-imports.md`. It has the order of repairs and the check.

**If standalone scripts share code,** or a script cannot import a module from another folder, first read
`references/shared-script-code.md`. It compares the ways to share code.

## How to tell a defect from a preference

Report a defect only if the code behaves wrongly, is insecure, or causes concrete harm to reliability or maintenance.
Name the evidence, the effect, and the smallest fix. A difference from this skill alone is no defect:

| Only a preference | A defect |
| -- | -- |
| `argparse` instead of Typer, or a dataclass instead of `attrs` | An option that is read but has no effect |
| A flat layout | A file that is missing from the built package |
| A naive datetime | A local time that is stored as UTC |
| Imports that form a cycle but work | An import that fails in one order |

Leave preferences out of a normal review. If the user asks for a style review or a modernization, list them apart from
the defects, as suggestions. Change code only if the task includes changes.
