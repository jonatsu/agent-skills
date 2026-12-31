---
name: writing-specs
description: Write the spec for a product, app, tool, feature, or a system such as a network or hardware setup, from an accepted direction or bounded request, as a reviewable requirements specification of its actors, user journeys, observable behavior, constraints, acceptance, non-goals, and change authority, or review an existing spec for readiness or condense one. Use when writing, refining, reviewing, or condensing a spec, PRD, SRS, requirements, user journeys, or acceptance criteria, or when checking requirements for gaps; not for ideation, structural decisions (architecture-review), checking an implementation against its spec (spec-conformance-review), implementation planning, or repository instructions.
license: MIT
compatibility: Requires the documentation-writing and plain-language-writing skills, which shape the spec and its sentences.
metadata:
  author: Joonas Onatsu
---

# Writing Specs

Write the spec: the formal, written statement (a requirements specification) of what a finished product, app, tool,
feature, or other system, such as a network or a hardware setup, must do. It states who uses it, what they do with
it, the behavior they observe, the constraints it must respect, how acceptance is judged, what is out of scope, and who
may change the spec. It names no components, files, or tasks; the design and the plan own those. Keep it the smallest
durable contract that preserves intent. The spec owns intended observable behavior; it does not describe current code
merely because that code exists.

## Review an Existing Spec

When asked to judge an existing spec or its requirements, follow [Review a Spec](references/review.md).
A review request authorizes a report only. Leave the spec untouched and end the review with the report.

