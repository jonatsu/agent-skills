# Sample policy template

Fill every field. A blank field is a decision the first reviewer makes for you, differently each time. Keep the
finished policy in the docs repository next to the contributing guide, where contributors open it.

## 1. Scope

- Surfaces covered: docs site, API reference, README, examples directory, blog, in-product help.
- Surfaces out of scope, and why.
- Review cadence: per release or per quarter.

## 2. Coverage

- Every scenario that gets a sample, one row per scenario, each with a stable identifier.
- Selection rule: frequently used elements and elements that are tricky or easy to misuse come first.
- Exclusion rule: no sample for an obvious point or a contrived scenario. A sample that teaches nothing costs
  maintenance forever.
- Complexity rule: simple scenarios first. Long multi-feature samples belong in tutorials, where prose can carry them.

## 3. Anatomy

- [ ] All imports and dependencies, explicit. No elided setup in the published sample.
- [ ] One sample per file in the source project, so its imports can be validated.
- [ ] A top comment that says what the sample does and what it assumes exists.
- [ ] Explicit client or connection setup, with a note on reuse and cleanup.
- [ ] One code path. Conditionals and loops appear only when they are the subject.
- [ ] Minimal parameters: only project-specific values, external paths, and what the example needs.
- [ ] Expected output, in its own block or as a trailing comment.
- [ ] Comments that add context the code lacks.
- [ ] A language identifier on every fence, and `text` when nothing fits.
- [ ] A line-length cap (80 to 100 characters) so samples survive narrow panes.

## 4. Safety

- [ ] No shell prompt characters (`$`, `PS>`) in command blocks.
- [ ] Commands and their output in separate blocks, so output cannot be copied with the command.
- [ ] Hosts and addresses from the reserved ranges: `example.com`, `192.0.2.0/24`, `198.51.100.0/24`,
  `203.0.113.0/24`, and `2001:db8::/32`.
- [ ] Every secret is a named placeholder in the policy's one style (`<YOUR_API_KEY>` by default), explained in the
  text around the sample. No plausible fake value, and no real credential, account ID, or endpoint.
- [ ] Omissions marked with a comment in the language's own syntax, never `...` inside a copyable block.
- [ ] No disabled TLS verification, wildcard permissions, or credentials read from source.
- [ ] Input validation shown wherever the sample accepts user input.
- [ ] A destructive command (delete, drop, force-push, recursive remove) carries an inline guard and a warning above
  the block.
- [ ] Errors caught specifically and logged, with no blanket catch and no silent swallow.
- [ ] The sample code's license stated where readers are expected to ship the code.

## 5. Parity (only for docs that publish more than one language)

Fill this section from [language-parity.md](language-parity.md): the language tiers with the evidence behind them,
what stays identical across languages, and what may differ.

## 6. Verification

- Tier assignment rule, and where each tier runs.
- Source of truth: samples live in `<path>` and reach the docs by `<mechanism>`.
- CI job: installs `<published artefact>`, runs on `<events>` plus a `<schedule>`, and fails `<a blocking check>`, such
  as the docs build or a required status check.
- Fixtures: which accounts or projects tests use, and who cleans up created resources.
- Freshness window: the oldest last successful run a sample may show before the page marks it stale.

## 7. Ownership

| Surface | Owner | Fix time for a red sample |
| -- | -- | -- |
| Quickstart and auth |  |  |
| API reference snippets |  |  |
| Examples directory |  |  |
| Blog and archived posts |  |  |

A surface with no owner has no fix time, and a red sample there stays red. Freeze archived content with a version
banner or delete it: a five-year-old post whose sample still ranks in search does more damage than a missing page.

## 8. Exceptions

One row per accepted violation: the sample, the rule waived, the reason, and an expiry date. An exception without an
expiry is a policy edit made quietly.
