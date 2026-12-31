---
name: implementation-planning
description: Turn an accepted technical design into dependency-ordered, independently verifiable implementation work. Use for implementation plans, task decomposition, affected surfaces, sequencing, migration execution, and adjacent verification; not for unresolved product scope, architecture invention, or implementation itself.
license: MIT
compatibility: Requires the documentation-writing and plain-language-writing skills, which shape the plan and its sentences.
metadata:
  author: Joonas Onatsu
---

# Implementation Planning

Turn an accepted design into an actionable route to completed, verified behavior. Write for a capable implementer who
may not know the repository, decision history, or local tooling. Preserve design obligations and keep consequential
product or architecture decisions outside the plan.

## Planning Terms

These words carry one meaning each in `implementation-planning`, `autopilot-run`, and `incremental-implementation`.
They are the skills' working vocabulary. A repository's own documents call a roadmap item a feature, named by its
title, and name a build by its implementation plan, unless the repository already has words of its own or the user
decides otherwise.

- **Roadmap item:** a ledger entry that names one outcome.
- **Outcome:** a capability the user can see, shown by observable behavior.
- **Run:** one goal-backed build toward an outcome, with its own finish line, the run goal.
- **Implementation plan:** the dependency-ordered units for one run.
- **Unit** (work unit): an independently verifiable piece of a plan. Its result is what it delivers, such as a
  behavior, a contract, or a migration state.
- **Slice:** one landed, verified increment. A unit lands in one or more slices.
- **Execution record:** the plan's account of what each unit landed, with its commit and evidence.
- **Follow-up:** out-of-scope work found during a run, recorded in the ledger.

## Verify the Design Basis

Read the governing spec and design, repository instructions, relevant implementation, tests,
interfaces, migrations, operational assets, and configured tooling before decomposing work. Cite the spec and
design when they exist, and keep each shared constraint in its authoritative home.

Consume accepted designs in arc42 or the repository's own format without requiring reformatting. Refer to their actual
sections and decision records. Derive work units from dependencies and results, never from design chapter order.

Planning normally requires an accepted technical design. Requirements alone are insufficient when behavior,
architecture, interfaces, failure handling, compatibility, or migration choices remain open. A small change may use an
existing implementation or settled repository convention as design authority when no consequential design decision
remains. State that basis instead of manufacturing a design document. For a new project with no quality bar and no
decision to go without one, propose one, with `project-quality-review` when it is available, or record that the user
declined.

Judge acceptance from the design's substance, not its status label. A document is not accepted for planning when it
contains consequential recommendations awaiting confirmation, unresolved behavioral or safety obligations, or
architecture added after the user's latest confirmation. When an accepted spec exists, require the design to
name a compatible revision. A newer accepted requirement leaves the affected work blocked until technical design
reconciles it.

Repository inspection may settle implementation-local facts and ordinary techniques already constrained by the design
and local conventions. A public-behavior, compatibility, material-cost, or architecture decision stays with design even
when inspection could answer it.

Check that the basis names the work's goals and a success signal for the result as a whole. A request that already
states its outcome supplies the goal. Confirm it with the user rather than asking them to restate it. When a design
gives no success signal, return that gap to `technical-design`. When project goals exist, the plan's goals stay inside
them. When the plan covers most of what its project is for, point to the project goals and add only the plan's own.

When the work belongs to a project, repository, or component with no stated goals, propose setting them with
`define-goals-and-targets`. Say what the work gains. When the work may stand alone, such as a one-off task, ask once
whether it belongs to something lasting. When the user declines, record the decline in the plan. Do not propose it
again for this work.

On an unattended run, nobody can answer a proposal. Make the reversible choice yourself and record it in the ledger as
a judgment call. When only the user can answer, park the question in the ledger instead.

### Route Design Gaps Back

For each gap, record what is missing, its downstream consequence, and the design section or owner that must resolve
it. Return missing behavior, architecture, interfaces, failure policy, compatibility, or migration strategy to
`technical-design`. Return missing or contradictory intended behavior and acceptance to `writing-specs`. Return
changed purpose or product scope to `idea-brainstorming`.

When the gap is an uncertain premise that a time-boxed experiment could settle, say so, and return it to
`technical-design` as an experiment rather than planning around it.

Then plan only what the gaps leave settled. Plan genuinely independent, already-designed branches, and state the limit
on the blocked ones. **When unresolved consequential design controls all remaining work, stop after reporting the
gaps.** Resume once the design is settled. Until then, write no conditional plan, decompose no design decision into
units, and sketch no work that would follow each possible answer: that work pre-empts the decision design owns.

