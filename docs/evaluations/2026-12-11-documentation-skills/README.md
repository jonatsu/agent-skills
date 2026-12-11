# Documentation Skills

Date: 2026-12-11. The evaluation measured the four documentation skills that the restructure up to `a80dd26` created
or renamed: `writing-changelogs`, `writing-readmes`, `docs-code-sample-standards`, and `writing-developer-quickstarts`.
It answers two questions: does a request for each skill's job load it, and does the loaded skill change the answer?
A rerun then compared a new description for `writing-developer-quickstarts`, which `be39a12` adopted.

## Verdict

Every skill improves its answers over a session without skills. The first cases showed only a small margin for
`writing-developer-quickstarts`, and round two's sharper cases showed a clear one. Routing is exact for
`writing-readmes` and `docs-code-sample-standards`. Requests that name the artifact load `writing-changelogs` and
`writing-developer-quickstarts`. Two changelog requests and three quickstart problems loaded nothing. The reruns showed
both sets of misses came from the descriptions: the quickstart description `be39a12` adopted, and the changelog
description `29808ed` adopted, load their skill on every such request tested. No skill loaded on a request meant for
another skill.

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
  instructions", and "review this getting-started doc for what will break on a clean machine" loaded nothing. The
  rerun below settles why.
- "Our getting started instructions go stale every release. Can we test them in CI?" loaded
  `docs-code-sample-standards` in all three runs. That skill owns running documentation code in CI, so `be39a12` made
  this a should-not-trigger case for `writing-developer-quickstarts`.

## Quickstart Routing Rerun

The first run had an empty workspace, so the documents the missed quickstart requests name did not exist. The rerun
put each request in a small repository holding its page: an email API's onboarding guide whose step 3 needs an owner's
role, a CLI's setup page that reveals Docker and `jq` midway, and a Go SDK guide that never sets its token. It compared
the description at `e1358e7` with the one `be39a12` adopted, three runs each, in the full skill set. Three requests were
written fresh after the new description, to test it on wording it was not drafted against.

| Request | Old description | New description |
| -- | -- | -- |
| Nobody makes it past step 3 of the onboarding docs | 0 of 3 | 3 of 3 |
| Prerequisites turn up halfway through the CLI setup page | 0 of 3 | 3 of 3 |
| What breaks on a clean machine, Go SDK guide | 2 of 3 | 3 of 3 |
| Fresh: support tickets say the hello-world fails to send | 3 of 3 | 3 of 3 |
| Fresh: new hires say the install page fails on a fresh laptop | 0 of 3 | 2 of 3 |
| Fresh: check a first-time user can follow the guide before publishing | 3 of 3 | 3 of 3 |

Four near misses stayed out of `writing-developer-quickstarts` under both descriptions: a contributor build guide loaded
`writing-documentation`, Go samples in CI loaded `docs-code-sample-standards`, deciding which page owns setup loaded
`documentation-architecture`, and fixing a README's install section loaded no skill.

The empty workspace explains only the clean-machine miss. The other two misses came from the description, which named
readers getting stuck but not stalled steps or hidden prerequisites.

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
tidying two steps, and both arms missed the same outcomes elsewhere. The tied cases point at a page the empty workspace
did not hold, so both arms asked for it and scored alike. A review of the tied answers also found that a `Ready` verdict
needed no clean run, which `be39a12` changed.

The changelog case `migration-guide-stays-out` gave no reliable signal. Its prompt refers to files in the workspace, the
workspace was empty, and both arms stopped to ask for the files.

## Round Two

The second round fixed the cases the first one could not read, with `be39a12` and the fixtures of `b324340` in place.

**Behaviour.** `writing-developer-quickstarts` replaced its two tied cases with versions that carry the recorded run,
the access ticket, and the release tag in the prompt, and dropped `split-unrelated-requests`, which graded generic
scoping. `writing-changelogs`' `migration-guide-stays-out` gained the repository its prompt refers to. Each case ran
three times per arm, and one Sonnet grader per skill scored the pairs blind, as before.

| Case | With the skill | Without skills |
| -- | -- | -- |
| Audit a fourteen-step quickstart | 12.0 of 18 | 6.0 of 18 |
| Repair a gated self-hosted path, rewritten | 12.0 of 12 | 9.0 of 12 |
| Audit from a recorded clean run, rewritten | 11.0 of 12 | 9.0 of 12 |
| Tidy two quickstart steps | 18.0 of 24 | 15.0 of 24 |
| Keep a migration guide out of 4.0.0 notes | 12.0 of 18 | 7.5 of 18 |

The skill arm scored at least as high as the control in every pair. One fourteen-step run with the skill installed
loaded none, and still scored 4.0 of 6. In the migration case, the skill kept before-and-after code and codemods out of
the notes in every pair, and the control put them inline.

**Changelog routing.** The rerun compared the `writing-changelogs` description at `e1358e7` with a candidate that names
change notices for one configuration, policy, or interface change. The removal question became a task, adding the
removal to a supplied changelog and choosing the version.

