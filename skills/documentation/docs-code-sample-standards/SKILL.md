---
name: docs-code-sample-standards
description: "Write the policy every code sample in documentation must meet, audit an existing sample corpus against it, and decide how samples are tested and kept working. Use to write a code sample policy, to audit the snippets in a docs set, to decide whether a sample is tested in CI, when samples no longer work after an API or SDK change, or when credentials or unsafe commands may have leaked into code blocks. Not for a quickstart page (developer-quickstart-writing), a tutorial or how-to (documentation-writing), where content lives across a docs site (documentation-architecture), a docs set's structure and coverage (docs-structure-audit), docs for coding agents (agent-context-files), or reviewing product source (review-code-changes)."
license: MIT
compatibility: The bundled inventory script needs Python 3.11 or later and runs with uv; the rest needs no tools.
metadata:
  author: Joonas Onatsu
---

# Docs Code Sample Standards

A code sample is the only part of the documentation a reader executes. Prose that is slightly wrong costs a reader a
minute, and a sample that is slightly wrong ships into their codebase. You produce a **sample policy** (the rules every
published sample meets), a **sample audit** (the corpus judged against that policy, with a ranked fix queue), and a
plan for **verification** (how samples are tested and who fixes a broken one). Treat samples as tested artefacts with an
owner, not as decoration inside a page.

## Scope

Confirm the task is about the sample corpus before you start. Route elsewhere when the task is:

- one zero-to-first-success page: `developer-quickstart-writing`;
- a tutorial or how-to guide, rather than the samples inside it: `documentation-writing`;
- where content lives across a docs site: `documentation-architecture`;
- the structure and coverage of a whole docs set: `docs-structure-audit`;
- documentation whose reader is a coding agent: `agent-context-files`;
- a review of the product's own source, not a published sample: `review-code-changes`.

## Start

Answer from the repository what you can: where fenced blocks and example directories live, which languages appear,
whether a doctest facility, docs build step, or CI job already runs them, and whether a code-owners file exists. Ask
the user only what the repository cannot say, one question at a time:

1. Which surfaces are in scope (docs site, API reference, README, examples directory, blog, in-product help)?
2. Which language do readers arrive with most, when several are published?
3. Does anything execute the samples today, or are they all hand-maintained?
4. Who fixes a sample when it breaks?

