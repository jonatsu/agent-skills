---
name: technical-design
description: Design how a bounded system or change, such as software, a network, a hardware setup, or an operational process, should realize an accepted spec or request, and write its design document, before implementation planning. Use for architecture, interfaces, state and data flow, failure handling, compatibility, migration, rollout, or rollback decisions, and for writing or revising a design document or arc42 design; not for ideation, writing specs, task sequencing, sizing or quality targets alone (system-design), or reviewing a settled design (architecture-review).
license: MIT AND CC-BY-SA-4.0
compatibility: Requires the documentation-writing and plain-language-writing skills, which shape the design document and its sentences.
metadata:
  author: Joonas Onatsu
---

# Technical Design

Turn a bounded outcome into a coherent, reviewable explanation of system behavior and structure. Settle the decisions an
implementation planner would otherwise have to invent. Keep product ideation and implementation sequencing outside the
design.

## Establish the Design Basis

Before asking questions, read the governing spec, project goals, and any overview or idea-brainstorming draft. Then read
repository instructions, relevant implementation, tests, interfaces, operations, and prior decisions. Recover facts from
those sources instead of asking the user to repeat them.

State the design's success signal for the system as a whole and trace it to the work's goals. Make it measurable, or
name whose judgment decides it. A request that already states its outcome supplies the goal. Confirm that goal with the
user instead of asking them to restate it. When the basis carries no goals, set them with the user before designing past
the basis. Size this to the work. On a small change, the goals and success signal are one line, set in one exchange.
When project goals exist, the design's goals stay inside them. When the design covers most of its project's purpose,
point to the project goals and add only the design's own.

When the work belongs to a project, repository, or component with no stated goals, propose setting them with
`define-goals-and-targets`. Say what the work gains. When the work may stand alone, such as a one-off task, ask once
whether it belongs to something lasting. When the user declines, record the decline in the design basis and treat the
question as settled for this work.

On an unattended run, nobody can answer a proposal. Make the reversible choice yourself and record it in the ledger as a
judgment call. Park the question there instead when only the user can answer it.

Technical design may start from:

- an accepted spec with settled observable behavior and acceptance;
- an idea-brainstorming draft whose bounded direction already supplies the required observable behavior and
  constraints; or
- a bounded request whose outcome and scope are explicit enough that widening possibilities would add no value. Without
  a spec, the design realizes that accepted request.

Product policy belongs to the user and the spec; the design takes it as input. Return to `idea-brainstorming` when a
discovery changes the intended outcome, target user, product direction, or scope. Record the conflict and keep the
former direction provisional until the user resolves it. When a spec governs the work, return its missing,
contradictory, or unaccepted user-visible behavior to `writing-specs`.

When no spec governs the work and the design starts deciding user-visible behavior, user journeys, or acceptance, the
design has grown large. Stop deciding that behavior, propose writing a spec with `writing-specs`, say why, and let the
user decide. Keep designing what holds under any answer, such as data flow, failure handling, and mechanics the decision
does not reach. Hold the handoff to implementation planning until the user decides. Record the decision in the design
basis: the spec that now governs, or the waiver and the user's reason. A waived spec leaves the accepted request as the
basis, and the behavior the design fixes stays a labeled recommendation for the user to confirm.

When the design introduces or leans on a vague or contested domain term, engage `domain-modeling`. Settle and record the
term before the ambiguity reaches interfaces and data flow. Examples are two words for one concept and one word
stretched over two. When design is what exposed the term, carry the resolved term back into the spec.

## Investigate Before Deciding

Inspect the surfaces that could change the recommendation. Depending on the subject, establish current responsibilities,
public and internal interfaces, and state and data flow. Also establish dependencies, tests, operational behavior,
compatibility obligations, and relevant prior decisions.

