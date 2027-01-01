---
name: project-quality-review
description: Review a whole project for how easily its people use, adapt, and maintain it, fix the findings the user approves, or set a new project's quality bar. Use when asked whether a project is maintainable or user-friendly, to refresh an existing project as a whole, for a question that crosses setup, docs, interfaces, and code, such as whether a newcomer can get it running from a clean checkout, or to set the qualities a new project must keep. Checker and tracked-file audits go to repo-audit, a single change to review-code-changes, a system's structure to architecture-review, and one surface alone to its own skill, such as coding-standards or cli-ux-design.
license: MIT
metadata:
  author: Joonas Onatsu
---

# Project Quality Review

A project is good to work with when its people can find their way around it, change it safely, extend it, adapt it to
their own needs, use its interfaces, and trust its docs. No standard defines "user-friendly" or "maintainable" for a
whole project, and their meaning shifts with the project. The qualities below are project-level readings of ISO/IEC
25010:2023, ISO 9241-110:2020, and the OpenSSF Best Practices criteria. Each one is proved by a scenario walked
through the project, never by a score.

## What This Skill Owns

This skill owns what crosses the project's surfaces: the scenario walkthroughs, which pass through layout, code,
interfaces, and docs at once; one report on the whole; a project's quality bar; and fixing approved findings with a
recheck. It carries everything those jobs need, so it works when no other skill is installed.

Each surface also has a specialist skill. When a surface shows a consequential finding or several related findings,
load its specialist if available. Merge the specialist's findings into this report:

- code practice, such as naming, size, duplication, and errors: `coding-standards`;
- the structure of the system, its module dependencies and domain boundaries: `architecture-review`;
- settling or revising unclear or conflicting project goals with the user: `define-goals-and-targets`;
- whether docs are still true, and how the docs are laid out: `documentation-architecture`;
- the README: `readme-writing`;
- CONTRIBUTING, SECURITY, and the other common repository documents: `repo-community-docs`;
- guides, references, and runbooks: `documentation-writing`;
- a command-line tool or the project's task commands: `cli-ux-design`;
- any other interface people operate: `usability-engineering`, and `accessibility-engineering` when the users call
  for it;
- checkers, hooks, and tracked-file hygiene: `repo-audit` and `repo-setup`.

## Name the People

Every quality is relative to someone. Write two lines before judging anything, one for who uses the project and one
for who changes it, each with one typical task. "Home users who install it on a NAS and back up a laptop" and "the
author and occasional contributors, who add a new storage backend" are enough.

Take the lines from the request, the project goals, or what the repository shows, and mark an inferred line as
inferred. Ask the user only when a wrong guess would change a verdict or a consequential decision. Treat the lines as
working assumptions and revise them when the evidence changes. When an agent contributes code, include it in the
contributor line and follow the instructions it can discover from a fresh session. Judge programs and agents
that consume an interface against that interface's contract.

## The Qualities

Each quality has its meaning in a project and the scenario check that proves it. The scenarios, and the questions and
common findings for each quality, are in [references/quality-checks.md](references/quality-checks.md).

- **Organized.** A reader can predict where to find or put related code, guidance, and helper tools.
- **Changeable.** The code has clear boundaries, and a maintainer can trace the effects of a change and check it.
- **Extensible.** A planned kind of addition goes in without reworking the core. Check: take a plausible extension,
  such as another backend, format, or command, and find where it goes and what else must change.
- **Adaptable.** Someone else can fit it to their own environment and needs, efficiently and without guesswork.
  Check: take a supported change of environment or need and follow how it is done. Configuration is one way; a
  documented, contained edit is another.
- **Usable.** Each interface fits the task, explains itself, behaves as expected, is learnable, keeps the user in
  control where it matters, and handles mistakes. Check: walk a typical task through each interface.
- **Documented.** Readers can find and understand the project's purpose, scope, and goals. They can follow current
  guidance to finish their work.

## Choose the Mode

- **Review**: judge an existing project as a whole, or a question that crosses its surfaces, and report. Read-only.
- **Fix**: land the findings the user approved from a review.
- **Set the bar**: choose a project's quality bar, for a new project, when its goals are set, or at design time.

A request to refresh, clean up, or improve a project as a whole is a review followed by fix: review first, and fix
only what the user approves.

## Review

1. Read the README, the instruction files, the project goals and any recorded quality bar, the layout, the build and
   test commands, the docs, and each interface. When a bar is recorded, its checks lead the review.

2. Write the two people lines.

