---
name: project-quality
description: Review a whole project for how easily its people use, adapt, and maintain it, fix the findings the user approves, or set a new project's quality bar. Use when asked whether a project is maintainable or user-friendly, to refresh an existing project as a whole, for a question that crosses setup, docs, interfaces, and code, such as whether a newcomer can get it running from a clean checkout, or to set the qualities a new project must keep. Checker and tracked-file audits go to repo-audit, a single change to change-review, a system's structure to architecture-review, and one surface alone to its own skill, such as coding-standards or cli-ui-ux.
license: MIT
metadata:
  author: Joonas Onatsu
---

# Project Quality

A project is good to work with when its people can find their way around it, change it safely, extend it, adapt it to
their own needs, use its interfaces, and trust its docs. No standard defines "user-friendly" or "maintainable" for a
whole project, and their meaning shifts with the project. The qualities below are project-level readings of ISO/IEC
25010:2023, ISO 9241-110:2020, and the OpenSSF Best Practices criteria. Each one is proved by a scenario walked
through the project, never by a score.

## What This Skill Owns

This skill owns what crosses the project's surfaces: the scenario walkthroughs, which pass through layout, code,
interfaces, and docs at once; one report on the whole; a project's quality bar; and fixing approved findings with a
recheck. It carries everything those jobs need, so it works when no other skill is installed.

Each surface also has a specialist skill. When a surface shows several findings and its skill is available, load it
for that surface and merge its findings into this report:

- code practice, such as naming, size, duplication, and errors: `coding-standards`;
- the structure of the system, its module dependencies and domain boundaries: `architecture-review`;
- whether docs are still true, and how the docs are laid out: `context-architecture`;
- the README and other landing documents: `repo-landing-docs`;
- guides, references, and runbooks: `writing-documentation`;
- a command-line tool or the project's task commands: `cli-ui-ux`;
- any other interface people operate: `usability-engineering`, and `accessibility-engineering` when the users call
  for it;
- checkers, hooks, and tracked-file hygiene: `repo-audit` and `repo-setup`.

## Name the People

Every quality is relative to someone. Write two lines before judging anything, one for who uses the project and one
for who changes it, each with one typical task. "Home users who install it on a NAS and back up a laptop" and "the
author and occasional contributors, who add a new storage backend" are enough.

Take the lines from the request, the project goals, or what the repository shows, and mark an inferred line as
inferred. Ask the user only when a wrong guess would change a verdict or a consequential decision. Treat the lines as
working assumptions: revise them when the project changes, and leave user research to the project. A program or an
agent that calls an interface is judged by that interface's contract, not as a person.

## The Qualities

Each quality has its meaning in a project and the scenario check that proves it. The scenarios, and the questions and
common findings for each quality, are in [references/quality-checks.md](references/quality-checks.md).

- **Organized.** A reader can tell where a change belongs and what it will touch. Check: take a typical change and
  name the parts it touches, from the layout and docs alone.
- **Changeable.** A change stays local, and a check catches what it breaks. Check: trace the same change and count
  the components it touches, then name the test or check that would catch a regression.
- **Extensible.** A planned kind of addition goes in without reworking the core. Check: take a plausible extension,
  such as another backend, format, or command, and find where it goes and what else must change.
- **Adaptable.** Someone else can fit it to their own environment and needs, efficiently and without guesswork.
  Check: take a supported change of environment or need and follow how it is done. Configuration is one way; a
  documented, contained edit is another.
- **Usable.** Each interface fits the task, explains itself, behaves as expected, is learnable, keeps the user in
  control where it matters, and handles mistakes. Check: walk a typical task through each interface.
- **Documented.** A newcomer can tell what the project is for and get it working, a maintainer finds what a change
  needs, and every doc is correct, complete, and current. Check: walk a newcomer from a clean checkout to first use,
  and walk one maintainer task.

One walkthrough crosses them all: from a clean checkout to a working variant fitted to another user's needs. Run it
in every full review.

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

