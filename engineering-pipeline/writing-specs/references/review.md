# Review a Spec

## Establish the Review Basis

Identify the spec, its revision if known, and the readiness decision the user needs.
Read the relevant governing sources listed in [Establish the Spec Basis](../SKILL.md#establish-the-spec-basis).
If the spec is split, read the overview and linked sections that govern the behavior under review.
If a governing source is unavailable, name it and continue with the evidence you have.

## Apply the Spec Standards

Apply the [Spec Quality Checklist](../SKILL.md#spec-quality-checklist) by inspecting the existing text.
Use the questions below to locate evidence for each part of the review.

- **Coverage.** Where does the spec cover each obligation in the governing sources and each relevant journey?
  Use [Specify Observable Behavior](../SKILL.md#specify-observable-behavior) to find cases the spec seems to miss,
  and settle each as [Handle a Missing Case](../SKILL.md#handle-a-missing-case) says. Report a gap when no accepted
  requirement yields the case, or when the case must bind on its own, such as an explicit boundary or the acceptance
  evidence for a Must.
- **Economy.** Which requirements could go, merge, fold into a broader requirement, or drop to a lower priority? A
  review that only adds grows the spec each round.
- **Consistency.** When two requirements apply to the same case, can both be satisfied?
  Check linked sections and governing constraints for conflicting requirements.
- **Acceptance.** What evidence would let a tester or qualified reviewer decide whether each requirement passes?
  Use [Define Acceptance Without Designing Tests](../SKILL.md#define-acceptance-without-designing-tests)
  to trace goals and acceptance criteria in both directions. Check each requirement in the three contexts
  [Check That the Spec Makes Sense](../SKILL.md#check-that-the-spec-makes-sense) names.
- **Scope.** Where does the spec draw the boundary for behavior that a reader could reasonably take to be in scope?
  Check that requirements and acceptance criteria respect that boundary and the stated non-goals.
- **Authority.** Who may accept or change the requirements, and which decisions are still open?
  Check status and decision owners against [Separate Authority and Status](../SKILL.md#separate-authority-and-status).

When reporting a gap, cite the source that requires the missing behavior and the section where it belongs.
When reporting a contradiction, cite both statements and identify the case where they collide.
When a repair requires a product decision, name the decision and its owner if known.

The review is complete when every applicable check has evidence or an **Unverified** entry and you deliver the report.
A re-review is done by the rule in [Re-review](#re-review) instead.

## Re-review

When the work under review is a revision that an earlier round reviewed, the scope is the earlier findings, the changed
parts, and what the changes touch; evidence for the rest carries over. Check each earlier finding as fixed or still
open. Raise a new finding on unchanged text only when it shows a consequence the earlier round missed, and say so in
the finding. When a blocking finding is still open after two fix rounds, stop the rounds and put it to the user with
both positions; its gate stays open until they decide. The re-review is done when every earlier finding and every
changed part has a disposition.

## Report

1. **Verdict.** Give one verdict and one sentence answering whether the spec is ready for the decision under review.

   - `Ready` means no Must fix finding is open.
   - `Ready after changes` means the listed fixes suffice without rework.
   - `Not ready` means the spec needs rework or a decision the findings cannot settle.

2. **Scope.** Name the spec and revision, the governing sources, and how you examined them.

3. **Findings.** Order findings by consequence and tag them `F1`, `F2`, and so on.
   Give each finding its tier, location, problem and consequence, evidence, and proposed fix.
   If a published domain rating applies, include it as a field.

   - **Must fix** marks an issue that rules out `Ready`, such as missing acceptance evidence for a Must requirement, or
     a defect that makes acceptance unsafe or impossible to decide.
   - **Should fix** marks an issue worth fixing now that may wait for a recorded follow-up.
   - **Consider** marks an optional improvement. Report at most five and say how many you left out.

   Tier a coverage finding by the priority of the requirement it concerns: a gap in a Should is Should fix, and in a
   Wish, Consider. Count the requirements your proposed fixes add and remove, and justify any net growth.

4. **Unverified.** List concerns the evidence could not settle and give the check that would settle each one.
   If missing evidence prevents a readiness judgment, make that limit explicit in the verdict.

5. **Next checks.** Name the remaining tests, commands, or reviews.

6. **What holds.** If specific text should survive revision, name its location and why in at most two sentences.

When no findings or unverified concerns remain, give the verdict, scope, and next checks.
Use evidence and finding counts in place of scores, grades, percentages, or health totals.
