# Pipeline Review: Priority, Evidence, and Review Economy

This review answers one question: does the engineering pipeline in
[engineering-pipeline/README.md](../../engineering-pipeline/README.md) need rethinking, given how its spec stage
behaved on a real project? It records what was found and the direction chosen. The work it schedules is tracked in
`TODO.md` under "Pipeline Priority, Evidence, and Review Economy".

## What Happened

A real project followed `writing-specs` for one tool and produced about 200 "shall" requirements: an overview of 70,
and part specs of 56 and 75. Each review round, by a subagent and then a Codex co-review, asked only what was
missing, and every new case became its own requirement, so each part spec roughly doubled during review. Nothing
rated requirements by importance, so a breach of a safety boundary and a missing listing field counted the same, and
nobody could realistically check the implementation against all of them.

Condensing the overview by hand, grouping requirements by the outcome they protect, took it from 70 to 35. Two things
showed up while doing that. Reviewers still added about four requirements back. Splitting merged requirements whose
parts carried different priorities raised the Must count from 20 to 24, and only the owner could say which Musts were
strong wishes. The child specs also kept citing the overview requirements that the condense retired.

## Findings

The review was a read-only Codex pass over the core pipeline skills and this README, checked against the files.

1. **No stage carries how much a commitment matters.** Project goals can be ranked, but nothing passes that ranking
   through spec, design, plan, and tests to the release decision. `conformance-review` grades any mismatch with
   accepted behavior as Must fix, so a minor omission blocks a release as hard as a broken safety guarantee.
2. **There is no evidence budget.** A spec or design can be accepted without anyone naming how its key claims will
   be shown to hold, by whom, and in what environment. `conformance-review` can return `Ready` while a
   release-critical commitment has no evidence.
3. **Reviews do not converge.** Spec review asks only for missing cases. `architecture-review` and `plan-review`
   already ask what can be cut, but no review gate says when rounds stop, although `dispatching-subagents` already
   uses scoped rechecks and escalates after two rounds.
4. **The short path inherits the full ending.** Writing down the plan for a small change triggers a separate
   independent conformance review, and a missing spec is reported as a coverage limit even when the request states
   its acceptance.
5. **There is no route for learning before commitment.** No stage leads to a time-boxed experiment that settles an
   uncertain premise before a design is accepted.

The chain itself holds: one document per question, one owner per decision, and routing back instead of guessing
forward.

A drafted fix limited to `writing-specs` and `conformance-review` was judged insufficient. Its condense step compared
only removed requirements, not changed ones, broadened permissions, lost acceptance cases, or stale references in
other documents. It let priority stop at the conformance report. It put the rule against growth only in the review
reference, which many reviewers never load.

## Direction

All five findings are in scope. One principle joins the first three: how much a commitment matters decides how much
it is written down, reviewed, and verified.

- **One priority vocabulary.** Must means a breach blocks a release, Should means a breach is a tracked gap, and Wish
  means a breach is no defect. A project's own scheme replaces it, mapped by what a breach costs. Ranked project goals
  order it, and the owner settles the Must list.
- **Priority travels by reference.** A design guarantee carries the highest priority of the requirements it realizes.
  A guarantee the design adds on its own, such as a safety boundary, gets its priority in the design with the owner's
  approval. A plan's checks inherit the priority of what they verify. In testing, priority decides whether evidence
  is mandatory, and risk decides how to test. Conformance tiers findings by priority, and a release is not `Ready`
  while a Must lacks evidence, unless the owner waives the check.
- **Evidence budget.** Before a spec or design is accepted, each Must names the evidence that can show it holds, who
  can obtain it, and in what environment. When that is not feasible, the release narrows, the evidence is funded, or
  the owner accepts the risk.
- **Reviews converge.** A re-review checks only the fixes and what they touch. A new finding on unchanged text must
  show a consequence the earlier round missed. A blocker that survives two rounds goes to the user. A review of a
  document reports how many items its fixes add and remove, and justifies net growth.
- **Specs derive detail.** A requirement covers a whole family of cases, stated as the outcome the family protects, and
  a review fixes a missing case by broadening the closest requirement first. Condensing an oversized spec runs only on
  request, compares old and new in both directions, updates or flags dependent references, and keeps the old version
  authoritative until the new one is accepted.
- **A proportional ending.** For a small, low-risk change, the accepted request is a valid basis for conformance, and
  one review may give both the correctness and the conformance conclusion.
- **An experiment route.** When a consequential premise is uncertain, a time-boxed experiment with a named question,
  evidence, and decision owner runs before the design is accepted.

All drafts are written first and reviewed together by Codex once, then applied in slices.