An accepted design should reach planning already pressure-tested. Where it did not, pressure-test the open decisions
with `clarifying-interview` before committing the plan to them. The same holds for a consequential decision that
planning itself introduces and the design's pressure-test did not cover, such as a migration path or an ordering with a
hard-to-reverse step. Skip only with a stated reason, or at the user's direction.

## Establish Required Practices

Inspect the applicable repository instructions, language and coding rules, configured checks, and available skill
catalog. Resolve which guidance applies to the actual work, including packaging, parsing, security, tests, generated
artifacts, and deployment when relevant. Name only skills the catalog lists and paths the repository confirms, and load
only the guidance the work needs. Reuse guidance already read in the session unless it changed. Explicit user decisions
and repository requirements outrank skill defaults; a generic recommendation does not authorize an incidental tooling or
framework migration.

Define shared environment setup, coding guidance, and review procedures once, in a shared preflight section, and give
each requirement a short name or anchor. Every unit applies the shared preflight by default, including the default
review gate, and names only its own additions and exceptions. For each requirement, name the skill or authoritative
rule, the work that triggers it, and when it must be read before editing or verification. An unattached appendix or a
general instruction to "follow best practices" is insufficient. Record missing required guidance or unavailable
tooling as a prerequisite with its owner and downstream effect. Require completion evidence for the applicable coding
rules and checks, not merely a claim that a skill was loaded.

## Map Dependencies Before Ordering

Identify prerequisites, baseline evidence, contracts or seams that unlock later work, consumers and producers, risky
assumptions worth testing early, and integration or migration dependencies. Include rollout, rollback, cleanup, and
documentation dependencies when the governing design requires them.

Size work units by independently verifiable result. Prefer a unit that cuts through every layer to produce observable
behavior. Use a foundation unit only when it establishes a meaningful contract or seam and has useful verification of
its own. Split further when risk, reviewability, or repository workflow requires it, never by duration or file count. A
unit whose title needs an "and", or that spans two independent subsystems, is two units.

Every milestone or phase traces to a goal or the success signal and carries a done criterion. The criterion is
measurable, or a named person's judgment where no honest metric exists. That includes a later milestone that is
named but not yet planned. A criterion not known yet is an open item in the plan, never silence.

Judge each unit's extent. For a unit large or uncertain enough that its result could drift, propose a sub-goal and a
success signal for it. A small unit with an obvious result needs only its completion evidence. Size this to the plan:
a short plan whose units are all small carries no sub-goals.

Order units by dependency and risk rather than imposing universal phases. Parallel work requires disjoint ownership or
an accepted stable interface. Keep shared files, generated artifacts, and dependency-ordered changes with one owner.

## Specify Each Work Unit

Use [the plan template](assets/implementation-plan-template.md) unless explicit user instructions or an established
repository plan convention supplies the structure. Preserve an existing plan's organization when extending it.
An unrelated document does not establish a plan convention. Read
[the worked plan](references/implementation-plan-example.md) before the first draft to calibrate detail; its
paired design illustrates the design-to-plan boundary.

Start with a short implementation overview: what changes, how the work reaches the outcome, and which dependencies
determine the order. Put this explanation before paths and commands. Include a dependency diagram when the flow needs
one. Then give each unit these sections: Result and rationale; Changes; Dependencies and constraints; Verification
and completion; and Recovery when a failure needs a specific response. Follow repository headings when they differ.

Explain how the changes produce the result in connected prose, rather than presenting a list of files to edit.
Within that structure, make these facts recoverable:

- **Result:** the behavior, capability, migration state, or visible result;
- **Requirements and design obligations:** the accepted behavior and technical decisions it satisfies, each with its
  priority, stated first, with requirement and design keys appended rather than leading the sentence;
- **Affected surfaces:** verified files, symbols, configuration, data, documentation, or operational assets;
- **Dependencies:** prerequisites, consumed and produced interfaces, and downstream unlocks;
- **Required practices:** applicable skills, coding rules, and the preflight step that applies them;
- **Implementation guidance:** the smallest useful explanation of the change and local constraints;
- **Verification:** commands or observations, expected results, the claim each check proves, and relevant negative
  guarantees;
- **Review gates:** reviewer responsibility, timing, scope, evidence, and what blocks dependent work;
- **Failure and recovery:** expected failure interpretation, cleanup, rollback, or next action when relevant; and
- **Completion:** the evidence that makes the unit reviewable and safe to hand onward.

Use exact paths and symbols only after repository inspection establishes them. Prefer stable identities and
responsibilities to source line ranges. A plan may include focused API declarations, interfaces, schemas, configuration
fragments, migrations, or non-obvious algorithms when they materially clarify an accepted design. Leave routine
complete files to implementation, because the code becomes their source of truth.