The task is one of three: a new policy, an audit of an existing corpus, or both. A single tier question ("should this
snippet run in CI?") needs only the tier section below.

## Method

Four named methods carry the work. Name them in the deliverable so readers can check the source.

- **Inventory before audit** (Nielsen Norman Group): list every sample mechanically, then judge. An inventory is the
  list, and an audit assesses quality.
- **ROT triage** (content strategy): mark each sample redundant, outdated, or trivial, as the first cut. Deleting is a
  legitimate outcome.
- **Docs as Tests** (Manny Silva): a documented step is a test case run against the real product.
- **Google Cloud's sample principles** settle a conflict between two rules. Its guide lists clarity, community standard
  (idiomatic code), consistency, simplicity, portability, and maintainability, and states that idiomatic code wins over
  cross-language consistency and that clarity comes before simplicity. Use the list order for other collisions; that
  extension is this skill's own. A sample that reads like a transliteration fails even when it matches its siblings.

## Execution tiers

Give every sample exactly one tier. The tier tells CI what to enforce and tells the reader what to trust.

| Tier | Meaning | CI enforces | Reader signal |
| -- | -- | -- | -- |
| Run | Executes, and the documented output is asserted | Execution and output diff | "This works as written" |
| Compile-only | Builds or type-checks and never executes, because it bills, destroys, or calls a third party | Build or lint only | "This is valid; it was not run for you" |
| Illustrative | Pseudocode, a fragment, or a deliberate anti-pattern | Excluded | Labelled on the page as not runnable |

- An untiered sample defaults to Run, so an unclassified sample fails loudly instead of passing by silence.
- Label an illustrative sample in the rendered page. An unlabelled one looks the same as a broken one.
- A sample that bills, destroys, or depends on a third party never gets Run, whatever the pipeline can do.
- Default order of adoption: Compile-only across the whole corpus first, because one build job catches removed
  symbols, missing imports, and code that never compiled, with no fixtures or credentials. Then Run for the adoption
  path (quickstart, auth, first call) and for what readers paste most, because a wrong sample there costs a reader their
  afternoon.
- Two constraints move that order. An existing integration suite or doctest setup that samples can join makes Run nearly
  free, so start there. With no CI at all, delete Run and Compile-only from the menu: every sample is _unverified_
  until a pipeline exists, and building it is the first item in the queue. Say which tiers you deleted.

Prefer the language's native doctest facility to a bespoke harness, and read its trap. Where the assertion is opt-in, an
example without its expected-output marker compiles and never runs. A Go example function without an `// Output:`
comment is one case. It passes CI while claiming more than it proves, so its true tier is Compile-only.

## Policy decisions

Every argument about samples reduces to six decisions. Decide each one explicitly; the template in
[references/sample-policy-template.md](references/sample-policy-template.md) holds the fields.

1. **Coverage**: which scenarios deserve a sample. Frequently used and tricky elements first, multi-step scenarios over
   single calls, and nothing that illustrates an obvious point.
2. **Anatomy**: what a sample contains. All imports, explicit client setup, one code path, expected output, and a top
   comment stating what it does and what it assumes.
3. **Safety**: copy-paste and security rules. No prompt characters, named placeholders, reserved example values, no
   real-looking credentials, no disabled TLS, no unguarded destructive command.
4. **Parity**: which languages are covered and what "the same sample" means. Decide this only when the docs publish
   samples in more than one language, and then read [references/language-parity.md](references/language-parity.md).
5. **Verification**: the tier of each sample, where it is sourced from, and what CI runs and when.
6. **Ownership and freshness**: who fixes a red sample, and the oldest last _successful run_ a sample may show before it
   counts as stale. Name the owner, and make CI fail something that blocks when a sample is red.

Two rules remove whole classes of defect. Show one failure path for any API that fails in normal operation. Keep auth
setup in one place that other samples link to, instead of repeating it with variations.

## Audit

1. Inventory the corpus. Run `uv run "<skill-dir>/scripts/sample-audit.py" <docs-dir> --format summary`
   from the project root for the counts, where `<skill-dir>` is this skill's folder. Use `--format tsv` for the rows.
   It reads Markdown fences only, never prints matched text, and flags
   candidates you must confirm. List example directories of plain source files by hand, and add each file's last-commit
   date with `git log -1 --format=%cs -- <file>`. The step is done when you can state the corpus size as a count.
2. Triage with ROT, then assign each sample a tier.
3. Run the mechanical checks on every sample: build, run, secret scan, and the script's flags. When you cannot execute
   anything, report each unexecuted sample as _unverified_, never as passing, and write the verification plan instead.
4. Judge a stratified sample (by language, product area, and age) against the dimensions in
   [references/audit-method.md](references/audit-method.md). State the sample size and treat any figure from it as an
   estimate, never a corpus count.
5. Write the report in the shared review shape from [references/audit-checklist.md](references/audit-checklist.md).

Report a suspected leaked credential to the user at once, before the rest of the audit, and pair the fix with rotating
the key.

Give each finding one tier of the report. **Must fix**: the sample harms the reader who copies it (credential,
destructive command, insecure default, data loss), or it does not work as written (compile error, removed symbol,
missing import, wrong output, or a Run sample that CI never runs). **Should fix**: it works but breaks the policy (no
tier, prompt characters, no expected output, missing language identifier). **Consider**: cosmetic. The checklist holds
the full report shape.

Order the fix queue by harm first, then by readers affected. A fix that needs a build or harness stood up first goes in
the report's Next checks, so the finding keeps its place and the missing build stays visible.

## Verification and upkeep

[references/verification-patterns.md](references/verification-patterns.md) holds the details. Read it before
designing how samples are tested. The rules that decide a design:

- Single-source each published sample from tested code: a marked region of a file CI already builds, pulled into the
  page at build time. A sample pasted by hand into prose belongs to no mechanism.
- Install the published artefact in CI (the registry package or released container a reader gets), never the working
  tree.
- Run hermetic samples on every pull request and integration samples on a schedule, because samples break when the
  service changes, not when the docs change.
- Report per sample (which sample, which page, which line) so a finding reaches its owner.
- Re-run the audit after each fix batch and at each release. A policy nobody measures is a wish.

## Failure modes

| Symptom | Fix |
| -- | -- |
| Samples pass CI but fail for readers | CI installs from the working tree; install the published artefact instead |
| Sample suite disabled after flaky failures | Split hermetic from integration, and fix fixture teardown before re-enabling |
| Fragment cannot run because imports are elided | Single-source from a real file and publish a marked region; hide setup, never delete it |
| Reader pastes a placeholder verbatim | Use a named placeholder in one style and reserved example values; explain each placeholder |
| Same scenario behaves differently per language | Fix parity by scenario and outcome, not by translating one language's code |
| Audit was a read-through of the top pages | Inventory the whole corpus mechanically, then stratify the human pass |
| Docs build stays green while samples are red | Fail the docs build or a required check on sample failures |
| Owners assigned to hand-pasted Markdown | Move samples into compilable source first; an owner needs a mechanism to fix anything |
| Samples rewritten for style, not correctness | Leave style to the language's formatter and linter, and spend review on behaviour |

## References

- [references/sample-policy-template.md](references/sample-policy-template.md): the policy document to fill in. Read
  it when writing a policy.
- [references/audit-method.md](references/audit-method.md): inventory row format, ROT, census versus stratified
  sample, judgement dimensions, and a negative example. Read it before an audit.
- [references/audit-checklist.md](references/audit-checklist.md): per-sample checks, finding format, a worked pair, and
  the report shape. Read it before writing findings.
- [references/verification-patterns.md](references/verification-patterns.md): sources of truth, hiding setup, CI shape,
  fixtures, freshness, and adoption order. Read it when designing verification.
- [references/language-parity.md](references/language-parity.md): language tiers and the parity matrix. Read it only
  when the docs publish samples in more than one language.