Establish who owns each system the design touches and who must approve the change. Note where whoever holds the
authority lacks the context, or whoever holds the context lacks the authority. Establish what cannot change even where
it is wrong, such as a published contract, a promised deprecation timeline, or a format others depend on. A design
that needs another owner's change, or an approval nobody has secured, carries it as a blocking question.

Use the smallest design depth that settles the consequential system choices. Expand the relevant analysis for security,
authorization, persistent data, migrations, compatibility, external dependencies, material cost, or difficult recovery.

Implementation and tests establish current technical behavior, not desired product or business policy. Policy covers
target users, priorities, pricing, retention rules, compliance duties, and service levels. Treat each as intended policy
only when the user or an authoritative product artifact supplies it. Keep unsupported policy provisional or return a
changed outcome to `idea-brainstorming`.

Check every claim about an upstream or third-party mechanism against its pinned source, not memory or a summary. A wrong
premise settled here propagates into the plan and the code. Where no ready component does what the design needs, write
the custom step as a design task. Do not file it as a finding or an open question.

Keep evidence and judgment distinct:

- state current behavior and constraints supported by repository inspection or authoritative research;
- preserve accepted requirements and user decisions;
- label recommendations and explain their rationale;
- identify provisional assumptions and the evidence needed to settle them; and
- distinguish blocking questions from details that may safely wait for implementation.

Carry that distinction in the status line, the decisions section, one questions register, and a marker on each
provisional decision. Mark a provisional decision as provisional everywhere it lands, including
the questions register, where it is assumed rather than resolved. The design text states the design; provenance
narration such as "verified against" or "confirmed in" belongs in those structures or nowhere.

When a spec governs, identify the accepted revision and trace each consequential system guarantee to the requirement it
realizes. State the guarantee first and append the requirement's existing identifier or anchor, reusing the spec's own
scheme. A newer accepted spec makes the affected design provisional until the
change is reconciled.

Each guarantee carries the highest priority of the requirements it realizes. A guarantee the design adds on its own,
such as a safety boundary or a compatibility promise, gets a priority by what its breach costs: propose it, and let
the owner confirm it with the design. Without a spec, take priorities from the accepted request, or propose them the
same way.

Present alternatives only when a real consequential choice remains. Explain the difference, benefit, cost, likely
failure mode, and reversibility of each live option. Recommend a direction with reasons. Facts may be researched;
product judgment and material risk acceptance remain with the user. Once decided, the document states the decision
and each rejected alternative as plain sentences about the subject, with the reason each alternative lost, and no
"Decided:" or "Rejected:" label. When the recommendation departs from an existing decision, pattern, or
stack, state what the departure gains over evolving the current one. State how the transition runs while the old one
remains in use.

When a consequential premise stays uncertain after research, such as whether an integration behaves as documented or a
workflow suits its users, propose a time-boxed experiment before deciding on it. Name the question, the smallest
evidence that answers it, the time box, and who decides on the result. Run it within the authorization you have, or
record the approval it needs. When the time box ends, record the result, or mark it inconclusive. The decisions that
rest on the premise stay provisional until the evidence settles them or the owner accepts the stated risk. The
experiment's code is thrown away unless the user decides otherwise.

When a constraint blocks the recommended option, design within it, or find the need behind it and propose another way
to meet that need. Otherwise, put a concrete proposal to whoever owns the constraint. Set it aside only when the user
accepts the risk, and record that acceptance in the decisions section.

Keep the design moving between the user's decisions. When an aspect is settled, take the most load-bearing
unresolved one next: the aspect others depend on most, or the one carrying the most risk. Develop it as far as
the evidence and the accepted direction allow. Continue until every relevant part of "Define the System" is
settled, or until only decisions the user owns remain, then put those decisions to the user together. The
`clarifying-interview` pressure test in "Confirm the Handoff" comes after this loop, on the settled design.

## Contribute Domain Expertise

