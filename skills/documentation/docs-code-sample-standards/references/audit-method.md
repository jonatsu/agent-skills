# Corpus audit method

How to audit hundreds of samples without spot-checking. A sample corpus is a content corpus that has to compile, so the
method comes from content strategy.

## Contents

- Inventory before audit
- ROT triage
- Census plus stratified sample
- Judgement dimensions
- Negative example

## Inventory before audit

A content inventory lists every piece of content. A content audit assesses and evaluates its quality (the distinction
comes from Nielsen Norman Group). Build the inventory mechanically before anyone forms an opinion, with one row per
sample:

`language | product area | file path | region tag or identifier | last-commit date | line count | inline or extracted`

The inventory stops an audit from becoming a tour of the pages someone already suspected. The parts of the corpus nobody
remembers are where the worst samples live. `scripts/sample-audit.py` produces the path, line, language, size, and tier
columns for Markdown fences. Add the rest from the repository.

## ROT triage

Triage cuts the corpus before anyone scores it.

- **Redundant**: the same snippet on several pages. Reconcile to one source, because every copy is a future divergence.
- **Outdated**: it references a deprecated API, a removed symbol, or a retired auth flow.
- **Trivial**: a single-call snippet with no scenario around it. It is not wrong, but it is maintenance debt with no
  reader payoff. Prefer examples that cover a broader scenario, and cut or merge the rest.

## Census plus stratified sample

Two passes, chosen by what each check costs.

**Census: everything mechanical, on every sample.** Compilation, execution, secret scanning, fence-language checks,
prompt-character checks. The marginal cost per sample is near zero, so sampling saves nothing and misses real defects.
Every failure is a finding, with no judgement needed.

**Stratified sample: everything that needs a reader.** Idiomaticity, whether the scenario deserves documenting, whether
the comments add anything, whether the sample teaches a pattern you want copied. Stratify by three axes, because quality
drift concentrates there:

- **Language**: the language added last is usually the weakest.
- **Product area**: coverage follows organisational attention, not reader need.
- **Age**: old samples fail differently from new ones.

Pick a sample size you can actually score, and state it in the report. Any figure drawn from the sample is an estimate
with that base, never a corpus-wide count.

## Judgement dimensions

Score nothing numerically. For each dimension, record the findings the sample set shows, so the report says which
dimension the corpus fails. A total hides that.

| Dimension | A weak sample | A good sample |
| -- | -- | -- |
| Correctness | does not compile or run | compiles, runs, and the output is asserted |
| Runnability | a fragment with imports elided | runs as copied, given the stated prerequisites |
| Idiomaticity | transliterated from another language | reads as a native of its language |
| Error handling | blanket catch, or a process-killing helper | specific, and only where intrinsic to the example |
| Credential handling | real-format secret or plausible fake | explained placeholder, reserved-range host, no secret shape |
| Copy-paste safety | prompt characters, ellipses, output in the block | clean, tagged, with output in its own block |

## Negative example

A spot-check that is not an audit:

> Opened the twelve most-visited docs pages, read every code block, fixed four broken ones. Reported "sample quality is
> good, minor issues on the storage pages."

Three things are wrong with it. The twelve most-visited pages are also the most-maintained, so the sample leans toward
the healthiest region. Nothing was compiled, so only defects visible to the eye were caught. The conclusion is a
corpus-wide claim drawn from a convenience sample.

Done properly, the same effort reports: the corpus size and how many samples failed to compile or run, any secret-scan
findings (each one reported at once), the stratified sample size and the dimension where it was weakest, and a fix queue
aimed at that dimension instead of at the four pages already fixed.
