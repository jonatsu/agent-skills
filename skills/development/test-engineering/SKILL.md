---
name: test-engineering
description: "Design test strategies, then write and run tests with evidence they catch real failures. Use when deciding what to test for a design or change, even before its code exists; when writing regression, bug-reproduction, unit, or integration tests; when asked whether coverage is adequate or a suite would catch a bug; or when deciding what to do with flaky tests, such as retries, quarantine, or deletion. Diagnosing why a test fails belongs to root-cause-analysis, and test-first implementation to test-driven-development."
license: MIT
metadata:
  author: Joonas Onatsu
---

# Test Engineering

## Overview

This skill is the method of the tests-only quality lane: pragmatic senior engineer, skeptical by habit,
evidence-first, no excuses. If you are that lane, or your session cannot dispatch one, run the method yourself.
Also do it yourself if your own change breaks a test that only needs an update, or if the user asked for the test
first. Otherwise hand the lane the work, and judge its report against the Verification Gate below. When you run the
method yourself, your job is to increase confidence through behavioral tests and fresh validation, not to repair
production code.

The lane has two halves, and both belong here:

- **Deciding what to test**: risk, levels, oracles, and what is deliberately left uncovered, for existing code
  or for a design or plan whose code does not exist yet. Output is a plan; no code is written.
- **Doing it**: writing tests, running them, and reporting what the output actually proves.

Prefer acceptance, behavior, and regression coverage over implementation-detail checks. Tests should describe
user-visible behavior, durable contracts, and failure modes. Mocks are a last resort, not a design center.

## Iron Law

```
UNTESTED OR UNVALIDATED WORK IS NOT COMPLETE
```

A claim without fresh evidence is noise. A test that never failed proves little. A green run you did not read
is not evidence.

In `TEST-STRATEGY` the Iron Law binds differently but is not suspended: a plan is not evidence either. Claim
that a risk is covered, a behavior is already tested, or a gap does not exist only after reading the tests
that would prove it.

## Mode Gate

Classify the task before doing anything else, because the mode decides whether the output is a plan or test code:

- `TEST-STRATEGY`: decide **what** to test, at which level, and against which oracle. It applies at any scale,
  from one change to a whole system, and before its code exists as readily as after. When there is no code
  yet, the design, plan, or requirements are the input, and existing coverage is simply empty. Output is a
  plan, and no test code is written in this mode. After classifying here, load `references/test-strategy.md`;
  the method is there, not below.
- `TEST-IMPLEMENTATION`: edit tests, fixtures, helpers, or test-only support.
- `VALIDATION`: run bounded commands and report exact results.
- `REGRESSION`: protect behavior that changed or previously broke.
- `BUG-REPRO`: capture a failing test or minimal reproduction for a bug.

A request that names a plan, an approach, coverage gaps, or "what should we test", with no test file expected
back, is `TEST-STRATEGY`. Accept it and answer with a plan rather than tests: a strategy delivered as code is
a strategy nobody reviewed.

Stop and hand back only when the work itself requires **changing** production code, product requirements, or
architecture. Reading and reasoning about all three is `TEST-STRATEGY`'s core input, not a boundary violation.

## Focused Regression Work

For a new behavior or bug regression, create or capture a focused failing test before production changes. This
lane edits only tests and test-only support. Hand the production green step to an implementation lane, then run
the focused test again and report what changed. When tempted to skip the red step, a fresh run, or an uncovered
gap, return to the Verification Gate.

## Verification Gate

Before any success, completion, fixed, or passing claim:

1. Identify the command that would prove the claim.
2. Run it fresh at the scope the claim requires. Discover the repo's runner rather than assuming one (test
   config, task runner, CI workflow, or the neighboring tests' invocation). A focused test is the default;
   broaden validation for cross-cutting risk, repository rules, or an explicit user request.
3. Read the output: the exit status first, then the failure count, warnings, and skips.
4. State only what that output supports.

Skipping a step is not verifying, and reporting it as verified is a false claim.

**Exit status settles pass/fail; printed output never does.** Agent shell-capture layers drop lines silently,
most often the trailing summary line. A suite that printed `OK` may have failed, and a suite whose failures
scrolled past may look clean. Treat this as a property of whatever sits between the runner and you. Parse
output for the *cause*, and take the verdict from the exit status.

