# What Earlier Skill Evaluations Teach

A survey on 2026-12-29 of how skills were evaluated here before `just evaluate`. Where no record is linked, the fact
comes from session history that is not published, so a reader cannot check it.

## What Existed

There was no single harness. There was a method, used many times, and a row of runner scripts, each written for one
round and often copied from the one before. The method is in
[full-evaluation.md][full-evaluation] and
[the evaluations page](../../evaluations/README.md): one fresh headless session per run, arms that see only the skills
under test, a fresh copy of a small fixture project, blind grading by a separate Claude Sonnet grader, a script that
unblinds and tallies, and a dated record.

The case files are the most reusable part. On 2026-12-29, `skills/**/evals/*.json` held 255 behaviour, 16 review, and
100 activation cases over 35 skills, and 132 cases named a fixture. `just check` validates them.

Runners that are tracked sit beside their records:
[documentation skills](../../evaluations/2026-12-11-documentation-skills/README.md),
[`test-engineering` routing](../../evaluations/2026-12-11-test-engineering-routing/README.md),
[pipeline priority](../../evaluations/2026-12-19-pipeline-priority/README.md),
[autopilot handover](../../evaluations/2026-12-20-autopilot-handover/README.md),
[diagram skills](../../evaluations/2026-12-24-diagram-skills/README.md), and
[skill detail](../../evaluations/2026-12-28-skill-detail-and-clean-runs/README.md), the only one that ran Codex. Some
skills under `skills/ui-ux-design/` also carry a `grade.py` that probes a finished workspace. The first pipeline
runner is in Git history, as `git show 45b5c34:docs/plans/headless-skill-evals-draft.md` shows. Records deleted
earlier are readable with `git show 723a12f^:<path>`.

A later form of the diagram runner, with Claude Code's sandbox, an activation mode, and rendered pictures for the
graders, was never tracked.

## What the Runs Showed

The method found real skill gaps, poor descriptions, and poor fixtures, and reruns checked the fixes. All runs are
Claude Code unless stated.

| Date | Runs and models | What they showed |
| -- | -- | -- |
| 2026-11-07 | CLI UX controls, Sonnet and Opus subagents | every first-round assertion passed without a skill, so harder cases were needed |
| 2026-11-08 | Rust, 16 subagent runs | both arms passed nearly all, and only reading the code separated them |
| 2026-11-16 | GitHub and history triggers, Opus | `github-ops` loaded 3 of 9 times and `git-history-investigation` 0 of 6; subagent and main session rates differ |
| 2026-11-17 | about 256 runs, Sonnet and Opus | the pipeline skills beat the base model; 2 skill gaps, 3 bad cases, 4 bad fixtures; about 6.2 agent hours, and about 62 USD API-equivalent for 116 of the runs; median 48 s and at most 509 s per run, with 12 to 20 in parallel and no rate limit |
| 2026-11-17 | project goals, 28 runs, 24 rechecks, a trigger test | the new description loaded on 17 of 18 project goal requests against 0 |
| 2026-12-04 | `project-quality`, 46 runs | on a refresh request no skill loaded before, and 3 of 3 after; two behaviour cases came out even |
| 2026-12-05 | routing, 42 runs, Opus | `repo-setup` went from 0 of 6 to 5 of 6; two other description changes did not load their skills |
| 2026-12-07 | trigger rounds | `writing-prompts` went from 6 of 12 to 12 of 12; worktrees loaded 18 of 18 with both descriptions, because a global rule was present |
| 2026-12-11 | documentation skills, 306 runs, Opus, Claude Code 2.1.345 | the skill arm won or tied every case, and new descriptions fixed missed loads |
| 2026-12-11 | `test-engineering` routing, 36 and 42 runs | an always-loaded rule, not the description, decided loading: 3 of 18 against 13 of 18 |
| 2026-12-19 | 18 cases, old and new, Sonnet | the new text was at least as good on all 18 and better on 15; 6 cases loaded no skill until it was named |
| 2026-12-20 | 6 runs, Sonnet | 15 of 15 against 7 of 15 |
| 2026-12-24 | diagram skills, 48 and then 8 runs, Sonnet | 76.5 against 54.5 of 100 graded points |
| 2026-12-28 | 24 runs and a load test, Codex 0.180.0 with GPT-6.2 Sol, Claude Code 2.1.358 with Opus 5.6 | every version got 11 of 11, so there was no ranking; Codex skipped a skill in 3 of 3 runs with names only, and loaded it in 2 of 2 with descriptions on |

## What Went Wrong