3. Choose the scenarios. Prefer real ones: a recent commit for the typical change, an open issue or a TODO entry for
   the extension or the change of need. Invent one only when the project has none, and say so.

   When a scenario's surface is too large to read yourself, such as a big docs tree or a toolchain, give it a
   read-only lane that loads that surface's skill and keeps the execution limits of step 4. Treat what the lane
   reports as claims: check each against the project before it enters the report, and keep the judgment across
   surfaces yourself. `dispatching-subagents` covers running the lanes. Without subagents, read the surface
   yourself as far as the scenario needs, and name in the report what you did not cover.

4. Walk each scenario as the reference describes. Run a command in place only when its documentation or source shows
   that it only reads, such as `sha256sum -c` or `git log`. Run every other documented command in a throwaway copy, with
   `HOME` and any install target pointed inside the copy, and treat a probe such as `--help` as a run, since a tool
   without an argument parser runs in full. When unsure, use the copy. Installs may download the project's declared
   dependencies from its configured package index into that copy; ask before any other command that could reach a
   service, an account, a device, or a path outside it. Where running is unsafe or not authorized, walk by reading.

5. Judge each quality with its questions in the reference.

6. Write the report.

Give every scenario and every quality one state: passed, failed, not applicable with its reason, or unverified,
which means it was only read or could not be run; where a quality's check is inspection, as for Organized, an
inspection verifies it. A quality fails when an observed Must fix or Should fix finding touches it, and its state names
those findings. With only predicted ones it stays unverified. The review is done when each has its state.

## Report Shape

1. **Verdict**: `Ready`, `Ready after changes`, or `Not ready`, then one sentence saying whether the project's people
   can use, adapt, and maintain it, and what to fix first. Any open Must fix finding rules out `Ready`. Use
   `Not ready` when the project needs restructuring rather than local fixes, or a decision only the user or the
   project's owner can make.
2. **Scope**: the people lines, what was examined, the specialist skills loaded, and the state of each scenario and
   each quality.
3. **Findings**, most consequential first, tagged `F1`, `F2`, and so on. Each gives its tier, the quality, where it
   is, what the person in the scenario meets and what it costs them, the evidence, and the fix. Mark a finding seen
   in a run as observed, and one reasoned from reading as predicted. A merged specialist finding keeps its skill's
   name, such as "from `cli-ui-ux`".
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
report is saved in the repository, put it in `docs/reviews/YYYY-MM-DD-<subject>.md`, or in the repository's own home for
reviews, never with research notes.

## Fix

Fix only the findings the user approved, in an order where each fix stands on the ones before it. Before fixing a
finding on a specialist's surface, load that skill when it is available. Land each logical change as its own verified
commit, with the project's checks passing. A fix that changes an interface other people or programs rely on is a
breaking change: ask before making it, even when the finding was approved.

After each fix, rerun every scenario the fix touched, not only the one that found it. The work is done when every
approved finding is fixed and its scenarios pass, or is reported with what blocks it, and the report names each
commit.

## Set the Bar

A quality bar tells every later session which qualities matter most for this project and how each is checked, so
nobody has to ask for them again.

1. Write the two people lines.
2. Propose a weight for each quality: primary, normal, or not relevant, with a reason for each primary and each not
   relevant one. The user decides the weights.
3. Give each primary quality one concrete check that the project must keep passing, phrased as its scenario. Examples:
   "a new contributor gets the tests running from the README alone", "a new storage backend is one new module and a
   configuration entry". Keep the bar to a few checks, because a long one goes unread.
4. Hand the bar to whoever records it:
   - When a goals session asked for it, as `defining-goals` does, return the proposed weights and checks to that
     session. It confirms them with the user and records them with the goals.
   - Otherwise, once the user confirms, record the bar as a constraint with the project's goals, or where the user
     chooses when the project has none. Make sure the always-loaded instruction file, such as `AGENTS.md`, points to
     it, so every session loads it.

When the user declines a bar, record that decision where the bar would go, so later sessions do not propose it
again. Revisit the bar when the project's goals or people change, as it matures with the design.

The bar is set when the user has confirmed or declined it, and the result is written down where every session finds
it.

## Attributions

See [ATTRIBUTIONS.md](ATTRIBUTIONS.md) for the standards and research this skill is based on.