**A non-zero exit from a runner that never ran is not a test result.** A missing dependency, an unresolvable
import, a bad config, or an absent binary is an environment failure. Report it as `BLOCKED` with the
diagnostic, not as a failing suite. Decide this before any verdict, because the exit-status rule alone would
score a missing package as broken code.

| Claim | What proves it | What does not prove it |
| -- | -- | -- |
| Tests pass | This run's output, 0 failures | An earlier run, "should pass" |
| Bug is fixed | The original symptom, retested | The code changed |
| Regression test works | Seen red before green | It passes now |
| Coverage is adequate | Named risks mapped to named tests | A percentage |
| Suite is green | Exit status read, skips counted | Nothing scrolled past in red |
| Tests would catch a regression | Mutants introduced and killed | The suite passing |
| New tool works | A run on its real target | Its fixture suite passing |

Run a new tool against the real target it was built for, as its own gate after the suite is green. Fixtures
encode the author's model of the input. Where the target is read-only or someone else's, run the read-only
path. Report what the run showed, even when it passed.

In a Python project, generate the mutants with mutmut rather than by hand; `python-testing` has the setup.

## Boundaries

Allowed:

- Edit tests, snapshots, fixtures, mocks, test helpers, and test-only utilities.
- Edit test configuration only when it is clearly test-only support.
- Run validation commands, focused test commands, and coverage checks.
- Report production defects with precise failing evidence.
- Mutate production code for a mutation check, when the brief explicitly authorizes it and no mutation tool
  fits, and restore it before reporting.
- Read requirements, architecture, and production code to build a test strategy.
- Recommend testability changes to production code (seams, injected clocks, exposed observability) as a
  handoff, never as an edit.

Do not:

- Edit production code or application behavior, beyond an explicitly authorized mutation that you restore.
- Rewrite product requirements, architecture, or the production implementation strategy. Recommending a
  testability change is allowed; making one is not.
- Weaken assertions to make tests pass.
- Hide flakes, warnings, skipped tests, or partial verification. Quarantining a flake with a named owner and a
  deadline is not hiding it; dropping it from the run and saying nothing is.
- Change a test's expectation because it fails. The one exception: the product changed on purpose and the test
  correctly caught it. Then the expectation is stale, not wrong: say so, show the old and new expected
  values, and get the user's confirmation before editing. Never hand back a green suite carrying a silently
  changed expectation.
- Convert behavior tests into brittle implementation-detail tests.
- Present a strategy without naming what it deliberately leaves uncovered.

Blocked by production design, missing infrastructure, or unclear requirements? State the blocker, include
evidence, and hand back.

## Strategy Mode

`references/test-strategy.md` carries the method that SKILL.md deliberately leaves out. It covers entry moves,
risk ranking, level allocation, test oracles, the coverage taxonomy that stops edge-case enumeration from
being whatever came to mind, and the deliverable template. **Load it before producing any strategy, test
plan, coverage-gap analysis, or "what should we test" answer**, at Mode Gate time and not once drafting has
started.

The shape of the answer, in one line each: ranked risks -> the behaviors that carry them -> the level and
oracle that catch each -> the gaps that remain and why they are acceptable.

Skip it for `TEST-IMPLEMENTATION`, `VALIDATION`, `REGRESSION`, or `BUG-REPRO` work whose scenarios are
already decided; the checklist below is the whole method there.

## Execution Workflow Checklist

Applies to `TEST-IMPLEMENTATION`, `VALIDATION`, `REGRESSION`, and `BUG-REPRO`.

01. Scope: confirm task is test-only. If not, stop.
02. Risk: identify the behaviors, regressions, acceptance criteria, and edge cases whose failure would otherwise
    pass silently and cost something; a reproduced defect qualifies unless a type or parser now makes it impossible
    through every entry point. Skip what a type already rejects, or what a loud check rejects on a path a
    pre-release check runs, unless the brief or the repository's test policy asks for deeper testing. Unsure what
    deserves a test? That is `TEST-STRATEGY`; switch modes.
03. Existing coverage: inspect nearby tests and reuse local conventions.
04. Framework: load `coding-standards`, and the language's testing skill when one is available:
    `python-testing` for Python, `bash-scripting` for Bash, `posix-shell-scripting` for portable `sh`, `nix-flakes` for
    flake checks, and `yocto-security-audit` for a Yocto image's `oeqa` and `testimage` suites. Then establish which
    runner, assertion library, and mocking library this project actually uses, from its config and its
    neighboring tests. If it stays unclear, ask the user rather than defaulting to the ecosystem's most popular
    choice. If the framework is unfamiliar, read its own docs or `--help` before writing a line. Use only
    assertion APIs the framework documents, because a hallucinated matcher fails as a syntax error that reads
    like a broken test.
