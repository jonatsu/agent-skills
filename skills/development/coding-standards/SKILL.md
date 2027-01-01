---
name: coding-standards
description: "Write, refactor, and check code against language-agnostic standards: design principles, naming, comments, formatting, types, errors, logging, and code smells. Use before writing a new file or function, when copying or adapting code from another project, when refactoring, when applying the quality gate before a commit, or when reviewing a change for maintainability against these standards. Language-specific style belongs to that language's skill (python-style), a correctness review of a change to code-change-review, the structure of a system across modules to architecture-review, a whole project's upkeep and usability to project-quality-review, and writing tests to test-engineering."
license: MIT
metadata:
  author: Joonas Onatsu
---

# Coding Standards

Language-agnostic defaults for writing and changing code. Understand the code you change, and follow the
repository's conventions and existing patterns before inventing replacements. Apply these defaults where a
choice is undecided. Recommend a change to existing code only when incorrect behavior, a security flaw, or
concrete reliability or maintenance harm supports it. A difference from a default is not enough.

Preserve existing guarantees unless an authorized change requires otherwise. A procedure people already follow, such
as a build or a release, is one of them: a newly required input, file, or step breaks it, so keep the old way working
or ask first. Keep each change cohesive and scoped, and write for the next reader: clarity over cleverness.
Complexity is code a reader cannot grasp quickly, or that invites bugs on the next change; keep every change from
adding it.

Code is one surface of a project its people must be able to change, extend, and adapt. Keep each change local, give
each addition a seam once a second instance of its kind exists, and keep personal paths, hosts, and accounts out of
code. `project-quality-review` judges the project as a whole.

Load a reference when its concern is in play:

- SOLID design, the refactoring-discipline rule, the performance checklist, and pre-commit quality gates:
  `references/solid-and-quality.md`.
- Comment content, annotations, and worked examples: `references/comments.md`.
- Testing standards and the solve-the-problem-not-the-test rule: `references/testing-standards.md`.
- Reviewing a change for maintainability, with its method and report: `references/maintainability-review.md`.

A language-specific rule always wins over a default here where the two differ.

## Principles

- KISS: choose the simplest design that meets the stated requirements and fits the environment. Prefer the
  obvious solution over a clever or prematurely optimized one, and optimize only against a measurement.
- Scope: change only what the task asks for. A bug fix leaves the surrounding code alone. Make an incidental fix
  only when something is plainly broken and the correct behavior is already settled, and keep it local and
  reversible. Trace every change to the request or a necessary consequence of it, and fix any failure your own
  change caused.
- Defensive coding: add checks for failures that can actually occur, and trust internal code and framework
  guarantees for those that cannot.
- YAGNI: build only what the current task needs. Solve the problem you have now, and add an abstraction when the
  second use arrives. Leave out empty layers too: a class with one method and no state, or a function that only calls
  another one.
- DRY: give each piece of knowledge one authoritative definition, and consolidate a duplicate rather than
  editing both copies. DRY governs knowledge, not lines that look alike; couple two things only when they share
  one reason to change. Same business logic in two places must be fixed; similar code that may evolve apart is
  left alone. Before you write a function, search the project for one that does the same. To merge duplicates, use the
  first of these that fits: a function with the differences as parameters, a type that holds the data several functions
  pass around, an interface with one implementation per variant when the same condition on a kind recurs in several
  places, or a base class when the variants share real code and each can stand in for the base.

## Immutability

Return new values rather than mutating inputs or shared state. Immutability prevents hidden side effects, makes
changes easier to trace, and keeps concurrent code safe. Mutate deliberately, not by default: in a hot path, a
large buffer, or a language where in-place change is the idiom, keep the mutation local and documented. A
language rule with a stronger convention wins.

## Types and Interfaces

Make illegal states unrepresentable: let the type system reject invalid data instead of guarding against it at
runtime. Model a constrained value as an enum or a newtype rather than a bare string. Reach for a discriminated
union where a value carries a variant tag. In a typed language, annotate public signatures and boundaries, and
let inference cover the obvious locals. Expose the smallest public API that meets the need, and default to
private. Accept an interface or trait as a parameter, and return a concrete type. Depend on abstractions rather
than concrete implementations at a module boundary. Justify in a comment each escape from the type system, such
as `any`, an unchecked cast, or a suppressed checker error.

## Code Organization

Organize by feature or domain rather than by technical type, keep related code together, and let tests mirror
the source tree. Treat the layout below as the softest default, the starting point when nothing more specific
applies. A repository's own conventions, a framework's expected layout, or a language rule always win.

