# Non-git surfaces

Three cases where the git-hosted templates do not apply, because the reader, the consumer, or the language differs. Read
the section for the surface you are writing.

## Contents

- [Enterprise and security advisories](#enterprise-and-security-advisories)
- [Hosted APIs and cloud services](#hosted-apis-and-cloud-services)
- [Translation](#translation)

## Enterprise and security advisories

The reader may be many versions behind and may read the document as input to a change-approval process rather than out
of curiosity. That inverts the usual priorities. Stable identifiers, symptom phrasing, affected-version ranges, and
required-action statements have high value. Narrative voice has negative value.

- **The unit of communication is often the advisory, not the entry.** Vendors such as Red Hat ship changes as
  individually numbered advisories, split into security, bug fix, and enhancement kinds, with the sign-off recorded on
  the advisory itself. Give each change a stable identifier a customer can quote in a ticket.
- **Write the release notes as a structured, versioned document** with chapters for new features, deprecated features,
  known issues, and later updates that list every subsequent patch release by advisory identifier.
- **Give an entry its upgrade preconditions.** "With advisory X, an in-place upgrade from 8.8 to 9.2 with FIPS mode
  enabled becomes possible" is a normal enterprise sentence; the identifier is part of the claim.
- **Make a security advisory machine-readable** when vulnerability databases ingest it. Red Hat publishes a CSAF JSON
  document per advisory, so the entry doubles as a data feed. A security entry carries its CVE or advisory identifier in
  the entry text.
- **Write fixes for diagnosis.** Microsoft's enterprise channel notes are long lists of "we fixed an issue that caused
  X" so that an administrator can match a symptom to a support ticket. Name the symptom the reader would search for.
- **Treat a lifecycle change as a release-note event.** A change of support window or release cadence is its own entry,
  not a footnote.
- **Pin the breaking set, complete, at the top.** Readers arrive months later, searching for a symptom or a CVE.

## Hosted APIs and cloud services

A hosted API's changelog has machine consumers (monitoring pipelines, compliance reviews, coding agents) as well as human
ones. Stability of shape (dates, product names, categories) matters more than prose quality. Two architectures push the
changelog toward being a machine artifact:

- **Version-derived.** Stripe generates its API changelog from version-change definitions, so the changelog updates as
  services deploy. The precondition is versioning designed as a first-class concern, pinned per account and sent in a
  request header, not a writing process. Where a project has that, argue for generation over authoring. When a
  contract-diff pipeline already emits classified, traced entries, take them as the raw material.
- **Feed and dataset.** Google Cloud publishes per-product release-notes pages with RSS feeds, a console-wide filterable
  view, and a public BigQuery dataset of release notes. Practitioners build alerting on the dataset because the feed
  HTML is painful to parse.

Treat a machine-readable channel as a deliverable, not a nicety.

## Translation

Surfaces that are translated or length-capped need planning before the writing starts.

- Write to the tightest cap first, then expand. Compressing a long text down to a cap degrades it far more than growing
  a short one.
- Budget for expansion in whichever direction applies. A translation can run longer or shorter than the source, and the
  direction depends on the target language. Enforce any character cap mechanically, in CI or a script, not by eye.
- On overflow, drop the lowest-impact items first, then group by feature, then cap each line at three or four items.
- Write for translation from the start: no idioms, cultural references, or wordplay. Keep a termbase, and give
  translators one internal owner to ask for context.
- Register is not universal. Formal address is the safe default in several markets (German _Sie_, French _vous_, Spanish
  _usted_, Russian _вы_, Dutch _u_, Italian _Lei_). Adapt an idiom to a local equivalent; never translate it literally.
- A "copy from the previous release" action carries stale translations forward. Re-check each locale against the new
  text.