Assign generated files, dependency locks, migrations, documentation, and operational configuration to the unit whose
result requires them. Identify expected generated outputs and the tools that own them. Inspect unexpected changes
before including them; explain necessary consequences and keep unrelated changes outside the work. An unexpected
output that changes scope or a consequential contract returns to the appropriate design or authority boundary.

## Match Verification to the Claim

Place verification beside the work it proves. State the command, input, or observation; expected success; a plausible
wrong result it rejects, and how that failure shows; environment or dependency; check level; and any obligation left
unverified.

Map evidence according to the claim rather than forcing one test for each acceptance condition. One obligation may need
several checks across different boundaries. One check may support several obligations when its evidence genuinely
overlaps.

Each check inherits the highest priority of the obligations it serves. Every Must obligation gets a check that covers
its consequential boundaries, or the owner's recorded waiver. A Should gets one where a breach would go unnoticed, and
a Wish gets one only when it is cheap or shares evidence with another check. Name what stays unverified, so the
conformance review sees the gap rather than discovering it.

Name the environment and safe data when verification can mutate state, contact services, expose secrets, or incur cost.
Report unavailable safe evidence instead of substituting an unauthorized live check.

Behavioral results require behavioral tests or real-system observations. Formatting, linting, typing, builds, syntax
checks, substring searches, and clean version-control state may be necessary, but they do not prove behavior.

Use test-driven development when a focused automated test can state the changed observable behavior. Verify
documentation, mechanical configuration, exploratory integration, and work whose evidence lies at another boundary at
that boundary instead. Follow repository commit policy rather than requiring one commit per work unit.

End the complete plan with system-level verification traced through the design to the governing requirements and
outcome. File existence, task completion, or clean version-control state alone cannot establish completion.

## Put Review Stages in the Work

The plan must state who reviews, when, how, and what evidence closes the gate. Put the applicable stages in the work
units and dependency order, not just in a closing recommendation:

1. **Before implementation:** the implementer checks scope, prerequisites, required practices, test seams, and failure
   or recovery scenarios. Give sensitive or irreversible work deeper scrutiny before coding; name an independent
   `plan-review` run before implementation for a plan with more than one substantive unit or with sensitive or
   irreversible work; skip it only for a smaller plan, or at the user's direction. Name `repo-setup` for a unit that
   establishes or changes the repository baseline, and `agent-context-files` for a unit that changes facts the root
   instructions carry.
2. **During implementation:** perform self-review, the applicable test loop, coding-rule checks, and proportionate
   integration validation. Record observed results; a command written in the plan is not a result.
3. **After a substantive unit:** an independent reviewer examines the exact change and its evidence before dependent
   work proceeds. Identify the role or assignment mechanism. Independence requires someone other than the implementer;
   a second self-review cannot be labeled independent. For a small low-impact change, a documented self-review and
   focused checks may suffice unless repository policy requires more. State that choice and its reason.
4. **After corrections:** the implementer owns repairs; the reviewer checks the changed findings and affected evidence.
   Track tier, set by the priority of what the finding breaks, location, concrete failure or violated requirement,
   correction, and blocking status. Required checks and blocking findings must be resolved before the unit closes.
   Record nonblocking follow-ups with an owner and reason in the repository's ledger, with `repo-work-tracking` when it
   is available. Remove each one there once it is done or no longer applies. A blocking finding still open after two
   fix rounds goes to the user instead of a third round, and the unit stays open until they decide.
5. **At final integration and operational cutover:** review cross-unit behavior, migration and recovery, packaging, and
   the applicable qualification evidence. Rerun the quality checks the work touched, from the project's quality bar
   and from the design basis. Run the conformance review below. Before consequential external
   actions, review the exact proposed operation and obtain only authorization not already supplied. Unit approval does
   not supply deployment or risk acceptance.

When a unit touches authentication, authorization, secrets, input parsing, deserialization, or an agent's tool
surface, add a `security-review` stage for it, run by someone other than the implementer.

Whenever an accepted spec, design, or plan governs the outcome, the final integration gate includes a
conformance review. Dispatch it separately from the code review, so the code reviewer stays focused on correctness,
unless the small-change exception below applies.
Its reviewer is a fresh subagent, lane, session, or person. Its brief names `spec-conformance-review` and supplies the
spec, design, and plan locations and the base and head revisions. Record its material findings in the same
review record as the code review's. Both close before the gate does, so the conformance review adds a reviewer, not a
parallel approval path.

The exception is a small, low-impact change with a settled request and acceptance: one independent reviewer may give
both conclusions, correctness under `code-change-review` and conformance under `spec-conformance-review`, each reported
on its own, unless repository policy requires separate reviewers. State that choice and its reason in the plan, as for a
documented self-review. The gate closes when correctness leaves no blocking finding and conformance leaves no Must fix
open; each Should fix becomes a tracked follow-up.

