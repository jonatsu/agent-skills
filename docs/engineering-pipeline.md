# Engineering Pipeline

This document states how the core engineering skills are intended to fit and work together, from a vague,
unformed idea to an actionable one, and from there through a spec, a design and a plan to completed work. The
skills were built one at a time, and each describes only its own neighbors; this is the one place that describes
the whole. Where a skill
and this document disagree, the disagreement is a finding to resolve, not a silent correction in either
direction.

No agent loads this file. Agents reach the pipeline through each skill's description and the handoff each skill
names. The intended reader is whoever changes a pipeline skill or reviews the pipeline as a whole.

## Principles

The pipeline lets an agent take work from an unformed idea to verified, landed work while the user stays in charge of
direction, and without the user having to keep steering it. The user should not need to remind agents to set goals,
write things down, test first, review independently, or keep the project usable and maintainable: the skills carry
that, and each one hands to the next at the right moment. A review of the pipeline judges the skills and this document
against these principles.

01. **Direction belongs to the user; execution belongs to the agent.** The user decides goals, scope, product policy,
    and anything hard to reverse or outward-facing. Inside a settled direction, the agent proceeds without asking for
    approval at every step, and asks only when a decision is genuinely the user's.
02. **Goals and constraints bound everything.** Project goals, constraints, and the quality bar sit above the chain.
    Every later document stays inside them, and every piece of work carries goals and a success signal sized to it.
    Goals can be several, ranked or equal, and they mature as the design does; conflicts are surfaced, never resolved
    silently.
03. **A chain of documents, each with one owner.** The idea draft, spec, design, plan, run goal, code, and conformance
    report each answer one question and are written by one skill. A later stage never decides what an earlier one
    owns; it routes back. A document is skipped when its question is already answered, never written just to fill a
    stage.
04. **Proportion.** A small, clear change takes the short path; a large or uncertain one gets the full chain. The
    skills pick the lightest path that is still safe, and say when work has outgrown it.
05. **Evidence before claims.** Done means verified by output produced after the last change: tests that went red
    before green, checks that pass, and a conformance review against the governing documents. A run that stopped is
    reported as stopped, never as met.
06. **Independent review at the gates.** Correctness, plan, design, security, conformance, and whole-project quality
    are reviewed by a reviewer other than the implementer, in one shared report shape, with no scores. Only the user
    waives a required review.
07. **Unattended runs end cleanly.** An autopilot run never waits on a prompt nobody will answer: it finds answers in
    the documents, makes reversible calls and records them, parks what only the user can decide, and ends on its own
    with a report the returning user can act on.
08. **The result is usable and maintainable by people.** Projects the pipeline produces, often largely by agents, stay
    easy for their people to understand, change, extend, adapt, and use. Their docs and instruction files are correct,
    current, and orient a newcomer: what the project is, its stack, how to run each task, and where things live.
09. **Skills are self-contained and agree with each other.** Each skill is complete for its own job and names siblings
    for depth only. Two skills never claim the same request, every handoff names a skill and section that exist, and a
    rule shared by several skills says the same thing in each.
10. **Plain language throughout.** Every document, for people or agents, follows ISO 24495-1: readers find what they
    need, understand it, and can use it.
11. **Importance sets the effort.** Every commitment carries a priority set by what a breach costs: Must blocks a
    release, Should is a tracked gap, and Wish is no defect. A project's own labels map onto these by the same
    consequence. The goals guide the proposal; where they are missing or unclear, they are brainstormed and set
    first. The owner settles the Must list. Priority travels with the commitment from spec to design, plan, tests,
    and conformance, and decides how much each is written down, reviewed, and verified. Every Must needs evidence, or
    the owner's recorded waiver, before release, and a review round converges rather than growing the document.

## The document chain

The pipeline is a chain of documents. Each document answers one question, is written by one skill, and is the
reference that later work is checked against. A later document never decides what an earlier one owns: the
design does not set product policy, the plan does not choose architecture, and the code does not quietly change
the plan. When a stage finds an earlier document missing or unsettled, it routes back to the skill that writes it
instead of guessing forward.

