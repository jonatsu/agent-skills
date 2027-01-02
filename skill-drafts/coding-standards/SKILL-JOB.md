# The job of `coding-standards`

## Agreed job

`coding-standards` sets out the common software engineering practices that agents follow whenever they write or change
code, in any language. It stays generic.

- **Principles:** it names and explains the known ones, such as KISS, YAGNI, DRY, and SOLID, and says what each means in
  practice.
- **Design before writing:** the agent first asks itself a few questions. What does this code have to do, and which
  parts are separate jobs? Does the project already have some of it? Which module should own it? What is likely to vary
  later? It keeps calculations apart from input and output, and makes code reusable when it has a second user. It uses a
  type, an interface, or another abstraction when the code shows a need for it, and a plain function until then.
- **Naming and comments:** it sets common patterns for both. Names make sense to a newcomer, and comments say why.
- **Organization:** related code stands together in logical units with clear boundaries. Shared utilities have one
  place, and nothing is written twice.
- **Safe code:** input is checked where it enters the program, and the code guards against failures that can really
  happen. Tests cover what can still go wrong silently.
- **Changes to existing code:** a refactoring leaves less to keep in mind, and doesn't only move code around.
- It asks for the same things that `review-code-changes` checks, so that code written by it passes that review.
- The project's conventions and the skill for the language come first.

It does not review changes, design systems, or plan tests.

## Decisions

- The skill states the practices up front, and `review-code-changes` checks code against the same ones. So the two are
  compared point by point, and the short list in `references/short-standards.md` of the review skill too.
- Principles, naming, comments, and organization are the main parts. Their rules stand in the main file, and only longer
  examples in a reference file.
- "Use interfaces and reusable code" alone makes agents build layers for a future that never comes. So each design has
  its trigger: the agent starts with the simplest form, and moves to the next one when something visible calls for it.
  One implementation needs no interface, unless it stands at a border, such as a payment service.
- A table says which situation calls for which design, and one worked example shows grown code and the same code well
  divided. There is no catalog of design patterns, because models know them and would use them where a function is
  enough.
- I have seen agents write more than 1,500 lines of Python into one file that should have been split long before. So the
  length says when to look, and the responsibility says where to split:
  - Before adding code to a file with more than about 400 lines, or taking it past that, the agent names the
    responsibilities in it. If there is more than one, the new code goes into a module of its own, or the file is split.
  - Past about 800 lines, the file is split, unless it is really one unit, such as a generated file or a long table of
    data.
  - If the split is bigger than the task, the new code goes elsewhere, and the agent proposes the split.
- The other numbers stay as rough guides, not limits: functions of up to about 50 lines, four levels of nesting, and
  three or four parameters.
- These preferences stay: returning new values instead of changing the input, folders by feature and not by technical
  type, and structured log records with UTC times.
- Guards against bad input stand in the code, and a test alone does not replace them. Agents used to write a test for
  every case they could think of, while the code did nothing about the likely ones. How likely a case is, and what it
  would cost, decides whether it gets a guard, a test, or nothing.
- New rules:
  - A new name is compared with its neighbors, so that a newcomer can tell them apart. Cryptic names were a repeated
    mistake in past work.
  - Code that is meant to be general holds nothing from my own machine, clients, or projects. That was a repeated mistake
    too.
  - A refactoring that only moves complexity is no improvement, and a special case does not belong in code that has
    nothing to do with it. Each structural problem is named with its usual remedy. These three come from the skill
    `code-review-and-quality` in <https://github.com/addyosmani/agent-skills>, at commit
    `abeb209c43eb9fff62ab078d48c16d8d11d6257c`.
- While an agent works, it runs only the checks that its change can affect, and all of them once before the commit. In
  past sessions, agents repeated slow checks again and again.
- Old parts that stay, shorter where possible: simplicity, scope, no speculative code, duplication, shared code, types,
  errors, configuration, global state, dead code, licenses of copied code, nesting, long functions, mixed levels,
  boolean switches, mapping chains, hardcoded values, formatting, logging, the performance list, the checks before a
  commit, and keeping refactoring apart from optimization. The cleanup of comments in old files stays in a reference file.
- Old parts that go: the advice on how to write a test, which moves to `test-engineering`, and the fixed name pattern for
  log files, which is too specific. Searching with a language server becomes optional, with text search as the normal way.
- The general rules on duplication and shared code are also in `python-style`, in the words of that skill. Both keep
  them, because agents often load only one of the two.

## Open work

- **Done:** the job, this record, and the first version, written by a clean session.
- **Done:** the first test with 9 runs. New code got its own module in all four runs on a file of 1,129 lines, a small fix
  stayed small, and a new program got no layers for later. Five things failed: the same condition in three files got one
  more branch in each (Sonnet and Sol, and Sonnet with the old version too), Sol protected a small program far too much,
  Sol missed or rewrote an existing helper, Sol tested each refusal of bad input, and two of four runs did not propose
  to split the long file.
- **Done:** a clean session repaired the five. In the retest with a new task, Sonnet and Sol both moved the rules of all
  kinds into one table first, and then added the new kind as one entry. Sol still protects a little too much.
- **Done:** both reviews, each with the verdict "ready after changes". Main findings: a small fix misses a second copy of
  the same bug, the worked example changes behavior without saying so and invents a reason, and a payment does not fit
  into one transaction with its order.
- **Done:** repair round 1 of 2 after the reviews, by a clean session. It covers all findings that I took on, and
  `SKILL.md` has about 3,500 words. Three short rules that it had cut are back: parameters for SQL and shell commands,
  tests of behavior, and code that works for every valid input.
- **Done:** `review-code-changes` asks for the same things since commit `8fad9e7`. It is not deployed yet, because both
  skills go out together.
- **Done:** the last run. Haiku fixed a limit whose rule also stood in a mail text, gave the rule one home, and left a
  look-alike number alone. The code of the worked example was run too: both versions do the same in eight cases.
- **Next step:** the final review by the user. All 12 test runs are used, and 1 repair round is left.
- **Known flaws, not accepted yet:** GPT Sol still protects small programs a little too much.
- **When the skill is finished:**
  - replace the old version in `skills/development/coding-standards/`, and close its entry in `TODO.md`
  - move what `test-engineering` lacks from the old `references/testing-standards.md` into it, after showing the user:
    property-based tests and fuzzing, one run of the whole path from end to end, when help text deserves a test, and
    running each check over all affected files at once
  - propose for `python-style`: the check of long files, because its text now says to split a module "not because it is
    long", and the row on kinds before the plain function in its list against duplication, because "the first one that
    fits" otherwise leaves repeated conditions scattered
  - deploy it together with `review-code-changes`