3. Choose the scenarios from [the walkthroughs](references/quality-checks.md#walk-the-scenarios). In a full review,
   cover first use and first contribution separately. Prefer a recent change or open issue for the contribution.
   If you invent a scenario, say so.

   When a scenario's surface is too large to read yourself, such as a big docs tree or a toolchain, give it a
   read-only lane that loads that surface's skill and keeps the execution limits of step 4. Treat what the lane
   reports as claims: check each against the project before it enters the report, and keep the judgment across
   surfaces yourself. `subagent-delegation` covers running the lanes. Without subagents, read the surface
   yourself as far as the scenario needs, and name in the report what you did not cover.

4. Walk the scenarios within the authority granted for the review. Run a command in place only when its documentation
   or source shows it has no side effects. Run other commands, including uncertain `--help` probes, in an isolated
   copy. Point `HOME` and install targets into the copy. Keep test changes in the copy and remove it when finished.
   A copy can still reach real services, accounts, devices, and data. Ask before accessing them unless that access
   is already authorized. This includes fetching dependencies or build tools. Use offline mode with cached or
   vendored dependencies when available. If execution is unsafe or unauthorized, walk by reading and identify what
   could not be verified.

5. Judge each quality with its questions in the reference. In a full review, check project direction under
   [Documented](references/quality-checks.md#documented) and trace code boundaries under
   [Changeable](references/quality-checks.md#changeable).

6. Write the report.

Give every scenario and every quality one state: passed, failed, not applicable with its reason, or unverified,
which means the check lacks the evidence it needs. Inspection can verify layout or conflicting statements. A
prediction about what happens at runtime stays unverified until tested. A quality fails when evidence confirms a
Must fix or Should fix finding that touches it. Name those findings in its state. The review is done when every
scenario and quality has a state.

## Report Shape

1. **Verdict**: `Ready`, `Ready after changes`, or `Not ready`, then one sentence saying whether the project's people
   can use, adapt, and maintain it, and what to fix first. Any open Must fix finding rules out `Ready`. Use
   `Not ready` when the project needs restructuring rather than local fixes, or a decision only the user or the
   project's owner can make.
2. **Scope**: the people lines, what was examined, the specialist skills loaded, and the state of each scenario and
   each quality. Report the first-use and first-contribution evidence separately.
3. **Findings**, most consequential first, tagged `F1`, `F2`, and so on. Each gives its tier, the quality, where it
   is, what the person in the scenario meets and what it costs them, the evidence, and the fix. Mark a finding seen
   in a run or confirmed by inspection as observed. Mark an untested consequence as predicted. A merged specialist
   finding keeps its skill's name, such as "from `cli-ux-design`".
   - **Must fix**: a person in a scenario fails, loses work, or is misled, such as setup steps that no longer work
     or docs that describe removed behaviour.
   - **Should fix**: they succeed only with effort or guesswork, and it may wait for a recorded follow-up. With more
     than a handful, list them under headings by surface or shared cause, each still with its own tag, evidence, and
     fix, so the user can approve one and defer another.
   - **Consider**: an optional improvement. Report at most five, and say how many you left out.
4. **Unverified**: suspicions the evidence does not support yet, each with the check that would settle it.
5. **Next checks**: the commands, reviews, and user tests still to run. When the project has goals but neither a
   recorded quality bar nor a recorded decision to have none, offer to set one, as Set the Bar describes.
6. **What holds**, only when something specific should survive a revision: at most two sentences, with its location.

Leave out scores, grades, and percentages: they claim a measurement nobody made. A count of findings is fine. When the
report is saved in the repository, put it in `<reviews-folder>/YYYY-MM-DD-<subject>.md`, where `<reviews-folder>` is the
repository's own home for reviews (`docs/reviews/` when it has none), never with research notes.

## Fix

Fix only the findings the user approved, in an order where each fix stands on the ones before it. Before fixing a
finding on a specialist's surface, load that skill when it is available. Check the guidance affected by each fix.
Update it in the same change when the approved scope covers it. If the scope excludes a needed update, report the gap
before landing the fix. Land each logical change as its own verified commit, with the project's checks passing.
A fix that changes an interface other people or programs rely on is a breaking change: ask before making it, even
when the finding was approved.

After each fix, rerun every scenario the fix touched, not only the one that found it. The work is done when every
approved finding is fixed and its scenarios pass, or is reported with what blocks it, and the report names each
commit.

## Set the Bar

A quality bar tells every later session which qualities matter most for this project and how each is checked, so
nobody has to ask for them again.

1. Write the two people lines.
2. Propose a weight for each quality: primary, normal, or not relevant, with a reason for each primary and each not
   relevant one. The user decides the weights.
3. Give each primary quality a concrete scenario it must keep passing. Give first use and first contribution a check
   each, even if they exercise the same quality. Give contributor work more attention when setup, code boundaries,
   or verification make it harder. Keep the bar short by using scenarios that cover several qualities.
4. Hand the bar to whoever records it:
   - When a session that sets the project's goals asked for it, return the proposed weights and checks to that session.
     It confirms them with the user and records them with the goals.
   - Otherwise, once the user confirms, record the bar as a constraint with the project's goals, or where the user
     chooses when the project has none. Make sure the always-loaded instruction file, such as `AGENTS.md`, points to
     it, so every session loads it.

When the user declines a bar, record that decision where the bar would go, so later sessions do not propose it
again. Revisit the bar when the project's goals or people change, as it matures with the design.

The bar is set when the user has confirmed or declined it, and the result is written down where every session finds
it.

## Attributions

See [ATTRIBUTIONS.md](ATTRIBUTIONS.md) for the standards and research this skill is based on.