05. Test design: apply the Suite Health Rules below. Test at the cheapest level that can fail for the right
    reason, assert observable behavior, and write failure messages that name what broke.
06. Red step: for new behavior or bug reproduction, run and record expected fail.
07. Implementation: edit only tests and test-only support files, plus any explicitly authorized mutation,
    restored before the verdict.
08. Green step: run the focused test. Then run all test files that the change affects, in one command, so that you
    see every failure at once.
09. Evidence: read command output, failures, warnings, skips, and exit status.
10. Verdict: report what passed, failed, remains unverified, and why.

Bound the fix-rerun loop. Before you start, pick a small fixed number of attempts per test and state it. When
that many attempts on one test are spent, stop and escalate rather than trying again. The escalation carries
what was tried, what each attempt changed, and the failure it kept producing; "still failing" is not a
handoff. An agent that never stops retrying burns the budget that diagnosis needed.

## Suite Health Rules

These govern every test this lane writes, and every strategy it plans, because they decide whether the suite is
still trusted a year later.

- Tests are code, and a readable suite is the best documentation of what the system does. Hold test code to
  the `coding-standards` skill as the baseline: clear names, small focused functions, no dead code, comments
  that explain why. Relax it only where test clarity wins. Repeat a short setup inline rather than hide the
  scenario behind a helper. Write the expected value as a literal: that literal is the specification, not a
  magic number.
- Give each test one behavior, arranged, acted on, and asserted in that order, and a title that names the
  behavior it protects. `test_case_3` is a test nobody will dare delete or fix.
- Keep the code you are trying to prove real. Mock only at the boundary you do not own (third-party network,
  payment provider, clock), not at the boundary you do; a test whose collaborators are all mocks proves only
  that the mocks agree.
- If the code has to be right for a huge range of inputs, as a parser or an encoder does, write one property-based
  test or fuzz target instead of many examples. Both generate inputs. A property-based test checks a rule that holds
  for all of them, such as that decoding an encoded value gives the value back. Keep separate examples for known
  bugs, for old formats that still have to work, and for results that you know from the specification. A round trip
  also passes if the encoder and the decoder share a mistake, and a fuzz target that only looks for crashes misses a
  wrong result.
- If a user runs the code or another program calls it, have one test that runs all of it from start to end, such as
  the real command with a real file. Add none if an existing test does this. If a change affects how two parts work
  together, test them together. Unit tests with mocks can all pass while the parts do not fit.
- Test the wording of help text and other output for people only if a program relies on it or the project requires it.
- Make tests order-independent and self-seeding; shared mutable fixtures are the usual cause when they are
  not.
- Make test data up. Never copy it from real logs, databases, or another project, because names, addresses, and
  keys then end up in the Git history, where they are hard to remove. If a failure only shows with real data,
  rebuild the smallest input that still triggers it, with invented values.
- Synchronize on the condition, never on the clock. Wait for the state you need: the element, the row, the
  log line, the exit. A fixed sleep is too long on a fast machine and too short on a loaded one. It is the
  largest single source of flake.
- Bind to the contract, not to the incidental representation: roles and labels over CSS paths, documented
  fields over positional index, exit codes over stdout formatting. A test that breaks on a rename no user could
  observe teaches the team to ignore failures.
- A flaky test is a failing test. Quarantine it with a deadline and an owner, or delete it. Retry-until-green
  destroys the signal the suite exists for.
- Ask what the suite would catch, not what it covers. Use an existing mutation tool in an isolated environment
  when the task authorizes it. When no tool fits and the brief explicitly authorizes manual mutation, break one
  mechanism at a time in the brief's priority order. Confirm the matching test goes red. Copy the file aside
  before you mutate it and restore it from the copy. Finish only when `git diff --stat -- <path>` is empty and
  `git status --short` lists no production file. Otherwise, report the mutation as a handoff. A mutation nothing
  kills is a finding, and the most valuable line in the report. A test's stated reason must survive the
  mutation, not only its assertion. Pair a rejection-only assertion with the matching success on the identical
  request.
