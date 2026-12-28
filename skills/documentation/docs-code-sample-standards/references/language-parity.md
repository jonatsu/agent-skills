# Language parity

Read this only when the docs publish samples in more than one language.

## Contents

- What parity means
- Tiering the languages
- The matrix
- Drift patterns
- Generated versus hand-written

## What parity means

Parity is a claim about coverage and behaviour, never about line-by-line translation. Across the language versions of a
sample, three things stay identical:

- the sample identifier,
- the scenario it shows and the order of its steps,
- the testing approach applied to it.

Everything else may differ, because idiomatic code outranks cross-language uniformity. A Python sample that reads like
transliterated Java satisfies a diff and fails the reader.

## Tiering the languages

Uniform coverage across every SDK is a promise no team keeps. Tier the languages and publish the tiers, because an
unstated tier reads as neglect.

| Tier | Commitment | Choose from |
| -- | -- | -- |
| Tier 1 | Every documented scenario, tested | Download or telemetry share, and support-ticket volume |
| Tier 2 | The entry path (install, auth, first call) plus top scenarios; deeper pages link to tier 1 | Meaningful but secondary usage |
| Community | Present, unowned, labelled untested, with the maintenance expectation stated | Contributed, not staffed |

Choose tiers from real usage, not team preference. Most corpora over-serve the language the API was first written in and
under-serve the one most readers arrive with.

## The matrix

Rows are scenarios (one per sample identifier) and columns are languages. Each cell is one of:

- `T` tested: it exists and CI runs it
- `P` present: it exists and nothing runs it
- `M` missing
- `S` stale: pinned to an unsupported version, or its last successful run is older than the freshness window

```text
Scenario                      | py | ts | go | java | rb
------------------------------|----|----|----|------|----
auth_api_key                  | T  | T  | T  | T    | P
storage_upload_file           | T  | T  | P  | M    | M
webhooks_verify_signature     | T  | T  | T  | S    | M
```

Parity coverage is the count of `T` cells divided by scenarios times tier-1 languages. Community languages stay out of
the denominator. The figure separates samples that do not exist from samples that exist but that nothing runs, which a
raw sample count hides. Recompute it each release, and set the target in the policy as the team's own number.

Read the matrix by row and by column. A sparse row is a scenario the docs support in one language only, usually a feature
shipped with a single SDK. A sparse column is a language tiered above what the team staffs. Fund it or demote it.

## Drift patterns

- **Different outcome**: one language's sample creates a resource that the others only read.
- **Auth divergence**: one uses an environment variable, another a key file, a third an inline literal.
- **Error handling in one language only**, usually the one written last.
- **Version skew**: samples pinned to different major versions of the same SDK.
- **Orphan scenario**: a sample with no matching identifier in any other language. Add the scenario elsewhere or delete
  the sample.
- **Structural drift**: the same identifier with a different step order, so a reader switching languages cannot follow
  the same prose.

## Generated versus hand-written

Generated snippets keep single calls in parity at near-zero cost per language. Hand-written samples carry multi-step
idiomatic usage and drift per language. Most corpora need both. State in the policy which surface uses which, or the team
hand-maintains what a generator already covers and the two sets disagree in public.
