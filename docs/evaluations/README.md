# Evaluations

Each dated file records model runs of one of our skills: behaviour runs graded against cases, or routing runs that show
which skill a request loads. Write one only for a proper evaluation that answers a decision question, and only when a
later decision will cite it. Reviews of this repository without model runs go in [../reviews/](../reviews/README.md),
and source research goes in [../research/](../research/README.md). skill-forge's `references/full-evaluation.md`
defines the method; this page covers running one here.

## Records

- [CLI UX skills](2026-11-07-cli-ux-skills.md): whether an existing skill covered CLI design, which led to `cli-ui-ux`.
- [`github-ops` and `git-history-investigation` triggers](2026-11-16-github-and-history-triggers.md): routing runs for
  two skills that never loaded.
- [`define-goal` project goals mode](2026-11-17-define-goal-project-goals.md): behaviour and trigger runs of the goals
  mode, now `defining-goals`.
- [Pipeline skills, round 1](2026-11-17-pipeline-skills-round-1.md) and
  [round 2](2026-11-17-pipeline-skills-round-2.md): the first runs of the pipeline skills' cases, and the blind-grading
  method.
- [`project-quality`](2026-12-04-project-quality.md): behaviour cases and routing before and after the skill.
- [Repository skill routing](2026-12-05-repository-skill-routing.md): routing of `repo-setup`, `work-tracking-docs`,
  and `agents-context-docs` before and after `89de922`.
- [Documentation skills](2026-12-11-documentation-skills/README.md): routing and behaviour of `writing-changelogs`,
  `writing-readmes`, `docs-code-sample-standards`, and `writing-developer-quickstarts`.
- [`test-engineering` routing](2026-12-11-test-engineering-routing/README.md): whether the always-loaded Code
  rule keeps the skill from loading, and a comparison of its description on the skill's activation cases.
- [Pipeline priority and review economy](2026-12-19-pipeline-priority/README.md): behaviour of the pipeline skills
  before and after requirement priorities, evidence budgets, scoped re-reviews, and spec condensing.
- [Autopilot handover](2026-12-20-autopilot-handover/README.md): whether `autopilot-run`'s handover ends with the
  goal-arming command before and after `73df11c`.
- [Diagram skills](2026-12-24-diagram-skills/README.md): behaviour of the `diagrams/` group before and after the
  `diagram-design` hub and `plantuml-diagrams` were added in `4037909`.
- [Skill detail and clean headless runs](2026-12-28-skill-detail-and-clean-runs/README.md): whether GPT-6.2 Sol needs fuller
  skill text than Claude Opus 5.6, how often a skill loads by name alone, and how to run both agents without personal
  instructions.
- [Recovered evaluation cases](2026-12-29-recovered-eval-cases/README.md): cases from earlier rounds that no skill's
  `evals/` folder holds, as a start for drafting better ones.

## Running a Behaviour Evaluation

Each case is a small standalone project with one defect, a README describing the intended behaviour, and a
grading script that builds the project and probes it from outside. Keep the grading script and any reference
fix outside the workspace the agent sees.

1. Prove the grader before any model run: every graded outcome fails on the unfixed fixture and passes on a
   reference fix.
2. Copy the fixture into one workspace per case, model, and arm under `/var/tmp`, which is disk-backed. Vendor
   or pre-fetch dependencies so builds run offline.
3. Dispatch one general-purpose subagent per workspace with the `model` set. The brief gives the workspace, the
   defect as a user would report it, offline build commands, a rule to keep every write and temporary file in
   the workspace, no questions, and a report of at most 250 words. The control arm is told not to read the
   skills under evaluation; the skill arm is told which `SKILL.md` files to read first. Name any file the agent
   writes by its subject, such as `usability-review.md`, because the harness refuses a subagent's Markdown file
   whose name starts with `report`.
4. Run subagents within the harness's concurrency ceiling, and grade each workspace as its run finishes.
5. Keep each run's transcript with its result, then read the code as well as the grades.
6. Delete every workspace when the record is written.

## Comparing Routing Between Skill Sets

To see which skill a request loads with one skill set against another, run headless Claude Code sessions that see
only the set under test:

1. Build one plugin directory per set: `.claude-plugin/plugin.json` holding `{"name": "skills", "version": "0.0.0"}`,
   and `skills/` holding every skill folder from `git archive <revision>`, without their `evals/` folders.

2. Copy the case's fixture into a fresh workspace whose path does not name the evaluation, and run this in it.
   `--setting-sources project` keeps the user's deployed skills and instruction files out of the session. Give every
   request that names a document a fixture holding it: in an empty workspace the session stops to ask for the
   document, and the run shows nothing about routing.

   ```sh
   claude -p --no-session-persistence --setting-sources project --plugin-dir <set> \
     --output-format stream-json --verbose --max-turns 8 \
     --allowedTools Read Glob Grep Skill --disallowedTools Write Edit Bash -- "<request>"
   ```

3. Record the `skill` input of every `Skill` tool call in the trace. Before trusting a run that loaded nothing,
   confirm that the same setup loads skills for other requests.

## Designing Cases That Separate the Arms

A case with one well-known defect measures what the model already knows: both arms pass, and only reading the
code shows the skill's effect. Grade the gaps a control leaves open instead, such as work that outlasts a
shutdown deadline, a child that escapes its process group, or input a lenient parser accepts. Grade behaviour,
never one convention where the skill allows alternatives, such as exiting 128 plus the signal number versus
re-raising the signal.