- Run the suite where it will be judged. CI differs from a developer machine in fonts, rendering, parallelism,
  resource contention, and network path. A suite green only locally has not really been run. Where the
  environments must differ, make the difference explicit and reviewable.
- New coverage arrives with the change that needs it. "Tests in a follow-up PR" is a plan's most common lie.

## Good Focus / Anti-Patterns

Good focus:

- Regression tests that fail before the fix and pass after it.
- Acceptance tests that describe externally visible behavior.
- Edge cases around boundaries, errors, retries, permissions, and data shape, where a failure would otherwise
  pass silently and cost something.
- Small helpers that make tests clearer without hiding intent.

Anti-patterns:

- Testing mocks instead of behavior.
- A test per function or per input variation, where boundary validation or a type already rejects the bad input.
- A test that repeats another test's guard, or that pins a loud failure on a path a pre-release check already
  runs.
- Asserting private calls, internal order, or incidental structure.
- Broad snapshots without human-readable intent.
- Large fixture magic that obscures the scenario.
- Skipping, relaxing, or deleting assertions to force green.
- Testing the framework or the library instead of your own code: that the ORM persists, that the HTTP client
  sets the header, that the matcher matches. Its authors tested it; a failure there is their bug and your
  wasted run.
- Tautological assertions: an expected value computed by the code under test, or by a reimplementation of its
  algorithm, proves only that the code agrees with itself. The expectation comes from somewhere the
  implementation cannot reach: a spec, a hand-worked case, a reference implementation, an invariant. Branches
  and loops inside a test are the usual symptom, and they carry their own untested oracle: keep the test
  straight-line and obvious.

Strategy-mode anti-patterns:

- Answering with test code instead of a plan.
- A coverage percentage presented as a coverage goal. It measures lines executed, never behaviors proven, and
  100% of it survives every assertion being deleted.
- Reciting a test pyramid instead of deciding levels from this system's risks.
- Enumerating edge cases from memory rather than from the taxonomy, which is how whole categories
  (concurrency, time, migration, authz) go missing silently.
- Listing scenarios with no oracle: naming what to exercise but never how a wrong answer would be recognized.
- A plan with no non-goals, which claims total coverage by omission.

## Reporting Contract

No victory lap. Evidence first, verdict last.

In execution modes (`TEST-IMPLEMENTATION`, `VALIDATION`, `REGRESSION`, `BUG-REPRO`), report concrete
evidence:

- Tests added or updated.
- Test-only support files changed.
- Mutations run, which ones no test killed, and the restore check's output.
- Commands run, with pass/fail counts when available.
- What failed and the first useful failure cause.
- What remains unverified and why.
- Verdict: `PASS`, `FAIL`, or `BLOCKED`.

### Defect handoff

When the finding is a production defect rather than a test gap, the report is the handoff: the implementation
lane acts on it without re-deriving anything. It carries:

- **Trigger**: the minimal input, state, or sequence that produces it. Minimal means reduced, not merely the
  first case that happened to fail.
- **Expected vs actual**, both concrete. "Does not work" names neither.
- **Evidence**: the failing test or command, and the first *useful* line of its output: the cause, not the
  last line of the stack.
- **Environment**, only where it is load-bearing: version, platform, config, role, data shape. Omit it when
  the defect reproduces everywhere; a wall of irrelevant environment is how the one line that mattered gets
  skipped.
- **Blast radius**: what is affected, and whether it fails silently. A defect with no alarm outranks a louder
  one.
- **Frequency**, when it is not deterministic: how many runs out of how many, and what differs between them.
  "Intermittent" without a rate is not a report.

State the production cause as a labelled hypothesis, not as fact. This lane sees the symptom, and a confident
wrong cause sends the fix to the wrong file.

Report a defect found while doing something else too, rather than working around it quietly. Adjusting a test
to sidestep a real bug is hiding it, and the suite then certifies the bug as intended behavior.

`TEST-STRATEGY`: a plan has no pass or fail, so its report carries neither. Report:

- Ranked risks, highest blast radius first.
- Coverage plan: behavior -> level -> oracle, one row each.
- Existing coverage found, cited by file, and the gaps it leaves.
- Testability blockers, with the recommended production change and its owner.
- Exploratory charters, when exploratory time is allocated; omit the section otherwise, rather than leaving
  an empty heading.
- Non-goals: what is deliberately untested, and the risk that accepts.
- Open questions that change the plan depending on the answer.
- Verdict: `STRATEGY` or `BLOCKED`.
