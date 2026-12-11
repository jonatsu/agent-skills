# Verification patterns

Verification moves a sample's failure from the reader's machine into CI. Everything below serves that one move.

## Contents

- Why it works
- Choosing a source of truth
- Hiding setup without breaking runnability
- CI shape
- Fixtures
- Freshness signals
- Order of adoption
- When you cannot execute anything

## Why it works

An example that nobody runs drifts silently. Rust's documentation tests compile and run each fenced block in a doc
comment, so an outdated example fails the build. Go's testable examples compile with the package and compare stdout with
an `// Output:` comment. Manny Silva's Docs as Tests extends the idea beyond code: every documented step becomes a test
case against the real product.

## Choosing a source of truth

Three patterns, in decreasing reliability. Pick one per surface and write it into the policy.

**1. Extract from tested source.** Samples live in a real project that compiles, lints, and tests. The docs pull a named
region at build time.

- Give each region a globally unique identifier, prefixed by the product area and identical across languages.
- Wrap the largest useful region. One that starts after the imports publishes a sample the reader cannot run.
- It gives the strongest guarantee at the highest setup cost. Choose it for anything on the adoption path.

**2. Test what is embedded.** Samples stay in the Markdown. A CI step extracts each fenced block, reassembles it into a
runnable file with its declared setup, and executes it.

- It is the cheapest to adopt on an existing corpus, and the only option when non-engineers write the docs.
- It needs a per-block metadata convention (tier, setup fixture, expected output) in the fence info string or an
  adjacent comment.
- It is weak at multi-block sequences, so state which blocks share state.

**3. Generate from a spec.** Per-language request and response snippets come from the API description.

- It keeps reference pages in parity and fresh at near-zero cost per language.
- It expresses single calls only. Multi-step, idiomatic usage still needs hand-written, tested samples.

A sample pasted into prose by hand belongs to none of these. That is the default state of most corpora, and the thing
the policy exists to remove.

## Hiding setup without breaking runnability

Readers want the three interesting lines, and the test needs the whole file. Keep the tested artefact complete and
publish a region or a filtered view of it. Rustdoc does this with `#`-prefixed lines that compile and do not render.
Reproduce that property with whatever mechanism the docs toolchain offers, and never publish a fragment that was made
runnable by hope.

## CI shape

- **Install the published artefact**: the registry package, released container, or deployed endpoint the reader will
  have. A suite that builds from the working tree passes on code no reader can install yet.
- **Split hermetic from integration.** Hermetic samples (mocked or local) run on every pull request. Integration
  samples run against the real service, because that is where breakage starts.
- **Run on a schedule as well as on commit.** Samples break when the service changes, not when the docs repository
  changes, so a nightly or weekly run catches server-side drift.
- **Fail something that blocks**: the docs build or a required check. An advisory job goes red and stays red.
- **Report per sample**: which sample, which page, which line, so the finding reaches its owner.
- **Name the owner of a red sample** in the policy, and encode it in a code-owners rule or a CI notification.

## Fixtures

Untended fixtures are the usual reason a sample suite gets switched off six months in.

- Use a dedicated test account or project per language, never a shared human account.
- Tear down inside the test, and add a scheduled sweeper for what teardown missed. A suite that leaks resources
  eventually costs money and gets disabled.
- Name created resources deterministically (prefix plus run id), so the sweeper can find them safely.
- Take secrets from the CI secret store. The sample shows a placeholder, and the harness injects the value.

## Freshness signals

Track these per sample and show the worst on the page:

- The age of the last **successful run**, not the last edit. An edited sample nobody ran is not fresher.
- The version pinned in the sample against the current released version.
- Symbols the sample uses that no longer exist in the public API.

## Order of adoption

When a corpus has no governance, work in this order, because each step makes the next cheaper:

1. Inventory and secret scan. Credential leaks are the only findings that cannot wait.
2. Automated compile or run gates on whatever is already testable.
3. Move samples into compilable source and publish them by region. Every later guarantee depends on this step.
4. Name owners and fix times for the stable paths, and make the blocking check enforce them.

Do not reverse steps 3 and 4. An owner of hand-pasted Markdown has the responsibility and no mechanism to discharge it.

## When you cannot execute anything

With no CI access and no runtime for a language, do not silently downgrade the audit. Produce the tier assignments, the
mechanical lint results, and a written verification plan the team can build. Label every unexecuted sample
_unverified_, never _passing_.
