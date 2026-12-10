# Heuristic Audit

Inspect an interface against the principles and report each violation with its consequence. Nielsen and
Molich introduced the method in 1990. It finds likely problems quickly, and it cannot say whether real users
succeed.

## Steps

1. **State the inputs.** Name the users, their main tasks, and the context of use. The context covers the
   device, the environment, how often they use it, and what a failure costs them. Take the inputs from the
   request and the project's files. Where one is missing, choose a plausible value and list it as an assumption.
2. **Narrow the scope.** Choose the screens, states, or tasks to inspect. A whole product in one pass yields a
   shallow list. A screenshot shows the pictured state. A specification may also describe transitions,
   feedback, undo, or recovery. Cite those behaviours as specified and mark their implementation unverified.
3. **Pass one: learn the flow.** Walk each main task through the available evidence. Follow the documented
   flow or use a safe test environment. Include error and empty states where the evidence covers them. Record
   where a task or state is out of reach and what would let you check it.
4. **Pass two: check each principle.** For every element and state in scope, ask the questions in
   [principles.md](principles.md) for the dimensions the medium has. Record each violation as it appears.
5. **Merge and rate.** Merge duplicates that share one cause, and report findings that one change fixes as one
   finding. When many findings come from one systemic cause, such as no shared component for inline validation,
   give the systemic fix rather than a patch for each. Rate each finding on the severity scale in `SKILL.md`,
   from its frequency, impact, and persistence. Cite the source or assumption behind its frequency, or mark
   it unknown. A violation that does no harm in this context is a
   0: say why and drop it.
6. **Write the fix.** Give each finding a concrete fix that the medium can build. Where a fix trades against
   another principle, name the trade-off.
7. **Report.** Write the report in the shape `SKILL.md` gives.

The audit is done when you have walked each in-scope task as far as the evidence permits, checked the
principles against that evidence, and recorded what remains unverified. Every finding has a rating, a
consequence, and a fix.

## Recording a Finding

Use the Report Shape in `SKILL.md` to record findings as you find them, so you can merge and rank them.

## Limits

- One evaluator finds only part of the problems, about a third on average in Nielsen's projects, and Nielsen recommends
  three to five evaluators.
- A heuristic violation is not automatically a problem. A convention may break a principle for a good reason,
  so judge it by its consequence for these users.
- A pattern that looks like a violation may be required by a regulation, a contract, or the platform. Report it
  under Unverified for its owner to confirm, rather than rating it.
- On several platforms, judge each against its own conventions, and report an inconsistency between the
  platforms as its own finding.
- One evaluator's severity rating is unreliable, and Nielsen found the mean of three ratings satisfactory. Mark
  a lone rating as provisional.
