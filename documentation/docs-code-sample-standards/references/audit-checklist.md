# Sample audit checklist and report

Run the mechanical checks first (`scripts/sample-audit.py` covers the pattern ones), then apply judgement to what a
pattern cannot see. The script finds pattern defects. Only a reader who knows the product finds a sample that runs fine
and teaches the wrong thing.

## Contents

- Finding tiers
- Per-sample checks
- Corpus-level checks
- Finding format
- Worked pair
- Report shape

## Finding tiers

| Tier | Test | Examples |
| -- | -- | -- |
| Must fix | The sample harms the reader who copies it | Real-format credential, destructive command without a guard, disabled TLS verification, wildcard IAM policy, data-loss default |
| Must fix | The sample does not work as written | Missing import, removed or renamed symbol, wrong argument order, output that no longer matches, a Run sample CI never runs |
| Should fix | The sample works but breaks the policy | No tier, prompt characters, no expected output, ellipsis omission, missing language identifier, parity gap |
| Consider | The defect is cosmetic | Trailing whitespace, a block over the line cap |

Report a suspected credential to the user at once. A leaked credential does not wait for the report, and its fix
includes rotating the key.

## Per-sample checks

Mechanical, covered by the script:

- [ ] The fence carries a language identifier.
- [ ] No prompt character starts a command line.
- [ ] Command output is not inside the command block.
- [ ] No `...`, `…`, or HTML ellipsis entity inside the block.
- [ ] Placeholders use the policy's one style.
- [ ] No credential-shaped literal (long fixed-length base64 or hex string, known token prefix, private-key header).
- [ ] No insecure switch (`--insecure`, `verify=False`, `rejectUnauthorized: false`, `InsecureSkipVerify`).
- [ ] No unguarded destructive command.
- [ ] Block length is within the policy cap, with no trailing whitespace.

Judgement, per sample:

- [ ] Every symbol the sample uses exists in the current public API.
- [ ] All imports are present, and the sample would run in a fresh file.
- [ ] Client setup is shown, with reuse and cleanup addressed.
- [ ] One code path, with nothing extraneous to the point being made.
- [ ] Error handling is specific and appears only where it is intrinsic.
- [ ] Expected output is present and currently accurate.
- [ ] Comments add context the code lacks.
- [ ] The tier is assigned and honest. A Run sample that CI does not run is Must fix.
- [ ] Install commands pin a version where a floating version can break the path.

## Corpus-level checks

- [ ] Every scenario in the policy has a sample, and every sample maps to a named scenario.
- [ ] Duplicate samples for one scenario are reconciled to one source.
- [ ] Orphan samples (no page links to them) are linked or deleted.
- [ ] Samples in archived posts carry a version banner or are removed.
- [ ] Samples whose last successful run is older than the freshness window are counted and listed.
- [ ] For multi-language docs, the parity matrix from [language-parity.md](language-parity.md) is filled.

## Finding format

One finding per defect class, with every location listed. Put the evidence first and the fix in one sentence.

```text
F1  Must fix  docs/guides/webhooks.md:142
    The sample calls client.verify(payload, sig). The method was renamed verifySignature in v4.
    Evidence: v4 release notes, and the call fails to compile against the published package.
    Fix: update the call and pin the install block to v4.
```

## Worked pair

A bad sample, with five defects in six lines:

````markdown
```
$ curl -X POST https://api.example.com/v1/charges \
  -H "Authorization: Bearer <a live-format secret key>" \
  -d amount=2000 ...
{"id":"ch_1","status":"succeeded"}
```
````

The defects are the missing language identifier, a prompt character that breaks copy-paste, a live-format secret, an
ellipsis inside a copyable block, and a response glued to the request so both get copied.

The same scenario under the policy:

````markdown
Create a charge. Replace `<YOUR_API_KEY>` with the test key from your dashboard.

```bash
curl -X POST https://api.example.com/v1/charges \
  -H "Authorization: Bearer <YOUR_API_KEY>" \
  -d amount=2000 \
  -d currency=eur
```

Expected response:

```json
{ "id": "ch_1", "status": "succeeded", "amount": 2000 }
```
````

The fix costs a few lines and removes every Must fix and Should fix finding in the original. Most of a first audit looks
like this: cheap, mechanical, and never done because nobody owned it.

## Report shape

Report in the repository's shared review shape, in this order:

1. **Verdict**: `Ready`, `Ready after changes`, or `Not ready`, then one sentence in the corpus's own terms, such as
   "the quickstart samples do not run as published". `Ready` means no Must fix finding is open. `Not ready` means the
   findings cannot settle it, because a decision is open (no way to run samples exists, or no owner has been named) or
   the samples need rework.
2. **Scope**: the surfaces and languages examined, what they were judged against (the policy, or the policy this audit
   proposes), and how: the census, the stratified sample with its size, and which samples were executed.
3. **Findings**, most consequential first, tagged `F1`, `F2`, and so on. Each gives the location, what is wrong and its
   consequence, the evidence, and the fix, under its tier: Must fix, Should fix, or Consider.
4. **Unverified**: every sample not executed, every flag not yet confirmed, and the check that would settle each.
5. **Next checks**: the CI job to stand up, the re-run after the fix batch, and the reviews to run next.
6. **What holds**: at most two sentences naming something specific that should survive revision.

A sample that harms the reader who copies it and a sample that does not work as written are both Must fix, because
either blocks a `Ready` verdict. A sample that works but breaks the policy is Should fix. Report a cosmetic defect
(trailing whitespace, a line over the cap) as Consider, at most five, and say how many you left out.

The Findings order is the fix queue. Put Must fix before Should fix, and within a tier order by harm first, then by
readers affected. A finding whose fix needs a build or harness stood up first keeps its place, and the missing build
goes in Next checks. Each finding also names an owner and a fix time when the policy has them.

Leave out scores, grades, pass rates, percentages, and health totals. A count ("32 of 412 samples failed to build") is a
measurement and stays. Save a report as `<reviews-folder>/YYYY-MM-DD-<subject>.md`, where `<reviews-folder>` is the
repository's own home for reviews, `docs/reviews/` when it has none.
