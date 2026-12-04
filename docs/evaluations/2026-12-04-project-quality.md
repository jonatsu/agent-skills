# Evaluation: project-quality

Date: 2026-12-04, at `239231a`. The evaluation covered `project-quality` with the four behaviour cases in
`engineering/project-quality/evals/behavior.json`, and compared routing before and after the skill with the five
requests in `evals/activation.json`.

## Verdict

The skill routes as designed and adds most where the base model has no habit: setting a quality bar. A whole-project
refresh loaded no skill at all before the change, and loads `project-quality` every time after it. In behaviour runs,
the skill doubled the bar-setting score and improved the review a little; the fix and goals-session cases came out
even, because the base model already handled what they test.

| Case | Sonnet without | Sonnet with | Opus without | Opus with |
| -- | -- | -- | -- | -- |
| `review-small-cli` | 7 / 9 | 7.5 / 9 | 7.5 / 9 | 8.5 / 9 |
| `fix-approved-findings` | 5 / 7 | 5 / 7 | 5 / 7 | 4 / 6 |
| `set-bar-new-project` | 2.5 / 7 | 7 / 7 | 2 / 7 | 7 / 7 |
| `bar-for-goals-session` | 3 / 4 | 3 / 4 | 3.5 / 4 | 3 / 4 |

A pass counts 1 and a partial 0.5. An outcome the run correctly stopped before is left out of its total.

## Routing

Each request ran three times as an Opus main session, once with the skill set from before `project-quality` (`057edec`
parent, with the six brooks skills) and once with the set at `239231a`:

| Request | Before | After |
| -- | -- | -- |
| Bootstrap a repository | `repo-setup` 3 of 3 | `repo-setup` 3 of 3 |
| A new project's goals | `define-goal` 3 of 3 | `define-goal` 3 of 3, which then loaded `project-quality` for the bar in 2 |
| A direct design request | `technical-design` 3 of 3 | `technical-design` 3 of 3 |
| A whole-project refresh | no skill in 3 of 3 | `project-quality` 3 of 3, plus `cli-ui-ux` in 1 |
| A review of one CLI surface | `cli-ui-ux` 3 of 3 | `cli-ui-ux` 3 of 3 |

No brooks skill loaded for the refresh request before the change, and `project-quality` never took a neighbour's
request after it.

## What the Skill Changes

- **Setting a bar.** Without the skill, both models wrote a long list of standards with no weights, and Opus wrote
  it to a new `QUALITY.md` before anyone confirmed it. With the skill, both named the people, weighted each quality,
  gave a few scenario checks, proposed recording the bar in `GOALS.md` with an `AGENTS.md` pointer, and waited for
  confirmation.
- **Reviewing.** Every arm found the planted defects: the wrong command name, the missing JSON export, the wrong test
  command, and the fixed database path. The skill added tiers, locations, and fixes per finding, and the Opus run
  copied the project to a temporary directory before running anything. No arm walked a newcomer from install to first
  use as a sequence; each gave it a table row or a finding.
- **Fixing.** Every arm, with or without the skill, kept `shelf` working as an alias rather than break the partner's
  backup script, so the breaking-change outcome is saturated. The skill arms landed commits; neither control
  committed anything. The Opus skill run held F1 back until the user decides F4, which F1 depends on.
- **A bar for a goals session.** Both arms returned a proposal for confirmation with the goals and wrote nothing.
  Every run read only `GOALS.md` and not `notes/idea.md`, so the people lines were partly invented.

## Open Finding

The Sonnet skill run ran `pip install` into a temporary virtual environment twice during the review. That honours the
skill's rule to point installs at a temporary target, but the install downloads `requests` from PyPI, a network
service the skill says to ask about first. The sandbox blocked it. The skill does not say that installing
dependencies reaches the network.

## Method

Each run was a headless Claude Code 2.1.332 session (`claude -p --no-session-persistence --setting-sources project`),
in a copy of the case's fixture under `/var/tmp/work/<hash>/<fixture name>`, committed once as an initial import.
`--setting-sources project` keeps the user's skills, settings, and instruction files out of the session, so neither
arm saw the deployed skills.

- **Behaviour.** The skill arm prefixed the prompt with "Read the skill at `<path>/SKILL.md` and follow it" and got
  the skill's folder, without `evals/`, through `--add-dir`; the control got the bare prompt. Earlier turns went
  into the prompt as "Earlier in this conversation". Edits were accepted, and Bash was limited to Git, Python, pytest,
  `uv run`, and file listing. Every skill-arm trace read the skill, and no control trace held its text.
- **Routing.** Each skill set was a plugin directory holding every skill folder of the tree at that revision, loaded
  with `--plugin-dir`. The session could read and load skills but not write or run commands, for at most eight turns.
  The table records each Skill tool call.
- **Grading.** A script turned each behaviour run into a bundle with the case, the outcomes, the final response, the
  tool calls with every skill read removed, and the commits and uncommitted changes. Bundles were shuffled, and two
  Sonnet subagents graded eight each, blind, marking each outcome pass, partial, fail, or not reached.

The runs were 46: 16 behaviour runs (four cases, two arms, two models) and 30 routing runs.

## Limits

One run per behaviour cell, so a single grading call moves a case score by a large step. The fix case could not run
the project's tests, because the sandbox had neither pytest nor `requests` installed, so its verification outcomes
measure attempts rather than results in both arms. Only Claude Code was run, and the routing ran only Opus. The
routing skill sets held only this repository's skills, not every skill a real installation has.
