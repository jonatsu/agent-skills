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

- **Typer** for a proper command that people call by its own name, and **`argparse`** for a script with a few
  arguments. Section "Command-line programs" says how to tell them apart.
- **Frozen `attrs` classes** for the internal values of a program or package that have fixed fields, not plain
  dictionaries or tuples. Use a frozen dataclass in a small script, and for a single small value type in an existing
  project that does not use `attrs`. For data from outside that needs a schema, use the skill `python-error-handling`
  if you have it.
- **Google-style docstrings** for every public module, class, and function.
- **Annotations** on all parameters and return values, including `-> None`.
- **A thin command function.** Other functions read the input and make the decisions. Only the command line reads
  `sys.argv` and ends the process. Other functions return or raise.

This module of a small installed command `playlist` shows them together. It trusts the values in its file. Copy its
structure, not its subject. In a larger package, `Track` and the two functions below it stand in a module of their own:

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
        json.JSONDecodeError: The file is not valid JSON.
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
    playlist: Annotated[Path, typer.Argument(exists=True, dir_okay=False, help="JSON file with the tracks.")],
    max_seconds: Annotated[int, typer.Option(help="Longest allowed length in seconds.")] = 300,
) -> None:
    """List the tracks of a playlist that are too long."""
    for track in select_long_tracks(read_tracks(playlist), max_seconds):
        print(f"{track.seconds} {track.title}")

```

A package lists its dependencies in `pyproject.toml`. A single script lists them in a `# /// script` block at its top,
which only a runner such as `uv run <script>` reads. Plain `python` ignores it.

## Command-line programs

The way the program is called decides. Help or a few flags alone decide nothing.

- **Use Typer for a proper command:** people call it by its own name, such as `playlist tracks.json --max-seconds 300`,
  or it has subcommands.
- **Use `argparse` for a script:** somebody or a program starts the file by its path, and it does one job, such as
  `python convert.py tracks.csv tracks.json`, however often it runs. Without arguments, it needs no library.
- **If the project already has a command-line library,** keep it, including for new commands.
- **If third-party packages are forbidden or cannot be installed,** use `argparse` and frozen dataclasses, and say so in
  your reply.

Put hyphens between the words of an option, such as `--dry-run`, in `argparse` too. Typer makes this name from
`dry_run`. Keep the option names of an existing program, because its callers use them.

Typer has three traps:

- `--help` shows the whole docstring of a command, including `Args`. Give a command a short docstring, and explain each
  parameter with `help` in `typer.Option` or `typer.Argument`.
- An installed command starts through `[project.scripts]`. A single file must call `app()` itself under
  `if __name__ == "__main__":`, or it does nothing and shows no error.
- An app with one command takes no command name. If users must type one, such as `tool create`, also add an empty
  function with `@app.callback()`.

## Code inside a module

- **Readable code:** use the words of the subject, one for each thing. Prefer guard clauses to deep nesting. Add nothing
  for a later need. Keep error texts and keys in one piece, so that a search finds them. Keep the public names of
  working code, including names that a package re-exports, because callers use them.
- **Docstrings:** add `Args`, `Returns`, and `Raises` for what the signature does not say, such as units, limits,
  ownership, side effects, and errors. Leave out a section that only repeats the signature.
- **Annotations:** use the newest syntax that the project's oldest Python version supports.
- **Value types:** write `field(factory=list)`, because `attrs` accepts `= []` and all instances then share the list. A
  dataclass needs `field(default_factory=list)`. A function parameter with `=[]` keeps its entries between calls, so use
  `None` as the default. Change a copy with `attrs.evolve`. Both objects then share a list field, unless you pass a new
  list. Use a mutable class if updates are its purpose, a dictionary if the keys are data, and an enum for a closed set
  of states. When strings become an enum, keep the stored values. Write checks by hand, not as `attrs` validators or
  converters.
- **Dependencies:** first use a helper that the project already has. Then try the standard library, unless a preference
  above names a library. Before you add or install a package, look whether the project declares it. Install it in
  the project's own way, such as `uv sync`. Add a new package in every place that lists the dependencies, and name it in
  your reply. The extra dependencies of a type-checker hook need it only if that hook runs in an environment of its own.
- **Times:** use aware datetimes, and store and calculate in UTC. Two datetimes with the same `ZoneInfo` subtract as
  wall-clock times, which is wrong across a clock change. Find out the zone of a naive datetime from its source. Never
  guess it, as `astimezone()` does.
- **Dates:** keep a calendar date as a `date`. For a future local event, store the local time and the zone name, and
  decide what happens if a clock change skips or repeats that time.
- **Files and resources:** use `pathlib`, and UTF-8 unless the format or the source of the file requires another
  encoding. Use `with` for a resource that it closes. On a `sqlite3` connection, `with` only ends the transaction, so
  close the connection separately. Leave open what the caller passed in.
- **Logging:** use `logging.getLogger(__name__)`, and pass values as arguments, as in `logger.info("Read %s", path)`.
  Only the application configures handlers. Print only what the user of a program should read.
- **Subprocesses:** pass a list of arguments, and `check=True` if a nonzero exit is a failure. Use a shell only for its
  own features, and then quote every outside value for the shell that really runs. `shlex.quote` fits only POSIX
  shells, not those of Windows.

## Modules, packages, and entry points

- **Layout:** use `src/` for a new package that will be installed. A flat layout is valid too, so keep an existing one.
- **Built package:** after you add, move, or split packages, or change the layout or packaging, build the wheel, and
  install it in a fresh environment. Outside the repository, import the package and each new or moved module, load the
  data files that the package needs, and run the installed command. Neither `import mypkg` alone nor an editable install
  shows that a file is missing.
- **Package names:** name a package for its responsibility, such as `billing`, not `utils`, `common`, or `models`.
- **Splits:** turn a large module into a few plain modules, each with one responsibility. One may import another,
  as long as the imports point in one direction. Keep the old public import paths and entry points working. If
  `mypkg/report.py` becomes a package, its `__init__.py` re-exports the public names, including `main` for an entry
  point `mypkg.report:main`. Divide a package into subpackages when its modules form groups that do not import each
  other, with at least two modules in each.
- **`__init__.py`:** leave it empty, or use it to re-export public names, initialize the package, or choose code for a
  platform. List re-exports in `__all__`, and take them only from modules below. Every import of the package runs this
  file, so put no work into it that can fail.
- **Tests:** mirror the module names in `tests/`, such as `tests/test_billing.py`. Put tests inside the package only if
  they ship with it, and do not mix both.
- **Entry points:** let `[project.scripts]` point to the Typer app or a function, such as `"mytool.cli:app"`. If the
  package should also start with `python -m`, add a `__main__.py` that calls the same object. Give a complex internal
  algorithm its own module, so that tests can call it.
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
| `argparse` instead of Typer | An option that is read but has no effect |
| A dataclass instead of `attrs` | A local time that is stored as UTC |
| A flat layout | A file that is missing from the built package |
| A naive datetime that stays inside one program as a local time | A stored or exchanged moment without a known zone |
| Imports that form a cycle but work | An import that fails in one order |

For example, `datetime.now().isoformat()` in a stored record has no known zone. A wrong calculation is a defect too,
such as a duration from two naive local times across a clock change.

Leave preferences out of a normal review. If the user asks for a style review or a modernization, list them apart from
the defects, as suggestions. Change code only if the task includes changes.