```text
src/
  <feature>/        # one directory per feature or domain, owning its logic
  core/ | domain/   # business rules, independent of I/O and frameworks
  adapters/ | io/   # boundaries: HTTP, database, filesystem, external services
  shared/           # small helpers that several features use, in files named for their subject
  types/            # shared type and interface definitions, where the language separates them
tests/
  unit/             # fast, isolated tests of pure logic
  integration/      # tests across real boundaries and wired components
```

### Shared code

Put shared code at the lowest level that covers all its users. With one user, it stays in that file. When several files
of one feature use it, it belongs to that feature. When several features use it, move it up to the level that holds them
all, and delete the copies. Each feature can have shared code of its own, but never takes a helper from inside another
feature. Name the file for its subject, such as `dates` or `money`, rather than `utils`. Shared code never imports from
its users.

### File size and cohesion

Keep source files small and cohesive: roughly 200-400 lines, with ~800 as an upper limit. Past that limit,
extract a module; keep a larger file only when it is one cohesive unit that resists division. Test files follow
the same limits. Bulk that is data rather than authored logic is the exception: generated code, snapshots,
fixtures, vendored sources, or a large inline test corpus. There the size is content to store rather than code
to read.

A boundary between two files is clear when each needs only a few public names from the other. Parts that need each
other's private details belong together.

### Formatting

Let the project's formatter and linter decide layout, and match the surrounding style where none is configured.
Format only the lines your change touches: a reformatted file buries the real change in the diff and collides
with concurrent work.

## Naming

Give everything a descriptive, intention-revealing name, so the name says what the thing holds or does without
a comment. Name a function for what it does, such as `getUserById` rather than a bare `fetch` or `get`. Avoid
abbreviations except ones that are universally understood, such as `url` or `id`. Write a boolean name as a
claim that reads as a question, such as `isLoading`, `hasError`, or `canSubmit`, under the applicable language
or package convention. Name a boolean positively, such as `isReady` rather than `isNotReady`, so a negation never
doubles. Replace a noise word that carries no meaning, such as `data`, `info`, or `manager`, with what the value
holds or the unit does. Keep constants and types visually distinct from ordinary values where the language draws
that distinction. A language-specific rule overrides this where a pattern is not idiomatic, and casing and
framework prefixes belong to that rule.

Give each concept one name, and each name one meaning, across the whole codebase: identifiers, record keys,
file names, and the documentation that explains them. A word that means two things leads the next reader to write
the wrong check, as when `absent` names both an outcome a run failed to produce and one expected never to appear.
When you find such a word, rename one side, with every reader of it, before you build on either.

Give a function a name rather than passing a long anonymous closure, since a name helps both the reader and the
stack trace. Keep closures short where they are idiomatic.

## Comments

Write clear code and names first, and reach for a comment second. Use a comment to explain why: non-obvious
intent, a constraint, an algorithm choice, a workaround, or a governing decision, never to restate what the
code already shows. When a better name would remove the need, rename instead. Keep a public API's doc-comment,
which is a contract for callers who will not read the implementation. Write in it only what the signature cannot
say, such as units, valid ranges, side effects, error conditions, and ownership; a doc-comment that restates the
parameter names and types tells the reader nothing new. `references/comments.md` carries the
worked examples, the annotation vocabulary, and the anti-patterns.

Keep an external reference only when it prevents an editing mistake. Reference a mechanism first, then a stable
identity, then a path, and leave line numbers out. Encode a dependency in an assertion, a type, a test, or an
import, and let the comment say why. Keep affected documentation accurate when a change makes it wrong.

## Code Smells to Avoid

### Deep Nesting

Use early returns instead of stacked conditionals. Past about four levels of nesting, restructure: extract a
function or invert a guard.

### Long Functions

Keep a function focused on one job. Past roughly 50 lines it is usually doing several, so split it, unless the
length is one unavoidable sequence, such as a long switch or a builder, that a split would only obscure. Keep
the parameter list short; past three or four parameters, bundle the related ones into a type.

### Mixed Levels and Side Effects

Keep each function at one level of abstraction: a function that calls named steps does not also open a connection
or build a query inline. Let a function either change state or answer a question, not both, so a caller can ask
without causing an effect. Keep decisions in functions that take values and return values, and keep files, network, and
the clock at the edges.

### Boolean Switches

When a boolean parameter switches a function between two different jobs, write two functions. Where the language allows
it, pass options by name, so the call explains itself.