| Problem | Where it showed |
| -- | -- |
| Ceiling: every arm or version passes | the 2026-11-07, 11-08, 12-04, and 12-28 records |
| The control arm read the skill: through `--add-dir` in 55 of 56 runs, and a deployed copy in 10 of 56 | [pipeline round 1](../../evaluations/2026-11-17-pipeline-skills-round-1.md) |
| Grading material inside the candidate skill has to be stripped | `full-evaluation.md`, "Keep fixtures inert" |
| Bundles cut at 20,000 characters punished the skill arm | [pipeline round 2](../../evaluations/2026-11-17-pipeline-skills-round-2.md) |
| A grading bundle leaked version labels, so the grading was redone | session history, 2026-12-20 |
| Blinding stays partial: answers cite the skill's rules, and checker calls reveal the arm | [diagram skills](../../evaluations/2026-12-24-diagram-skills/README.md) |
| In an empty workspace, both arms only ask for the missing file | [documentation skills](../../evaluations/2026-12-11-documentation-skills/README.md) |
| Refused tools made outcomes impossible to measure, such as no Bash for a checker or generator | session history, 2026-12-25 |
| `--allowedTools` with a Bash prefix is not a sandbox: chained commands ran | session history, 2026-12-24 |
| A run that names no skill often loads none, so it measures nothing about the text | [pipeline priority](../../evaluations/2026-12-19-pipeline-priority/README.md) |
| Personal rules changed a result when a runner lacked `--setting-sources project` | session history, 2026-12-07 |
| A trigger test replaced the deployed skill in the user's setup, then restored it | [project goals](../../evaluations/2026-11-17-define-goal-project-goals.md) |
| Workspaces inside this repository loaded its `AGENTS.md` | [autopilot handover](../../evaluations/2026-12-20-autopilot-handover/README.md) |
| Stub `claude` and `codex` commands failed because `PATH` was rebuilt, and runs called the real programs | session history, 2026-12-07 |
| Codex could not start `claude` from inside its sandbox | session history, 2026-12-11 |
| A sandboxed `claude -p` wrote into `~/.claude` despite another config folder | session history, 2026-12-26 |
| A safeguard refusal (`reasoning_extraction`) stopped graders and Opus subagents | session history, 2026-12-26 |
| Pre-commit wiped edits that were made while another agent worked in the same checkout | session history, 2026-11-17 |
| Runner paths went stale when skill groups moved | the diagram runner names `diagrams/` as its group, now `skills/diagrams/` |

## The Old Method Against the Requirements

This judges the method with its best runners, against the requirements in the
[README](README.md#what-a-harness-has-to-meet).

| Requirement | Verdict | Why |
| -- | -- | -- |
| Subscriptions only | meets | `claude -p` and `codex exec` with their own logins, and Claude Code subagents as graders |
| Real agent runs | meets | the product loaded the skills, with tools and fixtures; Bash was often refused until the sandbox |
| Loads, and is better | meets | routing and behaviour modes, old against new |
| Comparable runs | partly | fresh sessions and workspaces, 1 to 3 repeats, client versions in records; tokens and time mostly not recorded |
| Both families, cases once | does not | only the 2026-12-28 runner ran Codex, with its own prompt and not the case files |
| Grading with evidence | partly | `grade.py` scripts and blind model graders, started by hand and never calibrated |
| Better wording from failures | does not | every wording fix was made by hand |
| Reusable, pinned, one command | does not | edited copies, old paths, no recipe, no version pin |
| Safe for user settings | partly | `--setting-sources project` and `CODEX_HOME` work, with the leaks above |

The cases, fixtures, schema, method text, and lessons are worth reusing. The old scripts are not: they are short,
almost all Claude only, tied to single rounds, and partly stale.

## Lessons for a New Harness

Setting up runs:

- Strip `evals/` from the candidate skill, keep outcomes and grader outside the workspace, and prove it with a read
  probe.
- Never touch deployed skills or personal config. Put workspaces outside any repository that has instruction files.
- Codex needs its own `CODEX_HOME` and an empty `HOME`, because `--ignore-user-config` still loads the global
  `AGENTS.md`.
- Give each attempt a fresh container, home, and copy of a login that only the harness uses.
- Deliver skills as the product lists them, by name or with a description, and state which rules are present. A plugin
  shows a skill's full description even where a normal setup lists only its name, so those routing results do not
  carry over.
- Deliver the sibling skills that a skill declares.
- Allow the tools that the outcomes need, inside a real sandbox.

Measuring:

- Detect loads per product, with a positive control.
- Measure loading without naming the skill, and following with the skill named. They are two tests, and naming the
  skill in the prompt proves only that it was read.
- Run the old text first. A case that it already passes cannot show an improvement. Many outcomes that pass in both
  arms make results look clean while they discriminate little.
- Keep the stream, versions, model, tokens, and time of each run.
- Count a safeguard stop, a login failure, or a usage limit as an invalid run, apart from a failed one.

Grading:

- Give graders whole files and rendered pictures, mask every skill name and arm path, and scan bundles for leaks.
- Check a model grader against hand labels, and then on fresh ones that did not set its threshold.
- A grader that sees tool inputs without their outputs can believe a false claim.

Keeping it usable:

- A login step that only a person can run blocks an unattended loop of evaluating, fixing, and rerunning.
- Keep runners in one tracked place with paths as arguments. Scratch copies were lost.
- A harness of your own costs upkeep. Version ranges, undocumented file formats, error strings, and price tables all
  break as the products move. For example, promptfoo refuses a Codex SDK outside its range: `<0.170.0` in 0.126.0 and
  `<0.173.0` in 0.128.0 (read from the package files).

[full-evaluation]: https://github.com/jonatsu/agent-skills/blob/815afb7/agent-skills/skill-forge/references/full-evaluation.md
