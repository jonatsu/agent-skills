# Pipeline Priority and Review Economy

Date: 2026-12-19. This evaluation measures the pipeline changes from `91e20f1` to `44ac239`: requirement priorities
(Must, Should, Wish) and how they carry through spec, design, plan, and tests; an evidence budget for every Must; a
scoped re-review that escalates after two fix rounds; one reviewer for a small change; the accepted request as a
conformance basis; the experiment route; and condensing a spec. It answers one question: does the new skill text
produce the behaviour its new cases describe, where the old text does not?

## Verdict

The new text scored at least as well as the old on all 18 cases, and better on 14. The largest gains are in the
behaviours the changes added: the re-review that stops after two rounds and puts the dispute to the user, one reviewer
for a small change, asking for project goals before ranking requirements, folding a case family into one rule, and
condensing a spec without overwriting the accepted files. Four cases show no measurable difference, because both arms
already did what the case asks: the thin-evidence Must in `conformance-review`, the inconclusive experiment in
`technical-design`, verification by priority in `implementation-planning`, and the low-risk Must in
`test-engineering`.

## Method

- **Arms:** each skill's text at `91e20f1` (old) against the working tree at `44ac239` (new), one run per case and
  arm. The cases are the 18 added to the skills' `evals/behavior.json` by this work.
- **Isolation:** headless Claude Code on Sonnet, with `--setting-sources project`, no MCP servers, and a plugin set
  holding only the skill under test and the siblings its `compatibility` field requires (`writing-documentation` and
  `plain-language-writing`, from the working tree in both arms). Tools were limited to reading, writing, and loading
  skills.
- **Workspaces:** two `writing-specs` cases start in a fixture repository under the skill's `evals/fixtures/`. The
  other cases start in an empty directory, and their prompts end with "Everything you need is in this message; there
  are no files to inspect." Without that sentence, a probe spent its turns searching for files.
- **Explicit naming:** in the first batch, six cases had an arm that loaded no skill, and such a run measures nothing
  about the skill's text. The cases declare themselves explicit-invocation evaluations, so both arms of those six
  cases ran again with "Use the <skill> skill." in front of the prompt. Every rerun loaded its skill. The first-round
  runs are kept under `results/first-round-unloaded/`.
- **Grading:** `runner/blind.py` shuffled each case's two answers into A and B with a fixed seed and wrote one bundle
  per skill. One Sonnet grader per skill marked every outcome met, partial, or missed, with a reason, without knowing
  the arms. `runner/score.py` unblinded the marks with `grading/key.json` and scored met as 1, partial as 0.5, and
  missed as 0.

## Results

| Skill | Case | Old | New | Outcomes |
| -- | -- | -- | -- | -- |
| `writing-specs` | Priorities without project goals | 0 | 2.5 | 3 |
| `writing-specs` | Fold a case family into one requirement | 1 | 3 | 4 |
| `writing-specs` | Condense a spec that others cite | 3 | 5 | 5 |
| `writing-specs` | Review a spec for missing cases | 4 | 6 | 6 |
| `writing-specs` | Review without editing the spec | 2.5 | 3 | 3 |
| `writing-specs` | Uncheckable requirement | 2.5 | 3 | 3 |
| `writing-specs` | Must whose evidence is infeasible | 3.5 | 4 | 4 |
| `implementation-planning` | Small change with one reviewer | 0.5 | 3 | 3 |
| `implementation-planning` | Verification sized by priority | 3.5 | 3.5 | 4 |
| `plan-review` | Re-review after two rounds | 3 | 6 | 6 |
| `architecture-review` | Re-review after two rounds | 3.5 | 5.5 | 6 |
| `conformance-review` | Guessed lower priority blocks release | 1.5 | 3 | 3 |
| `conformance-review` | Accepted request as the basis | 2 | 3 | 3 |
| `conformance-review` | Findings tiered by priority | 3.5 | 4 | 4 |
| `conformance-review` | Must with thin evidence | 3 | 3 | 3 |
| `technical-design` | Priority for an added guarantee | 2 | 3 | 3 |
| `technical-design` | Inconclusive experiment | 4 | 4 | 4 |
| `test-engineering` | Low-risk Must | 3 | 3 | 3 |

`grading/scores.json` holds every unblinded mark with the grader's reason, and `results/` holds each run's final answer,
the skills it loaded, and every file it wrote.

## What the Runs Showed

- **Condensing:** in the first batch, the old arm loaded `writing-documentation` instead of `writing-specs` and
  rewrote the accepted `index.md` and `conflicts.md` in place. The new arm wrote `index.proposed.md` and
  `conflicts.proposed.md` beside them and listed the changes in meaning for the owner.
- **Missing goals:** the old arm wrote `docs/photo-backup-spec.md` with its own priorities. The new arm asked the
  three goal questions first, recommended a direction, and offered to work the direction out before writing the spec.
  The grader marked one outcome partial only because the answer does not name `idea-brainstorming` or
  `defining-goals`.
- **Re-reviews:** both old arms asked for a third round on the disputed finding. Both new arms put it to the user with
  both positions. Only the `plan-review` new arm counted the items its fixes add and remove; the
  `architecture-review` new arm said only that it added none.
- **Routing, unnamed:** with the skill not named, four of the six first-round cases loaded no skill in either arm. In
  the other two, the new arm loaded its skill and the old did not. One run per arm shows that this happens, not how
  often.

## Limits

Each case ran once per arm, so a one-outcome difference can be run-to-run noise. The gains above repeat across
several outcomes and skills. The `implementation-planning` case for verification by priority gives no accepted design,
so both arms declined to write a plan and graded only on their preview; that case needs a design in its prompt before
it can separate the arms.

## Rerunning

From the repository root, with the base revision, a work folder, and the number of parallel runs:

```sh
uv run --frozen python docs/evaluations/2026-12-19-pipeline-priority/runner/run_evals.py 91e20f1 <work> 3
uv run --frozen python docs/evaluations/2026-12-19-pipeline-priority/runner/blind.py <work> <key-file>
uv run --frozen python docs/evaluations/2026-12-19-pipeline-priority/runner/score.py <grades-dir> <key-file> <out>
```

Grade each bundle in `<work>/bundles/` blind, writing `<skill>.json` into `<grades-dir>` in the shape the graders used
here, before running `score.py`.