By default, plan one focused independent review per substantive unit, then the final integration code review for
multi-unit changes, and the conformance review whenever an accepted spec, design, or plan governs the outcome. Hand each
reviewer a compact brief: base and head revisions, the relevant diff and contracts, test evidence, and open findings.
Reuse the unit reviewer and unchanged evidence across units. Broaden a recheck only for changed scope, new failures, or
a concrete dependency impact, rather than replaying the session or reviewing every file or commit separately. Scale the
strategy to the work instead of imposing independent agents or a full audit on every minor edit.

Review may be performed by a person, another agent, or a separate session where the environment and authorization allow.
Naming a reviewer does not authorize subagent or model calls or their cost. If required independent review is
unavailable, record the missing assignment and keep the dependent completion gate open; continue independent authorized
work. Neither the implementer nor reviewer may waive a consequential requirement or uncovered risk on the user's behalf.

## Write for the Reader

Write the plan with `documentation-writing`.
Explain each repository-specific concept, tool, and convention where the plan first relies on it, once. State the basis
revisions and scope once, in the preamble. Link the spec, design, and plan while preserving their authority.
The spec owns intended observable behavior, the design owns its technical realization, and the plan owns
execution order.

## Record and Place the Plan

Keep intended work distinct from execution evidence. The plan states actions and expected observations. The
repository's existing tracker or execution-record convention holds actual results, deviations, reviewed revisions, and
unresolved findings. Link that record rather than creating a competing ledger. If no convention exists, use one clearly
separated execution-record section in the plan. Keep status in that record and write expected results as expectations,
so explanatory prose never reads as an observation. Update the intended approach when an authorized adaptation changes
it, retaining the reason in the record.

Resolve the plan path in this order:

1. Use a path supplied by the user.
2. Continue the same existing plan already in scope.
3. Follow the governing design's companion-document map.
4. Follow a documented repository convention.
5. Follow one clear convention established by existing artifacts.
6. Otherwise propose `<plans-folder>/<name>-implementation-plan.md`, its place in `documentation-architecture`'s default
   layout, and ask once. `<plans-folder>` is the repository's folder for plans, `docs/plans/` when it has none.
7. Outside a repository, ask for a destination.

Use two or three descriptive kebab-case words before `-implementation-plan.md` in the fallback.

## Check That the Plan Makes Sense

After the last revision, reread the plan in three contexts. A plan makes sense when it holds in all three:

- **Against what governs it.** Start from the project goals, the constraints, the required practices, and the design
  and spec obligations. Trace each to the unit that delivers it, and account for each one the plan leaves out. No unit
  adds scope.
- **Against the rest of the plan.** Each unit gets what it needs from units ordered before it, and hands on what later
  units rely on. Walk the work from its starting state through each cutover to the finished state: at every point in
  between, what is shared still works, the operating constraints hold, and the rollback still works. Each verification
  step still meets "Match Verification to the Claim".
- **Against where the work happens.** Each step can be carried out where the plan puts it, with the tools, access,
  hardware, people, and time that exist there, and each check gets its evidence where the facts are known.

In a review, report what fails. In a revision, fix within the accepted design, then recheck what the fix touches.
Where a fix would change the design or a requirement, route it back as "Route Design Gaps Back" says.

## Check the Plan Before Calling It Ready

The plan is ready when each of these holds, with placeholders removed and unavailable checks and unresolved risks
exposed:

- every unit and verification step passed "Check That the Plan Makes Sense" after the last revision;
- requirement and design coverage, source-revision consistency, dependency order, interface consistency, ownership, and
  verified touchpoints;
- shared preflight references that resolve, and required practices applied through them;
- review stages placed in the work, reviewers assigned, finding-resolution gates set, and review cost proportionate;
- verification strong enough for each claim, and a final integration gate that proves the complete behavior and
  includes the conformance review, assigned as "Put Review Stages in the Work" says;
- names the user chose for an earlier shape of the work, such as a folder, command, or tool, re-checked. Ask
  about each name whose reason a revision removed before the first commit. A leftover name reads as if
  the dropped decision still holds;
- an execution record that will identify applied guidance, reviewed revisions, results, finding dispositions, and
  unverified obligations; and
- the `plain-language-writing` **reader-ready** pass, read as an unfamiliar implementer. The first action and what it
  unlocks, how each unit achieves its result, what completion looks like, and how to respond to a failed check must
  all be clear without reconstructing the spec or design conversation.

Headings and command lists alone do not establish an actionable plan.

Saving or completing a plan does not authorize implementation. Continue only when the user's request already supplied
that authority; otherwise present the plan and stop before changing the system. When the plan will run as goal-backed or
unattended work, turn its final integration gate into a goal with `autopilot-run` before implementation starts.
