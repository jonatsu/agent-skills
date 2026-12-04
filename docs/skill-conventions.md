# Skill Conventions

Rules for particular kinds of skill content. `AGENTS.md` routes here before an edit that needs them; the
rust-examples check and the attributions hook fail what breaks the matching section.

## Review Report Shape

Every skill that reviews, audits, or evaluates an artifact reports in one shape, so a reader, or a caller merging
several reviews, meets the same parts and words everywhere. Each skill carries its own copy, sized to its job.
Match this shape when you write or change a review skill's report, and take only content, never the report
format, from a third-party source.

1. **Verdict**: one of three words, then one sentence that answers the review's question in the domain's own
   terms, such as "does not conform to WCAG 2.2 AA".
   - `Ready`: no Must fix finding is open.
   - `Ready after changes`: fixing the listed findings makes it ready, with no rework.
   - `Not ready`: it needs rework or a decision that the findings cannot settle.
2. **Scope**: what was examined, what it was judged against, and how: reading, a scan, or a test run.
3. **Findings**, most consequential first, tagged `F1`, `F2`, and so on. Each gives where it is, what is wrong
   and its consequence, the evidence, and the fix. A domain with a published rating, such as a WCAG level or a
   security severity, adds that rating as a field.
4. **Unverified**: suspicions the evidence does not yet support, each with the check that would settle it.
5. **Next checks**: the tests or commands still to run, and the reviews to run next.
6. **What holds**, only when something specific should survive a revision: at most two sentences, with its
   location.

Give each finding one of three tiers, by what the verdict needs:

- **Must fix**: the verdict cannot be `Ready` while it is open.
- **Should fix**: worth fixing now, and it may wait for a recorded follow-up.
- **Consider**: an optional improvement. Report at most five, and say how many you left out.

Report a finding only when its evidence holds, and put every suspicion under Unverified. Leave out scores, grades,
percentages, and health totals, because they claim a measurement nobody made; a count of findings is fine. A
clean result is the verdict, the scope, and the next checks.

The retired brooks skills under `code-health/` keep their upstream format. A report that is not a review, such as a
diagnosis or research notes, is outside this shape.

A review skill tells the agent where a saved report goes: `docs/reviews/YYYY-MM-DD-<subject>.md`, or the repository's
own home for reviews, never with research notes.

## Rust Code Examples

- Label every Rust code block in a skill with what it must prove: `rust` builds and passes clippy, `rust,run`
  also runs, and `rust,compile_fail,E0277` fails with that error. For an error without a code, write
  `rust,compile_fail` and make the block's first line `// error: <the compiler's message>`. Label a `Cargo.toml`
  fragment `toml,manifest` and a `clippy.toml` one `toml,clippy-config`. Write a snippet that should not be checked as
  `text`; an unlabelled `toml` block in a skill with Rust examples fails the check. Examples may use only the
  dependencies in `checks/rust_examples/Cargo.toml`.

## Attributions

- Write `ATTRIBUTIONS.md` to the scheme in `skill-forge`'s `references/provenance.md`: what the skill is based
  on, under which license, and what each source gave it, in first-party and third-party sections. It is never a
  work ledger; repairs, reviews, and investigations belong in Git history.
- Keep a third-party source entry permanently, restated in the past tense once the material is replaced. The
  revisions that carried the material stay in history, so deleting the entry hides a relationship a later
  reader still needs. The author's own absorbed or deleted skills get no entry; no reader can inspect them.

## Git Safety in `git-commits-and-recovery`

The skill deliberately stays model-invokable: `disable-model-invocation: true` would withhold its guidance, not
prevent an agent from running Git commands. Safety relies on the agents' always-loaded staging rule and on
deterministic command guards, not on the skill's confirmation gates.