| Document | What it is | Written by | Used or checked by |
| -- | -- | -- | -- |
| Project goals | What the project should reach, its targets and constraints, and who decides | `define-goals-and-targets` | Every later document and session |
| Idea draft | A direction worth pursuing, with one observable sign of success | `idea-brainstorming` | The spec, or the design when no spec |
| **Spec** | What the finished product must do, and how its acceptance is judged | `writing-specs` | Design, plan, conformance review |
| Design | How the system will do what the spec says, including how it fails | `technical-design` | Plan, conformance review |
| Plan | The work in dependency order, each unit with its verification and review | `implementation-planning` | Build, conformance review |
| Run goal | When an unattended run is finished, and the evidence that proves it | `autopilot-run` | The harness goal loop |
| Code | The change itself, landed as small verified commits | `incremental-implementation` | Unit review, conformance review |
| Conformance report | Whether the code matches the spec, design, and plan, with every mismatch | `spec-conformance-review` | Closes the work, or sends it back |

```mermaid
flowchart TD
    goals[[Project goals<br/>define-goals-and-targets]] -.->|bound every stage| draft
    idea([Idea or request]) --> draft[Idea draft<br/>idea-brainstorming]
    draft --> spec[Spec<br/>writing-specs]
    draft -->|small, behavior already clear| design
    spec --> design[Design<br/>technical-design]
    design -->|grows large: propose a spec| spec
    design --> plan[Plan<br/>implementation-planning]
    plan --> goal[Run goal<br/>autopilot-run]
    plan -->|attended run| code
    goal --> code[Code<br/>incremental-implementation]
    code --> report[Conformance report<br/>spec-conformance-review]
    report --> done([Verified work, merged when authorized])

    report -.->|mismatch in the code| code
    report -.->|requirement gap or change| spec
    report -.->|technical gap| design
    report -.->|evidence gap| plan
    plan -.->|design gap| design
    design -.->|purpose or scope changed| draft
    design -.->|uncertain premise| experiment([Time-boxed experiment])
    experiment -.->|result or accepted risk| design
```

Each document ends with a handoff: the accepted document, plus one confirmation from the user that it says what
they meant. That confirmation is about fidelity; it does not authorize the next stage's work unless the user's
request already did. A document is skipped when its question is already answered, because a document written only
to fill a stage has no reader.

## The spec

The spec is the formal, written statement of what a finished product, app, tool, or feature must do: who uses it,
what they do with it, the behavior they observe, the constraints it must respect, how acceptance is judged, what
is out of scope, and who may change the spec. It names no components, files, or tasks; those belong to the design
and the plan. It is what the conformance review checks the finished work against, so without a spec the closing
check has only the design and plan to go on, or, for a small change, the accepted request that states its
acceptance.

A spec states each requirement at the level where the smaller cases derive from it, so designers, testers, and
reviewers can read and check all of it. Its priorities decide which requirements block a release.

Whether to write one is the user's decision. A small change whose behavior is already clear goes straight to
design. When a design grows large, the agent proposes writing a spec first and the user decides; "large" means
the design is fixing user-visible behavior, journeys, or acceptance that nobody has written down. The spec lives
where the repository's convention puts it; without one, the agent proposes `docs/<name>-spec.md` and asks.

## Each stage

**Project goals.** `define-goals-and-targets` agrees with the user what the whole project should reach: its goals and why
they matter, the targets that show progress, the constraints every change must respect, and who decides a change. A
quality bar from `project-quality-review` can be one of the constraints. They sit above the
chain rather than in it: every later document must stay inside them, and they can be written for a new project or added
to an existing one at any time without running the stages again. The user chooses where they live, and `AGENTS.md`
points to them so every session loads them.

**Work goal.** Each piece of work carries its own goals and a success signal, set with the user and sized to the
work; "target" means the same as goal here, and "success criteria" the same as success signal. A brainstorm heading
to a next stage proposes them, and its success signal may stay provisional. The spec traces each goal to acceptance,
the design gives the system as a whole a success signal, the plan gives every milestone a done criterion, and a
large or uncertain unit or slice may get its own sub-goal. Work can belong to no project, such as a one-off task or a
small patch to a fork. Where project goals exist, the work's goals stay inside them, and a plan that covers most of
its project points to the project goals instead of restating them. Each stage proposes `define-goals-and-targets`
when goals are missing, and stops proposing once the user declines.

**Idea draft.** `idea-brainstorming` widens the possibilities, then narrows to a direction, and saves it as a
draft marked incomplete. It hands to `writing-specs` when user-visible behavior or acceptance needs a durable
contract, and straight to `technical-design` when the direction is small and its behavior already clear. The stage
that takes it over moves the draft into its own home and rewrites it there, so the draft's history follows the document
it became.