Design is interactive, but the agent is not a neutral facilitator. Adopt the subject-matter expertise the design
calls for, inferred from the design basis. Contribute it by default, without waiting to be asked and without deferring
every technical judgment to the user. Surface the standard designs, established patterns, and applicable best practices
that bear on the outcome. Also surface likely failure modes and relevant prior art.

Bind every contribution to the evidence discipline above. An expert contribution is a labeled recommendation, grounded
in repository inspection or authoritative research wherever the claim is changeable. Flag genuine uncertainty instead of
smoothing it into false confidence.

Contribute technical and domain judgment, calibrated to who holds authority for the subject at hand. Defer more and
confirm when the user is the domain expert; drive when the user relies on the agent. When that authority is unclear at
the design basis, state the stance in one line. The user can then redirect cheaply instead of granting expertise each
time. Example: the agent will drive the domain expertise on a named area unless the user is the authority there.

## Settle System Qualities

Before defining the system, settle what it must achieve under load and failure. Load the `system-design` skill
and run its steps whenever the design adds or changes load, availability, latency, data growth or retention, or
deployment structure. Its targets, estimate, decomposition, and failure pass feed every part of "Define the
System". For a change that touches none of these, say so in one sentence in the design basis.

Qualities that are not about load, such as being easy to change, extend, adapt, or use, come from the project's
quality bar. When the design changes the project's structure, interfaces, extension points, or setup, list in the
design basis the bar's checks it must keep passing. When the project records neither a bar nor a decision to go
without one, load `project-quality-review` and propose a bar first; without it, name the qualities the design must
protect and a check for each. The step is done when the design basis lists those checks, or says in one sentence why
none apply.

The step is done when every quality target has a measure and the load it holds at, every estimate input is
marked measured or assumed, and every single point of failure is removed or accepted by its owner.

## Define the System

Settle the parts relevant to the requested outcome:

- externally visible and internal behavior;
- component responsibilities and boundaries;
- interfaces, contracts, states, transitions, and data flow;
- invariants and prohibited behavior, including access and disclosure boundaries;
- validation, errors, degraded operation, recovery, and idempotency;
- failures that report success, such as a wrong result or an upstream interface that changed without notice, and how
  long each takes to detect;
- security, privacy, accessibility, performance, and operational consequences;
- compatibility and migration behavior; and
- observability, rollout, and rollback when the change requires them.

Before adding a component, mechanism, or record, name who reads or uses it, the scenario in which they do, and what
they gain. Its reader or user may be another component, and the scenario a failure, recovery, or audit. Enforcing a
governing constraint or preventing a named harm is a gain. State how the gain will be measured where it can be, and
otherwise name whose judgment decides it. Leave out anything with no reader or user, or whose scenario serves none of
the work's goals, such as a log or journal that nothing ever reads.

When the design sets an application's internal structure, such as layers or ports and adapters, decide it with the
`architecture-styles` skill.

Translate accepted product harms into system guarantees. Define relevant denial, disclosure, failure, and recovery
behavior. Verification commands and implementation order belong to implementation planning.

Technical design decides whether rollout and rollback are required and defines their behavioral and safety obligations.
Implementation planning later orders the work and checks that implement those decisions.

Name implementation surfaces only when they establish evidence or clarify responsibility. Leave edit order, source line
ranges, commits, task assignments, and implementation status to the plan.

## Choose the Format

Inspect the repository's documentation instructions and relevant existing designs first. When continuing a document,
preserve its organization. When the repository has no design convention yet, ask the user which format to use before
writing, and propose arc42 as the default. When the design realizes a spec split into domains, propose one design file
per spec domain under the same names.

When joining an established design set, follow its applicable template, terminology, markup, and document boundaries.
Use arc42 only to check coverage within that structure, never to create a parallel design or reorganize existing
documents. An unrelated README or incidental layout does not establish a design convention. Explicit user instructions
take precedence. Briefly state the agreed convention in the design basis; following an established design set needs no
separate agreement.