A request to shrink or condense a spec asks for a revision, not a review: follow
[Condense an Oversized Spec](#condense-an-oversized-spec).

## Establish the Spec Basis

Read the project goals, governing overview or idea-brainstorming draft, accepted product decisions, relevant current
behavior, domain evidence, and repository conventions before asking questions. Recover established facts instead of
asking the user to repeat them.

A spec may start from:

- an accepted idea-brainstorming direction with a legible purpose, actors, scope, constraints, success signal, and open
  requirements questions;
- a bounded request that already fixes its purpose and scope but still needs durable behavioral detail or acceptance;
  or
- a technical design in progress that began deciding user-visible behavior, user journeys, or acceptance that no spec
  covered, where the user accepted the proposal to write one. Take that behavior over as proposed requirements, and
  treat the design's choices on it as recommendations, not decisions.

Return to `idea-brainstorming` when the intended outcome, actor, product direction, or scope remains genuinely open.
Whether to write a spec is the user's decision. A small, local change needs none when the request already settles its
observable result, boundaries, and acceptance and no later reader needs a durable contract; hand that work directly to
`technical-design` or `implementation-planning` as its remaining decisions require, because a spec written only to fill
a stage has no reader.

The spec carries the work's goals and its success signal, set with the user and sized to the work: on a small change
they are one line. A request that already states its outcome supplies the goal; confirm it rather than asking the user
to restate it. When project goals exist, the spec's goals stay inside them. When the spec covers most of what its
project is for, keep the shared goals once, in the project goals, and let the spec point there and add only its own.

When the work belongs to a project, repository, or component with no stated goals, settle them before you propose
priorities, because a priority ranks a requirement by the goals it serves. Ask what the project must achieve and which
outcome wins when two conflict. When the user can say, propose recording the answer with
`define-goals-and-targets`, and say what the work gains. When the answer is still forming, shape it with
`idea-brainstorming` first, then record it. When the work may stand alone, such as a one-off task, ask once whether it
belongs to something lasting. When the user declines, record the decline in the spec, do not propose it again for this
work, and rank by the work's own goals. On an unattended run, park the goals question for the owner and propose
priorities from the work's own goals.

On an unattended run, nobody can answer a proposal. Make the reversible choice yourself and record it in the ledger as
a judgment call, or park the question there when only the user can answer it.

Repository inspection establishes current behavior and technical constraints, not desired policy. Treat unsupported
users, priorities, entitlements, retention rules, service levels, and compliance duties as provisional until the user
or an authoritative product artifact supplies them.

When a term for an actor, behavior, or domain concept is contested or overloaded (two words for one thing, or one word
stretched over two), engage `domain-modeling` to settle it and record it in the project's glossary before specifying
behavior on it. Ambiguous vocabulary fixed here propagates into every downstream artifact, and this is the stage where
the shared language most cheaply originates. Skip only with a stated reason, or at the user's direction.

## Separate Authority and Status

State whether the spec is proposed, accepted, superseded, or retired and identify the governing intent. An accepted spec
is authoritative for intended observable behavior within its scope. Code and reference documentation remain
authoritative for what the system currently does. A disagreement between them is an implementation gap, a requirements
change, or stale documentation to reconcile; the spec changes only through its owner, never to make accidental behavior
look compliant.

Keep these categories distinguishable through the document's structure:

- observed current behavior and external facts, with their evidence;
- accepted user or product decisions;
- recommendations awaiting a decision;
- provisional assumptions and the evidence or owner that can settle them; and
- open questions whose answers block acceptance.

Carry them in the status line, a decisions list, one open-questions register, and a marker on each assumed
requirement. The text of a requirement states the requirement only; provenance narration such as "confirmed with the
customer" or "verified against the code" belongs in those structures or nowhere.

Only the user or another identified requirements owner may accept or change a consequential requirement. An agent may
draft, find gaps, and recommend wording; its own elaboration stays a recommendation until that owner, often the
customer, has reviewed it. Before specifying behavior on a role, route, or state that another requirement names, check
that it is defined and could work.

## Specify Observable Behavior

Define only the parts relevant to the outcome:

- purpose, affected actors, and the need or harm being addressed;
- scope, non-goals, and product-level prohibited outcomes;
- representative journeys or scenarios, including success, error, denial, interruption, and recovery where relevant;
- inputs, outputs, externally visible states and transitions, and domain rules;
- functional behavior at system boundaries without choosing internal mechanisms;
- security, privacy, accessibility, performance, retention, compliance, and operational requirements that materially
  constrain acceptance;
- dependencies on external policy, data, services, or other specs; and
- assumptions, unresolved requirements, and decision owners.

Write requirements as observable claims. State who encounters what condition and what result must follow. Where the
project has no form of its own, write each requirement as one sentence in EARS (the Easy Approach to Requirements
Syntax) with "shall": `When <trigger>, the <system> shall <response>.` A Notes field states what the requirement does
not cover and stops; it never argues for the requirement.

Use examples when they settle ambiguity, especially for boundary values, denials, retries, concurrency, ordering, or
data isolation. An example illustrates a confirmed rule; one that implies an unconfirmed rule is marked provisional
like the rule itself.

Quantify only when the metric, method, population, and threshold express real success or a supplied constraint. When
honest measurement is unavailable, use a binary observation or named human judgment rather than decorative precision.

## Write Requirements the Detail Derives From

Size a spec by who will read it and who will check the implementation against it. A spec that lists every case as its
own requirement is never read whole and never checked whole. Write each requirement at the level where it covers the
whole family of cases, stated as the outcome the family protects: "every refusal names its reason and what would allow
the call", not one requirement per refusal. A designer, tester, or reviewer then derives each smaller case from that
requirement and the spec's terms. A case earns its own requirement only when no broader requirement yields it, or when
it must bind on its own, such as an explicit safety boundary. State the outcome rather than a method that achieves it:
"every action respects the grant as it stands when the action takes effect", not "check the grant again before each
write". Mechanism, values, and message wording stay out of the spec unless they are themselves the contract, such as a
mandated protocol, a limit users rely on, or an error text other systems match on.

Give each requirement a priority by what a breach costs. Use the project's own priority scheme where it has one, mapped
by the same consequences. Otherwise use:

- **Must:** a breach is a defect that blocks a release.
- **Should:** expected behavior; a breach is a tracked gap.
- **Wish:** worth having when it is cheap; a breach is no defect.

Rank by the goals the spec stays inside: the project goals, or the work's own goals where the project has none. Keep
the requirement form for a Wish: its priority says that it is optional. A requirement whose parts would carry
different priorities splits along that line. Propose the priorities, and confirm the Must list with the complete
spec, because only the owner can say which strict-sounding requirements are strong wishes. On an unattended run, keep
accepted priorities and park each new one for the owner.

Keep a requirement only when a test or a conformance review can realistically show that it holds, whatever its
priority. When nobody could check one, propose an observable rewording, removing it, or moving it to the design as
guidance, and let the owner choose, because dropping an obligation is the owner's decision.

Before adding or broadening a requirement, name the actor who relies on it, the journey or scenario in which they do,
and what they gain. An actor may be one the requirement protects, such as a bystander behind a safety boundary. A
requirement that a governing source or a named harm makes binding passes on that source. State how the gain will be
measured where it can be, and otherwise name whose judgment decides it, such as the owner's taste for how pleasant a
tool is to use. Leave out any other requirement with no such actor, or whose scenario serves none of the goals the
spec stays inside. When an accepted requirement fails this test, propose removing it, and let the owner choose.

### Handle a Missing Case

When writing, revising, or reviewing finds a case the spec seems to miss, settle it in this order:

1. Show that it follows from accepted requirements and terms. Clarify that derivation only where a reader would miss
   it.
2. Otherwise broaden the closest requirement so that it yields the case, when the broadened requirement keeps its
   meaning and priority.
3. Otherwise, or when the case must bind on its own, add a requirement or acceptance criterion, citing the governing
   source or consequence that needs it.

A priority change is the owner's decision.

## Define Acceptance Without Designing Tests

Acceptance criteria describe evidence-bearing outcomes, not task completion or source shape. Cover consequential
positive behavior and negative guarantees. A criterion may use a concrete input and expected output, a state transition,
an externally observable invariant, or a qualified human judgment.

Spend acceptance criteria by priority. Every Must has criteria whose evidence covers its consequential boundaries,
not one convenient case. A Should has criteria where a breach would otherwise go unnoticed, and a Wish is judged from
its own wording.

Before acceptance, record for each Must the evidence that can show it holds, who can obtain it, and the kind of
environment it needs, such as the target hardware or a production-like load; planning chooses the exact commands and
setup. When nobody can obtain that evidence, the owner decides: narrow the requirement, fund the evidence with a named
owner and what it waits on, or waive the named check for a stated scope. Record the decision in the spec, so the plan
and the conformance review carry it.

Trace each goal in the draft or request to the acceptance criteria that prove it. A goal with no criterion, or a
criterion that serves no goal, is an open question for the user.

Keep verification design in its proper phase. The spec may require conformance to an existing protocol, schema, policy,
or reusable fixture when that artifact is itself part of the requirement. Technical design chooses the system contracts
that realize it; implementation planning chooses commands, environments, test levels, and review gates. Build
commands, file paths, test-runner instructions, and implementation checklists therefore stay out of the spec.

Use stable requirement identifiers only when another spec, design, plan, test suite, or audit will cite them. Prefer
descriptive anchors for a small self-contained spec. If identifiers earn their cost, keep them stable through wording
changes, retire rather than recycle them, and never encode priority or document position in the ID.

## Keep the Artifact Proportional and Navigable

One cohesive outcome gets one authoritative overview. Keep a bounded spec in one file while a reader can load and
review it comfortably. Keep architecture, repository commands, and task order in the separate artifacts that own them,
and link those from the spec rather than merging them into one `SPEC.md`.

Split a large spec only when its behavioral domains can be loaded, reviewed, and changed independently. Split by
user-visible responsibility, not an assumed implementation layer; a frontend/backend division belongs to technical
design unless the product itself exposes those as independent contracts. The overview retains purpose, global scope and
non-goals, shared vocabulary, cross-cutting requirements, authority, status, and a short dependency map. Each child owns
one actor journey or cohesive behavioral domain plus its local acceptance criteria and open questions. Route children
with trigger-keyed tables or standalone inclusion links. Each shared requirement lives once, in the overview, and
consumers link to it, because copies drift into subtly different requirements.

Resolve the artifact path in this order:

1. Use a path supplied by the user.
2. Continue the same existing spec already in scope.
3. Follow a governing artifact's companion-document map.
4. Follow a documented repository convention.
5. Follow one clear convention established by existing specs.
6. Otherwise propose `docs/<name>-spec.md`, its place in `documentation-architecture`'s default layout, and ask once.
7. Outside a repository, ask for a destination.

Use two or three descriptive kebab-case words for the fallback name. For a modular spec, put the overview at
`<specs-folder>/<name>/index.md`, where `<specs-folder>` is the repository's folder for specs, `docs/specs/` when it has
none, and keep children in that folder unless an established convention says otherwise.

When the spec grows from a saved draft that no other document still needs, move the draft to the resolved path, with
`git mv` in a Git repository, and rewrite it there as the spec, so its history follows it. Update every link to the old
path. A draft that also feeds other documents stays where it is until the last of them is written, and that one moves
it.

## Write for the Reader

A spec is read by people who were not in the conversation that produced it: designers, testers, reviewers, and the
customer. It fails when they cannot read it, however correct its requirements. Write it with `documentation-writing`,
and finish with the `plain-language-writing` **reader-ready** pass before asking for acceptance.

Explain each domain concept, actor role, and external system where the spec first relies on it, once. State scope,
governing sources, and versions once, in the preamble. Lead each sentence with the requirement or behavior, and append
an identifier only where traceability needs it.

## Condense an Oversized Spec

When the user asks to shrink or condense a spec that has grown past what its readers will read and check, read
[references/condense.md](references/condense.md) and follow it. Condensing is a revision: the accepted version stays
authoritative until the owner accepts the condensed one.

## Check That the Spec Makes Sense

After the last revision and before asking for acceptance, reread every requirement in three contexts. Reviews and
edits move a requirement away from its criteria, from the other requirements, and from the system it describes. Start
from the requirement itself: resolve its actor, trigger, outcome, and terms from the spec. A requirement makes sense
when it holds in all three contexts:

- **Against its own acceptance criteria.** For each criterion, name a plausible violation it rejects and a correct
  case it must allow. A criterion that rejects no violation tests nothing, and one that rejects the correct case tests
  something else. Apply "Define Acceptance Without Designing Tests" by priority, including to fields and cases the
  last revision added.
- **Against the other requirements.** Its times, limits, and recorded reasons agree with theirs. An alert due before
  the recovery it reports on can end fails here, and so does a decision whose reasoning another requirement rules out.
  Two figures for one quantity, such as a reported value and the limit a refusal cites, match.
- **Against the system being specified.** Walk through a real scenario. Trace a trigger that can actually happen
  through to the required outcome, and check that whatever must act or observe at each step has the role, the
  capacity, and the facts it needs. Walk timed or repeated behavior through its longest credible case, such as an
  outage of hours or a fault that keeps coming back, to expiry and recovery. Check that the requirement protects a
  situation that happens in the system's real use, and that every consequential figure rests on a constraint or
  workload someone can name.

In a review, report what fails, and in a re-review carry forward the evidence a change did not affect. In a revision,
fix wording and criteria within the settled intent, then recheck the requirements the fix touches. Where a fix would
change what a requirement means, ask the owner, and keep the spec proposed until they decide.

## Spec Quality Checklist

Before asking for acceptance or reporting a review, check each item below.

- purpose, actors, scope, non-goals, and terminology agree;
- each requirement is observable, necessary (it passes the actor, scenario, and gain test in "Write Requirements
  the Detail Derives From"), and implementation-neutral at the appropriate boundary;
- each requirement carries a priority, and a test or conformance review can show that it holds;
- no requirement restates a case another one already yields, unless the case must bind on its own;
- each requirement a revision adds cites the source or consequence that needs it;
- each Must names its evidence, who obtains it, and the kind of environment, or records the owner's decision to
  narrow it, fund the evidence, or waive the check;
- important success, error, denial, interruption, and recovery behavior is settled;
- acceptance criteria cover the consequential behavior without merely restating it;
- every requirement passed "Check That the Spec Makes Sense" after the last revision;
- requirements do not contradict each other or verified external constraints;
- assumptions and recommendations are not disguised as decisions;
- cross-spec dependencies and shared requirements have one owner;
- remaining questions are explicitly nonblocking or have an owner and consequence; and
- the complete document passes the `plain-language-writing` **reader-ready** pass.

## Accept and Revise

Present the complete spec synthesis, with what "Check That the Spec Makes Sense" found and fixed, then ask for one
confirmation that it matches the intended behavior. A clear response accepting that synthesis is sufficient and needs
no repetition. Saving a proposed draft does not make it accepted, and accepting it does not authorize technical design
or implementation unless the request already supplied that authority.

When an accepted requirement changes, identify the affected specs, designs, implementation plans, tests, documentation,
and released behavior. Mark dependent artifacts stale until their owners reconcile the change. Return a changed purpose
or product scope to `idea-brainstorming`, and internal architecture consequences to `technical-design`.

When implementation exists and the user asks whether it matches the accepted spec, route the comparison to
`spec-conformance-review`.

## Handoff

Hand technical design an accepted spec or a clearly bounded accepted section. Name the governing revision, requirements
needing particular design scrutiny, negative guarantees, external constraints, unresolved nonblocking assumptions, and
any conformance artifacts. Leave components, interfaces, files, tasks, verification commands, and rollout sequence to
the design and the plan.

A spec is ready when its intended behavior is accepted and a technical designer can realize it without inventing
product policy. If acceptance still depends on a consequential unanswered requirement, keep the spec proposed and
report the blocker.