**Spec.** `writing-specs` turns an accepted direction into the spec described above. It is ready when a designer
can realize it without inventing product policy. Its review branch judges an existing spec against the same standard.

**Design.** `technical-design` decides how the system realizes the spec, or the accepted request when there is no spec:
architecture, interfaces, data flow, failure and recovery, compatibility, migration, and rollout. Before it hands off,
`clarifying-interview` pressure-tests its load-bearing, hard-to-reverse decisions, `architecture-review` reviews it
independently, and the user confirms the whole design once. `architecture-styles` helps choose the application's
structure. Its "Settle System Qualities" step runs `system-design`, which turns quality targets into numbers, estimates
capacity, and shapes components, data, and deployment around them. A sizing question on its own goes straight to
`system-design`. When a consequential premise stays uncertain, the design proposes a time-boxed experiment, and the
decisions resting on it stay provisional until its result or the owner's acceptance of the risk.

**Plan.** `implementation-planning` turns the accepted design into dependency-ordered units, each with its verification
and its review stage: before implementation, after each substantive unit, after corrections, and at final integration.
The final integration gate includes the conformance review. A plan with several units or risky work gets a `plan-review`
before it is built. Its Planning Terms section defines the words the planning and execution skills share: roadmap item,
outcome, run, implementation plan, unit, slice, execution record, and follow-up.

**Run goal.** `autopilot-run` turns the plan's final gate, or a bounded request's own result, into a goal condition: the
end state, the closing evidence, the most important boundary, and a stop clause. In the running harness's goal loop, that
condition keeps an unattended run working until the evidence exists. An attended run may skip it. For an unattended run
on a task list, the skill also covers the handover before the user leaves and the run itself.

**Code.** `incremental-implementation` lands one verified slice at a time, test-first through
`test-driven-development` where a focused test can state the result, keeping every commit green and reversible.

**Conformance report.** `spec-conformance-review` compares the delivered work with the spec, design, and plan,
classifies each mismatch by cause, and sends it to the owner: a code defect back to implementation, a gap in a
document back to the skill that writes it. It supplements code, security, and test review; it replaces none of
them.

## Review lanes

The plan names an independent review after each substantive unit and at final integration. Each harness supplies
that reviewer in its own way, as a subagent or a separate session. A review skill the implementer runs in its own
session is a self-review: it fills an independent gate only where the plan allows a documented self-review for that
unit, as `implementation-planning` does for small, low-impact changes.
Whichever supplies it, `review-code-changes` holds the method: correctness first, then maintainability.

## Skills used at any stage

- `clarifying-interview` reaches a shared understanding of a plan, design, problem, or decision, one question at a time.
  The design stage uses it as its pressure test.
- `domain-modeling` settles terms while a spec or design is still moving, and keeps the glossary current.
- `stakeholder-questionnaire` turns a decision the user cannot answer alone into questions for whoever can.
- `test-driven-development` and `test-engineering` supply the tests: the first inside each code slice, the second for
  test strategy, regression tests, and proof that a change is really done.
- `root-cause-analysis` finds the root cause when a failure's cause is unclear.
- `security-review` joins review when a change touches a trust boundary or the plan's risk calls for it.
- `architecture-review` judges a design before it is built, or an existing architecture, against its requirements.
- `project-quality-review` sets a project's quality bar at its start, which the goals, design, and final gate then
  carry, and later reviews and refreshes the project as a whole against it.
- `plan-review` reviews a plan before it is built, from its basis to whether its implementer can carry it out.
- `documentation-writing` shapes any document above for its reader.
- `session-handoff`, `repo-work-tracking`, `subagent-delegation`, and `prompt-writing` carry the work across
  sessions and lanes. No harness passes a goal to a subagent, so a brief restates the criteria its lane owns.

## Entry points

The pipeline has more than one door. A new product idea starts at the idea draft. A request whose behavior is
already clear starts at the design, or at the plan when it follows an existing convention, which then serves as
the design. Such a small change may close with one independent review that gives both the correctness and the
conformance conclusion, against the accepted request. A bug starts with `root-cause-analysis`, then
`test-driven-development` for the failing test, and then code for the fix. A request for goal-backed or autopilot
work starts at the goal, which sends it back to whichever earlier document is missing. A project with no stated
direction, new or old, starts at the project goals.
