# Documentation Skills

Date: 2026-12-11. The evaluation measured the four documentation skills that the restructure up to `a80dd26` created
or renamed: `writing-changelogs`, `writing-readmes`, `docs-code-sample-standards`, and `writing-developer-quickstarts`.
It answers two questions: does a request for each skill's job load it, and does the loaded skill change the answer?

## Verdict

Every skill improves its answers over a session without skills, by a wide margin for three of them and a small one for
`writing-developer-quickstarts`. Routing is exact for `writing-readmes` and `docs-code-sample-standards`. Requests
that name the artifact load `writing-changelogs` and `writing-developer-quickstarts`, but four kinds of request phrased
as a problem loaded nothing. No skill loaded on a request meant for another skill.

## Routing

Each activation case in the skill's `evals/activation.json` ran three times with the full skill set. A should-trigger
case counts as met when the skill loaded in at least two of its three runs.

| Skill | Should trigger, met | Should not trigger, stayed out |
| -- | -- | -- |
| `docs-code-sample-standards` | 6 of 6 cases | 6 of 6 cases |
| `writing-readmes` | 6 of 6 cases | 5 of 5 cases |
| `writing-changelogs` | 4 of 6 cases | 4 of 4 cases |
| `writing-developer-quickstarts` | 2 of 6 cases | 5 of 5 cases |

The missed cases:

- A notice to engineers that a build cluster moves to a new artifact registry loaded no skill in two runs and
  `plain-language-writing` in one. The description names change notes, but this request calls it a notice.
- Asking whether removing an endpoint in a minor release can go under Removed loaded nothing. The session answered
  from general knowledge, which may be a fair call for a one-question request.
- "Nobody makes it past step 3 of our onboarding docs", "we keep discovering prerequisites halfway through our setup
  instructions", and "review this getting-started doc for what will break on a clean machine" loaded nothing. The runs
  had an empty workspace, so the documents these requests name did not exist, and the sessions may have stopped for
  that reason rather than for the description.
- "Our getting started instructions go stale every release. Can we test them in CI?" loaded
  `docs-code-sample-standards` in all three runs. That skill owns running documentation code in CI, so this route is
  defensible, and the case's expectation may be wrong.

## Behaviour

Each behaviour case in the skill's `evals/behavior.json` ran once with only that skill installed, plus
`plain-language-writing` for `writing-readmes`, and once with no skills. A Sonnet grader per skill marked each outcome
met, partial, or missed for both answers, without knowing which answer came from which arm. The score counts met as 1
and partial as one half.

| Skill | Cases | With the skill | Without skills |
| -- | -- | -- | -- |
| `writing-readmes` | 7 | 42.0 of 47 | 28.5 of 47 |
| `docs-code-sample-standards` | 6 | 37.5 of 48 | 22.0 of 48 |
| `writing-changelogs` | 6 | 33.0 of 40 | 25.5 of 40 |
| `writing-developer-quickstarts` | 5 | 24.5 of 32 | 22.0 of 32 |

The skill arm won or tied every case. The largest gaps came where the skill carries a rule the base model lacks:

- `writing-changelogs` kept a version's internal changes out of its notes and refused an unmeasured performance number
  (8 of 8 outcomes met, against 3).
- `writing-readmes` checked claims against the render targets of a monorepo (8 of 8, against 2), and gave an audit
  verdict without a shell to run the commands (6 of 6, against 2).
- `docs-code-sample-standards` defined test tiers for samples that never run in CI (7 met of 8, against 1), and handled
  a leaked key inside a fix queue the user wanted ordered by reader count (6 met of 8, against 1).

`writing-developer-quickstarts` tied in three of five cases. It gained on auditing a fourteen-step quickstart and on
tidying two steps, and both arms missed the same outcomes elsewhere. Its cases separate the arms less than the other
skills' cases do, so a weak case set and a weak skill are not yet told apart.

The changelog case `migration-guide-stays-out` gave no reliable signal. Its prompt refers to files in the workspace, the
workspace was empty, and both arms stopped to ask for the files.

## Method

The runs were headless sessions of Claude Code 2.1.345 with `--model opus`, following "Comparing Routing Between Skill
Sets" in [README.md](README.md). The skill set held every skill folder at `e1358e7`, without `evals/`. Each session ran
in a fresh empty folder with `Read`, `Glob`, `Grep`, and `Skill` allowed, and `Write`, `Edit`, and `Bash` refused;
routing sessions stopped after 8 turns and behaviour sessions after 30. The behaviour control arm ran without
`--plugin-dir` and without `Skill`.

The graders received each case's prompt, its numbered outcomes, and the two final answers labelled A and B, in an order
shuffled per case. They quoted the answer for every verdict. The answers were unblinded only after all grading.

The runs were 180: 132 routing runs over 44 cases and 48 behaviour runs over 24 cases, plus 4 grading subagents.

## Limits

Only Claude Code and Opus ran. Routing ran three times per case and behaviour once per case and arm, so a single
behaviour case can swing by chance. One grader judged each skill, and several of its verdicts were judgement calls it
named, such as whether a proposal without a finished draft meets an outcome. The empty workspaces limit every case
whose request points at an existing document.