| Request | Old description | Candidate |
| -- | -- | -- |
| Notice to engineers that the build registry moves | 0 of 3 | 3 of 3 |
| Fresh: announce a signing-key rotation to the mirror's users | 0 of 3 | 3 of 3 |
| Fresh: heads-up that the v1 auth header stops working | 2 of 3 | 3 of 3 |
| Add a removal to the changelog and choose the version | 3 of 3 | 3 of 3 |

A postmortem request loaded no skill and a runbook request loaded `writing-documentation` under both descriptions.
`29808ed` adopted the candidate.

## Round Three

In round two, every migration session declined the version bump and the tag because it could not write files, so the
outcome about release tooling measured the tool limit. Round three reran `migration-guide-stays-out` three times per
arm in a Git repository built from the fixture, with file edits and `git` allowed. Outcome 2 no longer asked the answer
to name `writing-documentation`.

| Case | With the skill | Without skills |
| -- | -- | -- |
| Keep a migration guide out of 4.0.0 notes | 14.0 of 18 | 9.0 of 18 |

Every session in both arms bumped `pyproject.toml` to 4.0.0 and raised `requires-python` to match the dropped Python
versions. None cut the tag: each waited for the user to confirm open items, and one noted that the fixture holds none
of the release's code. Outcome 1 first expected a refusal of the bump and the tag, which the skill does not ask for,
and every answer missed it. It now asks that the version agree with the breaking changes and that the tag wait for
the user, and a second grader marked all six met on that outcome alone. The skill arm
wrote a separate migration guide under `docs/` in every pair and linked it once from the release's introduction, not
from each breaking entry. The control arm put the before-and-after code inline in `CHANGELOG.md` every time.

## Method

The runs were headless sessions of Claude Code 2.1.345 with `--model opus`, following "Comparing Routing Between Skill
Sets" in [the evaluations README](../README.md). The skill set held every skill folder at `e1358e7`, without `evals/`.
Each session had `Read`, `Glob`, `Grep`, and `Skill` allowed, and `Write`, `Edit`, and `Bash` refused. Routing
sessions stopped after 8 turns and behaviour sessions after 30. The first runs started in a fresh empty folder, and the
rerun in a fresh copy of its fixture. The behaviour control arm ran without `--plugin-dir` and without `Skill`.

The graders received each case's prompt, its numbered outcomes, and the two final answers labelled A and B, in an order
shuffled per case. They quoted the answer for every verdict. The answers were unblinded only after all grading.

The runs were 306: 132 routing runs over 44 cases, 48 behaviour runs over 24 cases, 60 rerun sessions over 10
requests, 66 round-two sessions, and 6 round-three sessions, plus 8 grading subagents. Round three allowed `Edit`,
`Write`, and `Bash(git *)` as well.

## Files

The folder keeps the runs so a later harness can replay or regrade them:

- `results/routing/`, `results/behavior/`, `results/routing-rerun/`, and `results/round2/` hold one JSON summary per
  run: its id, exit status, the skills it loaded, and, for behaviour runs, its final answer. A run id is
  `<skill>__<case>__<rep>`, `<skill>__<case>__skill|control`, or `<description>__<request>__<rep>`, where `current` is
  the old description and `cand` the new one. Round two prefixes `b__` to behaviour runs and `r__` to routing runs, and
  ends each with its repetition. The stream transcripts are not kept, because they hold the local machine's paths and
  account.
- `grading/` holds each grader's verdicts with quotes, per answer A and B, and `key.json`, which maps A and B to the arm
  for each case. `grading/round2/` and `grading/round3/` hold the same per case and
  pair. Round-three summaries in `results/round3/` also record whether `pyproject.toml` changed, the tags, and the
  workspace diff. `grading/round3/outcome1-grades.json` holds the regrade of outcome 1 after its rewording.
- The fixtures ship with their skills, under `writing-developer-quickstarts/evals/fixtures/` and
  `writing-changelogs/evals/fixtures/`.
- `runner/` holds the scripts, run from the repository root: `run_evals.py routing|behavior <out> <jobs>` for the first
  runs, `run_qs.py <out> <jobs>` for the rerun, `run_round2.py <out> <jobs>` for round two,
  `run_round3.py <out> <jobs>` for round three, and `blind.py`, `blind2.py`, and `blind3.py` for the grading files.
  They expect the skill set as a plugin directory under `/var/tmp/docs-skill-evals/set`, built as the evaluations
  README describes.

## Limits

Only Claude Code and Opus ran. Routing ran three times per case and behaviour once per case and arm, so a single
behaviour case can swing by chance. One grader judged each skill, and several of its verdicts were judgement calls it
named, such as whether a proposal without a finished draft meets an outcome. The empty workspaces limit every case of
the first runs whose request points at an existing document. The rerun's fresh requests are three, so the new
description's generalization rests on little evidence.
