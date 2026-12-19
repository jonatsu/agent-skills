# Surface templates

One release, several artifacts. Writing one text and pasting it everywhere is why changelogs read as too terse in one
place and too promotional in another. Write only the surfaces the user names.

| Surface | Reader | Length | Emphasis |
| -- | -- | -- | -- |
| `CHANGELOG.md` | integrator diffing versions | one line per change | format conformance, reference links |
| Release body on the git host | upgrader arriving from a tag or a dependency-bot pull request | one screenful | summary, grouped list, full-diff link |
| Hosted changelog page | evaluator and existing customer | a scroll | dated entries, media, breaking changes pinned |
| In-product or email "what's new" | user who follows nothing | 3 to 5 items | benefit-led, links back to the entry |
| Change note | the people one change affects | a short page | the action, then who and how |

These lengths are working defaults, not published standards.

## Contents

- [`CHANGELOG.md`](#changelogmd)
- [Dated `CHANGELOG.md`](#dated-changelogmd)
- [Release body on the git host](#release-body-on-the-git-host)
- [Hosted changelog page](#hosted-changelog-page)
- [In-product or email "what's new"](#in-product-or-email-whats-new)
- [Change note](#change-note)
- [Deriving one from another](#deriving-one-from-another)
- [Full delivery example](#full-delivery-example)

## `CHANGELOG.md`

Follow the chosen format exactly; see [format-specifications.md](format-specifications.md). The file is read by people
comparing two versions and by tooling that renders it.

```markdown
## [2.4.0] - 2026-03-04

### Added

- Add `stream()` to the client for token-by-token responses ([#405](url))
- Support Python 3.13 ([#409](url))

### Changed

- Breaking: reject payloads over 1 MB in `send()` instead of truncating. Chunk the payload or catch `PayloadTooLarge`
  ([#412](url))
- Raise the default request timeout from 10s to 30s ([#418](url))

### Fixed

- Fix sign-ins failing when several tabs refresh a token at once ([#421](url))
```

## Dated `CHANGELOG.md`

For a repository without releases. Head each entry with the date the change reached the main branch, group by Keep a
Changelog's change types, and open each entry with its area.

```markdown
## 2026-11-20

### Added

- Router: guests can join a Wi-Fi network that is isolated from the LAN.

### Changed

- NAS: Breaking: backups are served over NFSv4 only. Clients that mount with `vers=3` fail to mount until they switch
  to `vers=4.2`.
```

## Release body on the git host

Open with a summary paragraph, the only place in the whole set where prose earns its space. An advocate or newsletter
writer quotes it, and a reader sees it inside a dependency-update pull request.

```markdown
This release adds streaming responses and raises the default timeout. One breaking change affects callers that relied
on oversized payloads being truncated.

### Breaking

- `send()` now rejects payloads over 1 MB. Chunk the payload or catch `PayloadTooLarge`. See the
  [migration notes](url).

### Added

- Streaming responses via `stream()` (#405)
- Python 3.13 support (#409)

### Fixed

- Concurrent token refresh no longer fails sign-in (#421)

**Full changelog**: v2.3.0...v2.4.0
```

A git host can generate a first draft from merged pull requests. On GitHub, `.github/release.yml` maps pull request
labels to categories and supports `exclude.labels`, `exclude.authors`, and a `*` catch-all; it is the durable fix for
dependency-bot noise. Treat the output as raw material for the editorial pass, never as the finished artifact. It is
ordered by merge time, titled by whoever opened the pull request, and blind to what any of it means. GitHub's own
documentation asks you to confirm that generated notes contain all and only the intended information.

## Hosted changelog page

Reverse-chronological entries, each dated and independently linkable, with breaking changes pinned above the fold. A
screenshot or a short code block pays for itself here, because the reader is often evaluating rather than upgrading.

````markdown
## 2026-03-04: Streaming responses

Long completions can now be consumed token by token instead of waiting for the full response.

```python
for chunk in client.stream(prompt):
    print(chunk.text, end="")
```

**Breaking:** `send()` rejects payloads over 1 MB. [Migration notes](url)

Also in this release: Python 3.13 support, a 30s default timeout, and a fix for concurrent token refresh.
[Full changelog](url)
````

## In-product or email "what's new"

Three to five items, benefit first, with no version numbers in the copy. Anyone who wants precision clicks through.

```markdown
**What's new this month**

- Long answers now stream in as they are generated, so you see the first words immediately.
- Slow connections get more time before a request gives up.
- Fixed a sign-in failure that hit people with several tabs open.

[Read the full release notes](url)
```

## Change note

A note about one change, outside a release. Lead with the action or the state.

```markdown
## Mount the NAS with NFSv4.2 from 2026-12-01

The NAS stops serving NFSv3 on 2026-12-01. Change `vers=3` to `vers=4.2` in every client mount before then.

- **What changed:** the NAS serves NFSv4 only.
- **Who is affected:** clients that mount with `vers=3`. Clients on `vers=4.2` need no action.
- **What still works:** existing NFSv4 mounts and the backup schedule.
- **Migrate:** edit the mount options, then remount with `mount -o remount /mnt/backups`.
- **Recover:** to go back, re-enable NFSv3 on the NAS and redeploy it.
```

Every name, date, and command above is an example. Replace each with the real one, and never invent a migration or
recovery step the source does not support; list it as an open item instead. Keep every part. When a part is empty, say
so ("No action required for clients on 4.2"), because a missing part reads as an unanswered question.

## Deriving one from another

1. Write the `CHANGELOG.md` entries first. They are the most constrained and force the facts to be right.
2. Derive the release body by adding the summary paragraph and the grouping.
3. Derive the hosted page by adding media and context.
4. Derive the in-product or email note last, from the hosted page, by dropping everything an ordinary user cannot act
   on.

Going the other way, from a marketing-facing note, loses detail that cannot be rebuilt and leaks adjectives into the
format-conformant file. The changelog and the release body carry the same text, so one edit produces both. When time
runs short, stopping partway leaves the cheap surfaces finished rather than every surface half written.

## Full delivery example

The notes never travel alone. Hand them over with the traceability table, the exclusion list, and the open items.

```markdown
## Release notes: v2.4.0 (CHANGELOG.md)

### Added

- Add `stream()` to the client for token-by-token responses ([#405](url))
  ...

## Traceability

| Entry | Source |
| -- | -- |
| Add `stream()` | #405 |
| Fix concurrent token refresh | #421, #422 (merged) |

## Excluded (7 changes)

| Change | Reason |
| -- | -- |
| Bump pytest 8.1 to 8.2 (#406) | development-only dependency, no consumer surface |

## Needs a human

- #425 claims a performance win and has no benchmark. The number is omitted.
```
