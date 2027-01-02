# The job of `python-style`

## Agreed job

Write a skill that helps an agent write and organize Python code the way I like it, so that I don't have to correct it
afterwards.

- It covers the code inside a module, and how modules, packages, and scripts fit together.
- It works for new code, changes, and reviews, in a single script as well as in an installed package.
- It holds my preferences where Python allows several good ways, and the traps that an agent easily misses. It leaves
  out what agents do well without being told.
- An existing project's own conventions come first. A difference from my preferences alone is no defect.
- Everyday work needs only the main file. What few tasks need is in a reference file.
- A proper command, which people call with flags, `--help`, and so on, is made with Typer. A script with a simple calling
  interface uses `argparse`. A project that already uses something else keeps it.

It does not cover tool setup, type-checker problems, error design, async code, parallel work, or how to write tests,
because other skills do. It also doesn't choose an application's architecture.

## Decisions

- The skill replaces the old `python-style` and `python-code-organization`. General Python style covers how code is
  organized, so that subject does not need a skill of its own. The name `python-style` stays.
- Typer is cheap to add and useful, so it is the default for a command-line program in its own right. `argparse` is a good
  default for a script that only needs a few arguments. An existing project keeps the library that it has.
- If packages cannot be installed, such as without a network, `argparse` and frozen dataclasses are a reasonable fallback.
- Frozen dataclasses are the default for values with fixed fields. I use `attrs` when the code uses its more advanced
  parts, such as field validators and setters, because that is a real gain. Until now, the skill had `attrs` by default
  and its checks by hand.
- A module is split by responsibility, not by length. Code is organized logically, with related code together and clear
  boundaries between modules. The length says when to check, at about 400 and 800 lines, because I have seen agents
  write more than 1,500 lines into one file that should have been split long before.
- Duplicated code is a flaw that I have seen in agents' work. If the same condition on a kind stands in several
  functions, its rules go into one place: a dictionary if only values differ, otherwise a `Protocol`. Without such a
  sign, a plain function comes first, because agents otherwise add base classes that nobody needs. Shared functions
  stand at the lowest place that covers all their users, so several subpackages can each have their own.
- The general parts of the rules on duplication, shared code, and clean code are also in `coding-standards`, in the
  words of that skill. Both keep them, because agents often load only one of the two.
- Type hints are a preference of their own. The skill calls them by that everyday name, because I looked for it and read
  past "annotations".
- Options use hyphens between words, such as `--this-is-option`, in `argparse` too.
- Old jobs that stay, shorter where possible: project conventions first, naming, readable code, docstrings, annotations,
  value types, dates and times, files, resources, logging, subprocesses, the choice between `src` and flat layout with
  the check of the built package, package names, splitting packages, `__init__.py`, where tests go, and thin entry
  points.
- Old jobs that move to reference files: repairing circular imports, and sharing code between standalone scripts.
- Old jobs that go: the layers of an application, because `architecture-styles` covers them, with one line that points
  there, and the final checklist, whose checks move to the rules that they belong to.
- I accepted these flaws and open points on 2027-01-01:
  - The rule on `attrs` has not been tried in new code.
  - In an existing project without `attrs`, agents write the checks on fields by hand, because adding a dependency there
    is a decision for the people of that project.
  - Terra wrote no tests for its new programs. That is left to `python-testing`.
  - Both reviews read the version before the rules on splitting, `attrs`, duplication, shared code, clean code, and type
    hints.
- On 2027-01-01, I added the trap that `uv run` leaves a `.venv` and a `uv.lock` in any folder with a `pyproject.toml`.
  It was tried with uv 0.13.13. `--locked` and `--frozen` still leave the `.venv`, and only `--no-project` leaves nothing.
