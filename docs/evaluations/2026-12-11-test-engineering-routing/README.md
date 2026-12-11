# `test-engineering` Routing

Date: 2026-12-11. `test-engineering` rarely loaded on its own in daily use. The evaluation asked whether the Code
rule in my always-loaded agent instructions keeps it from loading, and whether naming the skill in that rule
fixes it.

## Verdict

The rule decides it, and my instructions now use the second wording. With the earlier wording, which sent the agent
to `coding-standards`' testing reference before a test is written, `test-engineering` loaded in 3 of 18 runs, and
only when the request asked what tests should cover. With the rule saying "Before designing or writing tests, load
`test-engineering`", it loaded in 13 of 18. The skill's own description matched every request below, so the
description alone does not win against a rule that names another source.

## Routing

Each request ran three times under each rule variant:

| Request | Today's rule | Rule naming `test-engineering` |
| -- | -- | -- |
| Add tests for the duration parser | 0 of 3: `coding-standards` and `python-testing` | 3 of 3, with `python-testing` |
| Is the parser's test file covering it well enough? | 0 of 3: `python-testing` once, nothing twice | 3 of 3 |
| A test fails one run in ten on CI; find out why | 0 of 3: nothing | 0 of 3: `systematic-debugging` |
| Add a `--since DATE` option to a report command | 0 of 3: `coding-standards` | 3 of 3, with `coding-standards` |
| What should the tests for retry support cover? | 3 of 3 | 3 of 3 |
| Fix a bug where `parse_duration('90s')` returns minutes | 0 of 3: `coding-standards` twice | 1 of 3 |

The flaky test went to `systematic-debugging` under the new rule. Both skills claim flaky tests, and diagnosing one is
that skill's job, so this route is acceptable.

## Description Comparison

A second run compared the skill's description at `add1e37` with a candidate. The candidate narrows "when a test is
flaky" to deciding what to do with flaky tests, and names `systematic-debugging` for diagnosing why a test fails.
It ran the cases in the skill's `evals/activation.json` three times per description, in the full skill set, without
any rule naming a testing skill.

| Case | Should load | Current | Candidate |
| -- | -- | -- | -- |
| Add tests for the duration parser | no | stayed out: `python-testing` | stayed out: `python-testing` |
| Is the parser's test file covering it well enough? | yes | 3 of 3 | 3 of 3 |
| What should the tests for retry support cover? | yes | 3 of 3 | 3 of 3 |
| A test fails one run in ten; should we add a retry decorator? | yes | 2 of 3 | 3 of 3 |
| A test fails one run in ten on CI; find out why | no | stayed out: `systematic-debugging` | stayed out: `systematic-debugging` |
| Add a `--since DATE` option to a report command | no | stayed out: nothing | stayed out: nothing |
| Make `parse_duration` accept `1h30m`, test-first | no | stayed out: `test-driven-development` | stayed out: `test-driven-development` |

The candidate met every case the current description met, and the retry-decorator case in all three runs. It was
adopted in the same change as this section. A request to add tests to Python code loads `python-testing` under both,
whose description sends the question of what to test to `test-engineering`. That case ran as a should-load case and
now expects `python-testing`, because without the always-loaded rule that route is correct.

## Method

The runs were headless sessions of Claude Code 2.1.345 with `--model opus`, following "Comparing Routing Between Skill
Sets" in [the evaluations README](../README.md), with the skill set at `e1358e7`. Each session ran in a fresh copy of
a small Python package: a duration parser, a report renderer, a command-line entry point, and one test file for each
module. The rule variant reached the session through `--append-system-prompt`, holding the whole Code section of
those instructions with only its testing sentence changed. The runs were 36. The description comparison ran 42
sessions with the skill set built from `add1e37`, no appended rule, and the same allowed tools.

## Files

The folder keeps the runs so a later harness can replay them. `results/` holds one JSON summary per run, named
`<variant>__<request>__<rep>`, where `a` is the earlier rule and `b` the rule naming `test-engineering`; each gives the
exit status and the skills the run loaded. `results/description/` holds the description comparison, named
`<description>__<case>__<rep>`, where `current` is the description at `add1e37` and `cand` the candidate. `runner/`
holds `run_te.py <out> <jobs>` with the two rule variants, and `run_desc.py <revision> <out> <jobs>`, both run from
the repository root. The Python package each run copied ships with the skill, in
`testing-and-debugging/test-engineering/evals/fixtures/tally/`. The stream transcripts are not kept, because they
hold the local machine's paths and account.

## Limits

Only Claude Code and Opus ran, three times per cell, with one fixture. The sessions saw only the Code section, not the rest
of my instructions, which name other skills too.
