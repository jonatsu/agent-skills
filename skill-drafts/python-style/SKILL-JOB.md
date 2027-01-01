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
  boundaries between modules.
- Duplicated code is a flaw that I have seen in agents' work. A plain function comes before a class or an interface,
  because agents otherwise add base classes that nobody needs. Shared functions stand at the lowest place that covers all
  their users, so several subpackages can each have their own.
- The general parts of the rules on duplication, shared code, and clean code are also in `coding-standards`, in the
  words of that skill. Both keep them, because agents often load only one of the two.
- Options use hyphens between words, such as `--this-is-option`, in `argparse` too.
- Old jobs that stay, shorter where possible: project conventions first, naming, readable code, docstrings, annotations,
  value types, dates and times, files, resources, logging, subprocesses, the choice between `src` and flat layout with
  the check of the built package, package names, splitting packages, `__init__.py`, where tests go, and thin entry
  points.
- Old jobs that move to reference files: repairing circular imports, and sharing code between standalone scripts.
- Old jobs that go: the layers of an application, because `architecture-styles` covers them, with one line that points
  there, and the final checklist, whose checks move to the rules that they belong to.

## Open work

- **Done:** the job is agreed (2027-01-01), a clean Claude session wrote the first version, both reviews are read and
  their findings repaired, my later rules are in, and all fourteen runs are read.
- **Next step:** my final review.
- **Runs:** the 12 agreed runs and my 2 extra ones are used. All with Claude Sonnet 5.6 and GPT-6.1 Terra.
  - Requests: a new command-line program for a library desk, and a repair with a new option in a small existing project.
  - Without a skill, both models got the layout, times, encodings, the repair, and the restraint in the existing project
    right. Neither used Typer, `attrs`, or Google-style docstrings. Terra wrote no annotations and put all logic into the
    command line.
  - With the new skill, both models got everything in the existing project right again. In the new program, Terra used
    Typer, frozen `attrs` classes, annotations, and docstrings, but wrote no tests. Sonnet wrote better docstrings, and
    took `argparse` and dataclasses because the container had no packages and no network. That is a
    reasonable fallback, and the fault was in the test. Both programs install and work.
  - With the old skills, both models used `argparse` in the new program, and neither used `attrs`.
  - After the repairs, a third request with package access: an installed weekly command and a throwaway script for a
    choir. Both models took Typer and frozen `attrs` classes for the command and `argparse` for the script, with
    annotations and thin commands. Both commands install and work. Sonnet wrote tests. Terra wrote none, as before,
    returned bare tuples from one function, and described no arguments in its docstrings.
  - With the rules on splitting, `attrs`, and duplication: tidy a large module, make settings refuse wrong values, and
    extend a small tool, in an existing project without dependencies. Both models split the module by responsibility,
    kept the old imports and the command working, and reused an existing function. Neither took `attrs` for the checks.
    Both wrote them by hand on a dataclass, which fits the rule that an existing project keeps its value types. So the
    `attrs` rule has not been tried in new code. Of a rule that stood in two modules, Sonnet told the user, and Terra said
    nothing.
- **Reviews:** both allowed reviews are done, one by Claude and one by Codex. Both say that the skill is ready after
  named repairs. They read the version before my later rules.
  - Repaired, found by both: no rule for splitting a module into a package, a check of the built package that can
    pass although a file is missing, a table that hides wrong times, `attrs` in code that gains nothing from it, and gaps
    in the example.
  - Repaired, found by one: "regular use" pushes a script to Typer, mutable defaults outside `attrs`, shell quoting
    on Windows, two gaps in each reference file, the steps for a new dependency, and conditions that were lost from the
    old skills, such as keeping public names.
  - Removed: the line about Typer 0.36, which is not released.
  - Turned down: rules on structured logging, money, f-strings, `try`/`finally`, and the exit status of subprocesses,
    because agents do these well, or because they come up too rarely.
- **My comments:**
  - The distinction between a proper command and a script came while the first version was being written. It is in the
    skill.
  - The two comments on splitting a module and on `attrs` are under "Decisions", and in the skill.
  - The rules on duplication, shared functions, and clean code are in the skill, as I agreed.
- **Repair rounds used:** one of two.
- **The switch, after my final yes:**
  - Replace `skills/programming-languages/python-style/`, and remove `skills/programming-languages/python-code-organization/`.
    Git keeps both.
  - In this repository, `python-code-organization` becomes `python-style` in the description of `architecture-styles`,
    in `SKILL.md` and `references/migration-checklist.md` of `python-project-tooling`, and in `python-testing`.
  - `python-project-tooling` has a line of its own on Typer and `argparse`. It gets the same distinction, or a pointer to
    `python-style`.
  - In agent-setup: the scoped Python rule names both skills and holds the rule about hyphens, and the settings that
    list installed skills follow with the deploy.
  - Remove the entry from `TODO.md`, and add a row to the list of finished skills.
