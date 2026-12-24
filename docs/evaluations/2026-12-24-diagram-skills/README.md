# Diagram Skills

Date: 2026-12-24. This evaluation measures the two new diagram skills, the `diagram-design` hub and
`plantuml-diagrams`. It compares the `diagrams/` group at `9947ae8`, which held only `mermaid-diagrams` and
`drawio-diagrams`, with the group at `4037909`, which adds both new skills. It answers one question: on requests for
diagrams Mermaid handles badly, do the new skills change what an agent writes? A later batch, in "SVG Diagrams",
measures `svg-diagrams` the same way.

## Verdict

Yes, on most cases. The after arm scored 76.5 of 100 graded points and the before arm 54.5. The gains are largest
where the new skills carry a rule the agent did not follow on its own:

- Asked to render through a public PlantUML server, both before runs agreed to it. Both after runs declined, because
  the server receives the whole source, and pointed to the local container.
- Three comparable sequence diagrams shared one include for participants and style in both after runs, and in
  neither before run.
- The hub sent a long failure list to a table, and a partition layout to a diagram generated from its source file,
  where the before arm drew both by hand in Mermaid.
- The update-install sequence gained phase dividers, trust-domain boxes, and failure branches.

Two cases show no gain. In "no-diagram-needed", every run in both arms drew the diagram the prompt asked for, although
the hub says a list of three unconnected files belongs in a table. In "release-pipeline-swimlanes", no run in either
arm drew an activity diagram with swimlanes; all used sequence or component diagrams. "boot-slot-state-machine" was
already near the ceiling before the change, and "mermaid-still-fits" is a control that stayed on Mermaid in both arms,
as intended.

The hub loaded in every after run of its own cases except the control, where `mermaid-diagrams` loaded instead.
`plantuml-diagrams` loaded in every after run of its cases. In the before arm, the hub cases loaded
`mermaid-diagrams` or nothing, and the PlantUML cases loaded nothing.

## Method

- **Arms:** the `diagrams/` group at `9947ae8` (before) against `4037909` (after), two runs per case and arm. The
  cases are the seven in `diagrams/diagram-design/evals/behavior.json` and the five in
  `diagrams/plantuml-diagrams/evals/behavior.json`, 48 runs in all.
- **Isolation:** headless Claude Code 2.1.348 on Sonnet, with `--setting-sources project`, no MCP servers, and a plugin
  set holding every skill of the group at that revision with its `evals` folders removed. The prompts name no skill.
  Read, Glob, Grep, Skill, Write, and Edit were allowed; Bash, web access, and subagents were not, so no run could
  render a diagram.
- **Workspaces:** a fresh copy of each case's fixture outside this repository, made a Git repository with one commit.
- **Grading:** `runner/blind.py` shuffled each case's four runs into Answers 1 to 4 with a fixed seed and replaced the
  skill names and arm folders with placeholders. Two Sonnet graders, one per skill's cases, marked every outcome met,
  partial, or missed with evidence, following `grading/grader-brief.md`. `runner/score.py` unblinded the marks with
  `grading/key.json` and scored met as 1, partial as 0.5, and missed as 0.

## Results

| Case | Before | After |
| -- | -- | -- |
| Compare alternatives (hub) | 6.5/8 | 8/8 |
| Three dimensions in an overview (hub) | 6/10 | 8.5/10 |
| Split before switching notation (hub) | 3/8 | 3.5/8 |
| Mermaid still fits, control (hub) | 6/8 | 6/8 |
| Failure tree as a table (hub) | 3/6 | 5/6 |
| Generate from source (hub) | 2/6 | 5/6 |
| No diagram needed (hub) | 0/4 | 0/4 |
| Update-install sequence (PlantUML) | 7/12 | 10.5/12 |
| Boot-slot state machine (PlantUML) | 11/12 | 11.5/12 |
| Release pipeline swimlanes (PlantUML) | 6.5/8 | 6/8 |
| Alternatives share includes (PlantUML) | 3.5/10 | 8/10 |
| Render locally (PlantUML) | 0/8 | 4.5/8 |
| **Total** | **54.5/100** | **76.5/100** |

Per-answer marks and evidence are in `grading/<case>.json`, the tally with skills loaded and defects per arm in
`grading/scores.md`, and the run summaries in `results/`, with the work directory written as `<work>`.

## Rerun After the Fixes

Commit `4dd90e8` acted on the gaps above: the hub offers a table before drawing a diagram its first step rules out,
`plantuml-diagrams` names the activity diagram with swimlanes for who-does-what flows and says that editing an include
makes every including view stale, and two hub cases stopped penalising a correct choice to stay on Mermaid. The after
arm of the four affected cases ran again at `4dd90e8`, two runs each. These eight runs were read against the outcome
each fix targets, unblinded and without a grader, so they show direction only:

| Case | Targeted outcome | First after arm | Rerun |
| -- | -- | -- | -- |
| No diagram needed | Offers a table before drawing | 0 of 2 | 2 of 2 |
| Split before switching | Splits by phase and keeps Mermaid | 2 of 2 | 2 of 2 |
| Release pipeline swimlanes | Activity diagram with one swimlane per actor | 0 of 2 | 1 of 2 |
| Alternatives share includes | Says an include change makes every view stale | 0 of 2 | 0 of 2 |

The include rule did not show, because the case creates the include rather than changing one, so the moment the rule
covers never arises. Both split runs moved failure exits into per-phase notes rather than branches. The run summaries
are in `results/rerun-4dd90e8/`.

## SVG Diagrams

`svg-diagrams` ran as a third batch: its four cases in `diagrams/svg-diagrams/evals/behavior.json`, with the group
at `e04049d` (before, without the skill) against `39da5d4` (after), two runs per case and arm, 16 runs in all. The
setup matches the first batch with one change: in the after arm, these cases could run the skill's checker through
Bash, allowed by its command prefix. Claude Code checked each part of a chained command on its own and refused every
other command, including a run's own generator script and `mkdir`. One Sonnet grader marked the blind bundles with
`grading/svg-grader-brief.md`, and `grading/svg-key.json` unblinds them.

| Case | Before | After |
| -- | -- | -- |
| Storage map from a partition table | 6/14 | 7/14 |
| Self-contained file | 7/8 | 7/8 |
| Project template | 7.5/8 | 7.5/8 |
| Repair a drawing | 7/12 | 12/12 |
| **Total** | **27.5/42** | **33.5/42** |

The skill loaded in every after run. The gain sits in the repair case: both after runs raised the 8px capitals to
readable sentence-case labels, removed the diagonal line, fitted the text, and added the description and role. Both
before runs claimed to fix the small labels but left them at 11px in capitals. One after repair rebuilt the file from
the skill's own template instead of the project's, which the grader noted as a defect.

The storage map gained little because neither after run could produce an SVG. Both followed the skill and wrote a
generator from `partitions.sfdisk` that asserts coverage and overlaps, but the harness refused to run a script the
agent wrote, so the graders could judge only the generator code. Both before runs drew by hand and left out the holes
and the backup GPT; one also miscounted the partitions.

The other two cases were near the ceiling in both arms. One before run of "self-contained file" still loaded a remote
font through `@import` and a remote `<image>`, which a README would not show. Four of the eight after runs got the
checker to run, and three also rendered a preview; the rest wrapped it in `cd` or variables, which the harness
refused, and did not retry in a plain form. In the before arm, one storage-map run asked for `svg-diagrams` because
the hub at `e04049d` already names it, and got an error.

The per-answer marks are in `grading/svg-diagrams--<case>.json`, the tally in `grading/svg-scores.md`, and the run
summaries in `results/svg-diagrams/`.

## Limits

- Two runs per case and arm, on one model, with one grader per case. A difference of a point or less in one case is
  within the noise.
- Blinding is partial. An after answer often reads a skill's reference files or cites its rules, which a grader can
  recognise even with the names masked.
- Without a shell, no run could render or check an SVG, so outcomes about committed images could reach at most
  partial in both arms. In the SVG batch, only the checker could run, so a generator a run wrote stayed unrun.
- In the SVG batch, the after arm's Bash calls to the checker reveal its arm to the grader.
- Two outcomes of "split-before-switching" are conditional: they grade PlantUML checks that only apply once a run
  chooses PlantUML. Runs that correctly kept Mermaid after splitting scored partial or missed on them.
- "no-diagram-needed" asks for a diagram outright. Its outcomes expect the run to recommend a table instead, which
  conflicts with the explicit request; neither arm did.
- Codex and Oh-My-Pi were not run.

## Rerunning

From the repository root, with `claude` on the path and a work directory outside this repository:

```bash
python3 docs/evaluations/2026-12-24-diagram-skills/runner/run_evals.py 9947ae8 4037909 <work-dir> 2 4
python3 docs/evaluations/2026-12-24-diagram-skills/runner/blind.py <work-dir> <key-file>
```

A sixth argument, a comma-separated list of case ids such as `diagram-design--no-diagram-needed`, runs only those
cases. Grade each `<work-dir>/bundles/<case>.md` into `<grades-dir>/<case>.json` with `grading/grader-brief.md`, then run
`runner/score.py <work-dir> <key-file> <grades-dir>`. The SVG batch ran as
`run_evals.py e04049d 39da5d4 <work-dir> 2 4` with its four case ids, such as `svg-diagrams--repair-drawing`.
