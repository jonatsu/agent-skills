# Changelog format specifications

Pick one format, state it at the top of the file, and stay on it. Mixing formats produces changelogs where a category
means something different every release. A project with releases chooses between Keep a Changelog and Common Changelog.
A project without releases uses the dated form at the end of this file.

## Contents

- [Keep a Changelog 1.1.0](#keep-a-changelog-110)
- [Common Changelog](#common-changelog)
- [Choosing](#choosing)
- [Mapping between them](#mapping-between-them)
- [Dated form for a repository without releases](#dated-form-for-a-repository-without-releases)
- [Semantic versioning correspondence](#semantic-versioning-correspondence)

## Keep a Changelog 1.1.0

The permissive, widely adopted format, and a good default for applications and products. Its guiding principles: a
changelog is for humans, not machines; every version has an entry; entries of the same kind are grouped; versions and
sections are linkable; the latest version comes first; each version shows its release date; and the file says whether
it follows Semantic Versioning.

Six groups, of which a release uses only those it has:

| Group | Use for |
| -- | -- |
| `Added` | New capabilities, endpoints, parameters, commands |
| `Changed` | Altered behavior of something that already existed |
| `Deprecated` | Still working, scheduled for removal; name the replacement |
| `Removed` | Gone; name the version that deprecated it |
| `Fixed` | Defects corrected |
| `Security` | Vulnerabilities addressed, so a reader can prioritize the upgrade |

Mechanics the format fixes:

- Keep an `## [Unreleased]` section at the top. It shows what is coming and turns cutting a release into a rename
  rather than a rewrite.
- Write dates as ISO 8601 (`YYYY-MM-DD`). It sorts from year to day, and no regional format reads it differently.
- A pulled release keeps its heading and gains a loud tag: `## [0.0.5] - 2014-12-13 [YANKED]`.
- Make version headings links by defining them at the foot of the file, as `assets/CHANGELOG.template.md` shows.
- Avoid the three named anti-patterns: dumping commit-log diffs, omitting deprecations, and ambiguous dates.

The file header:

```markdown
# Changelog

Notable changes to this project are listed here, newest first. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).
```

`assets/CHANGELOG.template.md` is a ready file in this format.

## Common Changelog

The stricter, reference-heavy format, and a good default for libraries and SDKs whose readers diff versions. It
differs from Keep a Changelog in these ways, which decide the choice:

- It has exactly four groups, in this fixed order: `Changed`, `Added`, `Removed`, `Fixed`. A deprecation and a security
  fix fold into `Changed` and `Fixed`, so the entry text must carry the whole signal.
- Entries start with a present-tense imperative verb: "Add `write()` method", not "Added the write method".
- A breaking change is prefixed `**Breaking:**` (or `**<subsystem> (breaking):**`) and listed first in its group.
- Every change references a commit and should reference the pull request, as the example below shows. Authors, if
  listed, follow the references.
- It has no `Unreleased` section. The file describes only shipped releases.
- A contextual warning is a free-text notice above the groups, not a `[YANKED]` tag.

Its include list names changes teams wrongly drop: refactors (they carry side effects), runtime-environment changes,
code-style changes that adopt new language features, and newly documented behavior. Its exclude list is dotfiles,
development-only dependency updates, minor style changes, and documentation formatting.

```markdown
## [3.1.0] - 2026-03-04

### Changed

- **Breaking:** reject payloads over 1 MB in `send()` ([#412](https://github.com/owner/name/pull/412))
- Retry idempotent requests up to 3 times ([#418](https://github.com/owner/name/pull/418))

### Added

- Add `stream()` for token-by-token responses ([#405](https://github.com/owner/name/pull/405))
- Fix a crash on empty input ([`53bd922`](https://github.com/owner/name/commit/53bd922))
```

## Choosing

| Situation | Pick |
| -- | -- |
| Library or SDK, readers diff versions, pull requests are the unit of change | Common Changelog |
| Application or hosted product, mixed audience | Keep a Changelog |
| The file already follows one | That one; consistency beats the better format |
| Security advisories appear in the changelog itself | Keep a Changelog, which has the `Security` group |
| The team wants machine-validated structure | Common Changelog, which has validators |
| No versioned releases, such as a configuration repository | The dated form below |

## Mapping between them

Use this table when deriving one format from the other, going forward only.

| Keep a Changelog | Common Changelog |
| -- | -- |
| `Added` | `Added` |
| `Changed` | `Changed` |
| `Fixed` | `Fixed` |
| `Removed` | `Removed` |
| `Deprecated` | `Changed`; the entry text names the replacement and the removal version |
| `Security` | `Fixed`; the entry text names the advisory or CVE |

Never rewrite historical releases when switching formats. Start the new format at the next release and leave the past as
shipped. A rewritten history breaks every deep link into the file.

## Dated form for a repository without releases

A repository that ships by applying its main branch (a configuration repository, an internal tool) has no versions to
head entries. Use `assets/CHANGELOG.dated.template.md`:

- Head each entry with the date the change reached the main branch, newest first, as `YYYY-MM-DD`.
- List breaking changes first under a `Breaking` heading, each with what stops working and what to do about it.
- Group the rest by the area they touch, such as a host, a module, or a service, not by change type. The reader is often
  the maintainer, who asks what changed on one machine or module.
- Write the effect the reader sees. Commit subjects may stand as entries only when the repository already keeps them
  that way and they state an effect.

Done when a reader coming from any listed date can find every change that affects them.

## Semantic versioning correspondence

The version number is a communication channel, and the entries must agree with it.

| Bump | Allowed entries |
| -- | -- |
| Major | Anything, including `Removed` and breaking `Changed` |
| Minor | `Added`, non-breaking `Changed`, `Deprecated`, `Fixed`, `Security` |
| Patch | `Fixed`, `Security`, and non-breaking internal `Changed` |

Pre-1.0 and calendar-versioned projects have no such guarantee. Each states, once and outside the release notes, which
kinds of change count as backward-compatible. A typical contract lists new resources, new optional request parameters,
new response properties, reordered response properties, changed opaque string formats, and new event types. Everything
outside the list becomes a named, dated major version with its own change list. Publishing the contract once lets each
note be read against it, instead of re-arguing "is this breaking?" per entry.