### Long Mapping Chains

When a long chain of conditions only maps one value to another, use a lookup table.

### Hardcoded Values

Name every non-obvious literal: a number, string, path, URL, or key. A bare literal carries no meaning, drifts
out of sync with its copies, and resists search and override. The one exception is a value self-evident in
context, such as a `0` index or a `2` that halves. Name a literal that appears more than once for the same fact; that
is DRY. Two equal values for unrelated decisions stay separate.

Read environment-specific or deployment-specific values, and secrets, from configuration or the environment. A
single-file script or one-off utility needs no configuration surface, so name its non-secret values as constants at
the top instead. A secret still comes from the environment.

When a routine rename or move forces edits to a tool's source or tests, the tool hardcodes identity that should
be data. Make membership structural, such as a directory boundary, a configuration entry, or a descriptor, so the
rename becomes a data change.

### Global State

Pass dependencies explicitly rather than reaching for shared mutable global state, which hides coupling and
makes tests order-dependent.

### Dead Code

Delete code only once you have confirmed nothing uses it: search the whole repository, tests, scripts, and hidden
and ignored files included, with a text search and the language server's references. A partial copy or a trimmed
working subset hides callers. Leave a public API alone, because its callers can live outside the repository. Version
control keeps committed history if you ever need it back.

## Reusing Third-party Code

Before copying or adapting code, configuration, or text from another project, read the license that applies to what you
take, at that revision: the file's own license header or the project's per-file declarations, such as a REUSE
`REUSE.toml`, name it, and the license file holds its text. Repository metadata is not enough: a host's license
detection, such as `gh repo view`, can miss or misreport a license spread over several files. Follow that license's
own terms for notice and redistribution. Where they forbid the intended use, write an independent version instead.

Treat the result as derived from the original when any of these holds:

- a contiguous run of the original survives apart from renaming;
- it keeps the original's steps, their order, and their decomposition, even in another language;
- identifiers, comments, error strings, or magic constants carry over; or
- it is the original's text, copied and then edited, rather than rewritten.

Derived code stays under the original's terms. Carry its copyright and license notice in the form the license
requires, following the repository's convention for third-party code, such as a header comment or a notices
file. State the degree of rewrite accurately in the notice and the commit message: a claim of independent writing
misstates which license governs the code. When it is unclear whether code is derived or where its notice belongs,
ask the user before committing it.

## Input Validation and Assertions

Validate every input at the system boundary before processing, using schema-based validation where it is
available, and fail fast with a clear message. Treat all external data as untrusted: API responses, user input,
and file content.

Parse validated input into a type the rest of the code trusts, so inner functions neither re-check it nor need
tests for bad input.

Assert each internal invariant the code relies on but the type system cannot express. A broken assumption then
stops the program where it happened, instead of corrupting data later. Reserve assertions for states the code
itself rules out. Check public arguments and external data with explicit validation, because a runtime flag can
disable assertions.

## Errors and Configuration

Handle every error by class. Recover from what is absent or partial by falling back to a documented default.
Fail closed on what is present but invalid: a wrong type, an out-of-range value, an unknown key. Name the
offending key and the shape you expected. When you re-raise an error, add the context the caller lacks. Surface
each failure where its user will see it, phrased so they can act on it. Record the technical detail where an
operator can find it. In a CLI or other single-artifact tool, write a clear message to stderr and exit nonzero.
In a service or UI, show a user-facing message and log the full context. Keep secrets and credentials out of every
message and log.

When you ship a deliverable product or application rather than a scratch script, make its behavior configurable
and treat the configuration schema as an interface: document every option and its default, and validate it on
load.

## Logging

Log in structured records rather than free text, so a machine can filter and a human can scan. Give each record
a level, the unit or aspect it came from, and the key-value context needed to trace one run. Record a timestamp
in UTC and format it as ISO-8601. Make every message identifiable to its component. Name a persisted log file
to keep runs apart and avoid clobbering: `<app>-<YYYY-MM-DD>-<HH-MM>[-<run>].log`. Add the run counter when one
app can start more than once within a minute.

## Testing

Write and structure tests to the standards in `references/testing-standards.md`: test behavior rather than
implementation, design a failure out or make it loud before testing it, then test each behavior whose failure
would otherwise pass silently and cost something. Keep each test fast and isolated, and solve the problem rather
than the test. For test-first implementation of a specific behavior, load `test-driven-development`; for strategy,
coverage judgment, and adversarial validation, load `test-engineering`.