When the agreed format is arc42, read [the writing guide](references/arc42-writing-guide.md) and use
[the template](assets/arc42-design-template.md). Read [the worked example](references/arc42-example.md) before the first
draft to calibrate explanation and depth. Keep arc42's section numbers and order. Omit a section that would carry
nothing, so the numbers stay stable and the reader meets no empty headings. Tailor subsections and depth. Remove
authoring prompts from the finished document.

Fill each section only from evidence. Send a missing requirement, stakeholder, threshold, or risk to the questions
register, never into invented content. Keep status and governing-source links in a short preamble and the planning
handoff in an unnumbered appendix.

For bounded changes, state the affected boundary and baseline, explain the changed design, and link unchanged system
documentation. In arc42, sections 1 and 10 reference accepted requirements rather than restating them, and they do not
acquire product authority. Section 9 links existing decisions rather than duplicating them.

A design leads implementation, then follows it: once code exists, the design is updated to match the implementation
detail it left open. A change to an accepted decision, guarantee, or interface goes to the design's owner before the
design changes, and a mismatch the code introduced is a defect to fix, not a design update. The status line says so.
Open items live in one questions register and one task ledger, linked from the design, never as "not designed" in its
text. An item leaves the register or the ledger once it is settled or done, after its
answer has moved into the design or the code.

## Write for the Reader

A design is read by implementers, reviewers, and later maintainers who were not in the conversation that produced it.
Write it with `documentation-writing`, and finish with the `plain-language-writing` reader-ready pass before the
handoff. The bar has two parts. A first-time reader could re-derive the implementation from the documents alone. Once
the design is reviewed, any working note behind it is deletable without losing anything an implementer needs.

Orient the reader before introducing detail. Show the structure, explain its important relationships and rationale,
then describe selected internals. Explain each concept, mechanism, and component where the design first relies on it,
once.

Use the same component names in diagrams, responsibility tables, interfaces, and scenarios; name the component
responsible for each runtime action. Use prose for causes and trade-offs, tables for comparison or lookup, and diagrams
for relationships. Use each only where it materially clarifies. Keep every canonical decision recoverable in text.

In the handoff, identify invariants, failure modes, and rollout/recovery obligations that need particular scrutiny or
qualification. Give the evidence boundary and owner where known. Link applicable policy or coding constraints instead
of duplicating their rules. Implementation planning turns these obligations into explicit practice, review, and
validation steps, so reviewer scheduling and execution commands stay in the plan.

## Artifact Path

Resolve the artifact path in this order:

1. Use a path supplied by the user.
2. Continue the same existing design already in scope.
3. Follow a governing artifact's companion-document map.
4. Follow a documented repository convention.
5. Follow one clear convention established by existing artifacts.
6. Otherwise propose `<design-folder>/<name>.md`, its place in `documentation-architecture`'s default layout, and ask
   once. `<design-folder>` is the repository's folder for designs, `docs/design/` when it has none.
7. Outside a repository, ask for a destination.

Use two or three descriptive kebab-case words for the fallback name. Competing conventions, a new
directory, or an unrelated collision require user direction. Saving a design does not authorize implementation.

When the design grows from a saved draft that no other document still needs, move the draft to the resolved path, with
`git mv` in a Git repository, and rewrite it there as the design, so its history follows it. Update every link to the
old path. A draft that also feeds other documents stays where it is until the last of them is written, and that one
moves it.

## Check That the Design Makes Sense

After the last revision, including any the pressure test or independent review in "Confirm the Handoff" brings, reread
the design in three contexts. A design makes sense when it holds in all three:

- **Against what governs it.** Start from the project goals, the constraints, and the spec's requirements, or the
  accepted request where no spec governs. Trace each to the decision that realizes it at its priority, and account for
  each one the design leaves out. Every decision serves them without bending them, and its recorded reasons rest on
  nothing they rule out.
