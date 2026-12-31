---
name: spec-conformance-review
description: Compare an implementation, diff, pull request, or release with its accepted spec, technical design, and plan, or a small change with its accepted request, reporting omissions, contradictions, unplanned scope, stale documents, and missing verification. Use for spec conformance, requirements coverage, “did we build what we specified, designed, or planned?”, or checking work against its spec, design, or plan, including as the final integration review; not for writing specs, work governed by no accepted spec, design, plan, or request with stated acceptance, or implementing fixes.
license: MIT
metadata:
  author: Joonas Onatsu
---

# Spec Conformance Review

Determine whether delivered behavior materially conforms to the documents that govern it: the accepted spec, its
technical design, and the implementation plan.
Review outcomes and obligations rather than demanding literal correspondence between prose and code. Classify the cause
of each mismatch before assigning blame or proposing a repair.

This supplements code, security, test, and operational review; it replaces none of them.

## Establish the Review Basis

Compare against the accepted spec when one exists, together with its compatible technical design and the
implementation plan or completion record. For a small change whose accepted request states its observable result and
acceptance, the request takes the spec's place: compare against it and any design or plan, and report as unverified
only behavior the request leaves open. Without either, compare against the accepted technical design and
implementation plan, and report the missing spec as a coverage limit under Unverified: a design and plan say
how the system realizes intent, not what the product must do, so user-visible behavior and acceptance that only a spec
would fix stay unverified. When none of these governs the work, conformance has no basis; say so and return the
request as general code review.

Read those documents, the changed implementation, relevant tests and documentation, and available runtime evidence.
Locate them by repository convention, or from the dispatching brief; neither fixed filenames nor a pull request is
needed.

Identify the exact revisions or states under comparison. Confirm that each document was accepted by someone with
authority over it, and that each later document claims compatibility with the one it realizes: the design with the
spec, the plan with the design. When a document is proposed, ambiguous, or older than a document it depends
on, report the authority or revision gap before judging implementation conformance, and continue only the comparisons
that do not depend on that gap.

Treat each document according to its authority:

- the accepted spec owns intended observable behavior;
- technical design owns the selected system guarantees, interfaces, and internal realization;
- the implementation plan owns execution, migration, rollout, and verification obligations; and
- code, configuration, deployed artifacts, and observations establish current behavior.

The user's current instruction and accepted requirement changes outrank stored documents. A status label alone does
not prove that two documents describe the same accepted revision.

## Build the Commitment Map

Extract only concrete commitments relevant to the reviewed scope:

- required user-visible behavior and acceptance criteria, each with its priority, from the spec, from the accepted
  request where it takes the spec's place, or as the design states them when neither exists;
- prohibited outcomes and negative guarantees;
- system invariants, interfaces, compatibility, and failure or recovery behavior from technical design;
- migration, rollout, rollback, cleanup, documentation, and verification obligations from the plan; and
- explicit scope and non-goals that distinguish required work from unplanned expansion.

Cite each commitment by its existing identifier or anchor, and by its words where it has none; a review introduces no
identifier scheme of its own. Preserve the chain from requirement to design guarantee to implementation surface and
evidence, and let it branch: one behavior may cross several components, and one integration observation may support
several related guarantees.

Give each commitment its governing source and priority. A design guarantee, plan obligation, or required check that
serves requirements inherits the highest priority among them. An obligation that binds on its own, such as a safety
boundary or a compatibility promise the design adds, carries the priority its document gives it. Where the documents
give none, use the accepted release policy, and otherwise infer the priority from what a breach would cost. List each
inferred priority under Unverified. When a commitment with an inferred priority is breached or lacks evidence, and
Must is a plausible priority for it, report it as Must fix until the owner confirms its priority, because a guessed
lower priority must not let a release through.

## Compare Behavior and Evidence

Inspect both the diff and resulting state. A diff shows what changed; it cannot prove what the complete system now does.
Use behavioral tests, conformance fixtures, safe runtime observations, schemas, migrations, generated artifacts, and
other claim-matched evidence where available.

Check for:

- required behavior that is absent or observably different;
- behavior that contradicts an accepted requirement or design guarantee;
- prohibited behavior or disclosure that remains possible;
- significant new behavior, dependency, interface, or operational burden outside accepted scope;
- required compatibility, migration, rollout, rollback, cleanup, or documentation work that is missing; and
- verification that is absent, too narrow, unsafe, or incapable of proving its stated claim.

Prove behavioral conformance with behavioral evidence. File presence, substring searches, formatting, typing, builds,
clean version-control state, and narrow unit tests support structural claims only. Report unavailable evidence
under Unverified rather than assuming either conformance or failure.

Accept implementation-level variation that preserves the accepted behavior, system guarantees, safety boundaries,
compatibility, and operational obligations. Naming, file placement, decomposition, and low-level technique that differ
from a document's illustrative language are equivalent implementations, not findings.

## Classify Before Recommending Repair

Assign each material mismatch to the smallest accurate class:

- **Implementation defect:** accepted behavior or a design guarantee is not realized.
- **Evidence gap:** the implementation may conform, but available checks cannot establish the claim.
- **Unplanned scope:** the implementation adds consequential behavior or cost outside accepted scope.
- **Design gap or stale design:** requirements are accepted, but technical realization is absent, contradictory, or
  based on an older revision.
- **Spec ambiguity or staleness:** intended behavior cannot be determined, or authorized policy changed without
  a corresponding accepted revision.
- **Unpropagated accepted deviation:** an authorized implementation change exists, but governing documents and dependent
  evidence were not reconciled.

The governing documents stay as accepted: report accidental implementation behavior as a finding, and route any wish
to keep it to the document's owner as a proposed change. When evidence supports more than one class, state the
uncertainty and name the authority or observation that would distinguish them.

## Report Findings

Tag each material finding `F1`, `F2`, and so on, ordered by tier. For each finding include:

- its tier;
- the governing requirement, design guarantee, or plan obligation, stated in words, with its identifier in
  parentheses where one exists;
- the implementation and evidence inspected;
- the observed mismatch and its classification;
- the user, safety, compatibility, operational, or maintenance consequence;
- the smallest responsible owner or phase for correction; and
- the evidence that would close the finding.

Give each finding a tier by the priority of the commitment it concerns, mapping a project's own labels by what a
breach costs. **Must fix** applies when the implementation breaks a Must commitment, or when a Must commitment has no
evidence, or only evidence too narrow to prove it, and the owner has recorded no waiver for that evidence. **Should
fix** applies to the same gaps in a Should commitment, and when the work adds unplanned scope or leaves a governing
document stale; either becomes Must fix when it prevents judging a Must commitment. **Consider** covers a missed Wish
and drift with no behavioral consequence; report at most five, and say how many you left out.

Inside an enclosing review, use its severity vocabulary and output format. Put a finding at a changed line only when
that line materially causes or exposes it; broader drift belongs in the review summary. Dispatched as a final
integration gate's separate conformance review, use the vocabulary the brief names and return the report to the
dispatcher, which records it with the gate's other findings. With no enclosing review, return this report, then
apply `plain-language-writing` and its reader-ready check:

```markdown
## Conformance Review: <implementation> against <documents>

**Verdict:** <Ready | Ready after changes | Not ready>: <one sentence, such as "conforms to the export spec r3
except its restart guarantee (F1)">

### Scope

The compared revision of each governing document and of the implementation, the requirement areas examined, and
the evidence behind each: tests, fixtures, runtime observation, or reading.

### Findings

#### F1: <commitment>: <the mismatch in a few words>

- **Tier**: Must fix
- **Commitment**: the requirement, guarantee, or obligation, in words
- **Inspected**: the implementation and evidence examined
- **Mismatch**: what differs, classified as an implementation defect
- **Consequence**: who or what it affects
- **Owner**: the phase or skill that corrects it
- **Closes it**: the evidence that would close the finding

### Unverified

Each commitment without evidence, and each coverage limit such as a missing spec, with the check that would settle it.

### Next checks

The tests or observations still to run, and the reviews to run next.

### What holds

At most two sentences on a conforming part a revision must keep, with its location.
```

The verdict is `Ready` when no Must fix finding is open, so every Must commitment has evidence or a recorded waiver,
`Ready after changes` when every Must fix finding is an
implementation defect or an evidence gap with a known repair, and `Not ready` when a finding needs a document owner's
decision.

Record conformance as coverage in Scope, or in the enclosing review's summary, not as per-item comments. Deliver
everything in the review or the returned report; post to GitHub, change external review state, or create files only when
the user requested that effect. When the report is saved in the repository, put it in
`<reviews-folder>/YYYY-MM-DD-<subject>.md`, where `<reviews-folder>` is the repository's own home for reviews
(`docs/reviews/` when it has none), never with research notes.

## Re-review

When the work under review is a revision that an earlier round reviewed, the scope is the earlier findings, the changed
parts, and what the changes touch; evidence for the rest carries over. Check each earlier finding as fixed or still
open. Raise a new finding on unchanged text only when it shows a consequence the earlier round missed, and say so in
the finding. When a blocking finding is still open after two fix rounds, stop the rounds and put it to the user with
both positions; its gate stays open until they decide. The re-review is done when every earlier finding and every
changed part has a disposition.

## Preserve Review Authority

Review does not authorize fixes. Report implementation defects before changing code, and route an accepted repair
through the normal implementation workflow. Route requirements ambiguity or change, including a missing spec
the findings show is needed, to `writing-specs`, technical gaps to `technical-design`, execution and evidence gaps to
`implementation-planning` or `test-engineering`, and security defects to `security-review`.

A conformance review is complete when it states the compared revision of each governing document and of the
implementation, gives every Must and Should commitment in the map a disposition (conforms with cited evidence, a
classified finding, or unverified), gives the Wish commitments dispositions that may share evidence within one
requirement area and names which of them that evidence exercised, and lists every unverified commitment and coverage
limit, including a missing spec that no accepted request replaces, under Unverified. “No material mismatch found” is
supportable only for the examined scope and evidence; it is not proof that the implementation is correct in every
respect.
A re-review is done by the rule in [Re-review](#re-review) instead.