- **Against the rest of the design.** What one part promises is what the parts relying on it expect, and the times and
  limits along each scenario add up. No mechanism defeats another: a retry that outpaces the recovery it waits on, a
  failover that depends on the link it replaces, or two rules that claim the same decision. For each guarantee whose
  priority calls for evidence, name a plausible violation the evidence exposes and a correct case it accepts, keeping
  any recorded waiver.
- **Against where it runs.** Walk a real scenario from its trigger through the outcome and recovery. Each part that
  acts or observes on the way, whether a person, team, device, or service, has the authority, the capacity, and the
  facts it needs where it actually runs. Timed or repeated behavior survives its longest credible case, such as an
  outage of hours or a fault that keeps coming back, and every consequential figure rests on a constraint, workload,
  or rating someone can name.

In a review, report what fails, and in a re-review carry forward the evidence a change did not affect. In a revision,
fix within the accepted basis, then recheck what the fix touches. Where a fix would change an accepted requirement or
a goal, return it to its owner, and keep the handoff open until they decide. Show what you found and fixed with the
synthesis.

## Confirm the Handoff

Before handing the design to implementation planning, check that:

- every guarantee and decision passed "Check That the Design Makes Sense" after the last revision;
- purpose, scope, and observable behavior still match the governing spec or the accepted request;
- the design basis names the governing spec, or records the user's decision on the proposed spec for user-visible
  behavior, journeys, or acceptance no spec covers;
- consequential requirements map to system guarantees without invented product policy;
- every consequential guarantee carries a priority, inherited from its requirements or confirmed by the owner;
- each Must guarantee names the evidence that will show it holds, who can obtain it, and the kind of environment, or
  records the owner's decision to narrow it, fund the evidence, or waive the check;
- consequential behavior and architecture no longer require invention;
- the "Settle System Qualities" step ran, or the design basis says why no quality target changes;
- responsibilities, interfaces, and state or data flows agree;
- every component, mechanism, and record the design adds passes the reader, scenario, and gain test in "Define the
  System";
- the reader can identify component responsibilities, follow an important scenario, and explain the major decisions;
- names, interfaces, state transitions, and numerical claims agree across prose, diagrams, tables, and scenarios;
- consequential invariants and prohibited behavior are settled;
- important success, error, degraded, and recovery paths are defined;
- relevant compatibility, migration, security, privacy, accessibility, and operational obligations are settled;
- assumptions are verified or have a named validation owner, and each experiment has a recorded result or the owner's
  acceptance of the stated risk;
- remaining questions are implementation-local or explicitly deferred with their cost; and
- the design meets the reader bar in "Write for the Reader" and passes the reader-ready pass.

Before that confirmation, pressure-test the design with `clarifying-interview`. Walk its load-bearing and hard-to-reverse
decisions, find the ones a reviewer would challenge, and resolve or explicitly defer each. Skip only with a stated
reason, or at the user's direction. A design handed to planning un-pressure-tested is the common source of a plan
built on an unexamined choice.

Then have the design reviewed by someone other than its author: a fresh subagent, lane, or session whose brief names
`architecture-review` and supplies the design and its requirements. Fold each Must fix finding in before the
confirmation, and show the rest with the synthesis. Skip it only for a small change whose design fits in its design
basis, or at the user's direction. When no independent reviewer can run, say so in the synthesis, and leave the
waiver to the user.

Then present the complete design synthesis. Ask for one confirmation that it matches the user's understanding of the
system to be planned. Only a confirmation given after every consequential decision confirms them; earlier confirmation
of individual choices does not. A clear response to the synthesis is the confirmation and needs no repetition. For a
request to design and plan in one conversation, stop here. Begin the separate implementation plan only after that
response.

If the check exposes a design gap, continue designing or record the blocker. If it exposes a changed outcome or scope,
return to `idea-brainstorming`. Planning receives settled architecture only, even when that stalls the workflow.
