# What "Maintainable" and "User-Friendly" Mean in Standards and Research

Date: 2026-11-30. Status: `project-quality` is built on these sources; the open questions below are unsettled.

Neither "maintainable" nor "user-friendly" is defined for a whole project by any standard. Standards define narrower
qualities of a software product or an interactive system, and every one of them is relative to named users, goals,
and context. `project-quality` therefore reads the sources at project level and proves each quality with a scenario
check instead of a definition or a score. This note records what each source supplies, how far it was read, and what
remains open, for whoever revises the skill. The skill's `ATTRIBUTIONS.md` pins each source.

## How Far Each Source Was Read

Full ISO and IEC standards are paywalled, and the ISO Online Browsing Platform sits behind a terms-of-use gate. The
standards were read through these routes instead:

| Source | Read through | What it supplied |
| -- | -- | -- |
| ISO/IEC 25010:2023 | The IEEE and ISO/IEC vocabulary database for maintainability and flexibility; the final draft's free preview for interaction capability; the portal iso25000.com for the flexibility sub-characteristics | The maintainability, flexibility, and interaction capability characteristics |
| ISO 9241-11:2018 | Free preview | Usability as an outcome for specified users, goals, and context; it states that usability is wider than "ease-of-use" or "user friendliness" |
| ISO 9241-110:2020 | Free preview, without Annex A | The seven interaction principles |
| IEEE Std 610.12-1990 | Full text | Separate definitions of maintainability, extendability, and flexibility |
| SEI CMU/SEI-2020-TR-006 and CMU/SEI-2022-TR-002 | Full text of the sections used | Maintainability as the work to modify, test, and maintain; extensibility through planned extension points; scenario-based analysis paired with metrics |
| OpenSSF Best Practices criteria | Criteria source on GitHub | Documentation criteria, including keeping docs consistent with the current version |
| Aghajani et al., ICSE 2019 | Author's preprint, pages 1, 4, and 5 | A taxonomy of documentation issues, with correctness, completeness, and up-to-dateness among content issues |
| Steinmacher et al., IST 2015 | Abstract | Five categories of newcomer barriers |

## What the Sources Agree On

- Maintainability is the ease or cost of changing software after delivery, a property of the product, separate from
  the maintenance process. Corrections, adaptations, and improvements all count.
- Modules with low coupling and high cohesion are the shared structural cause of easy change.
- Usability, and ISO's interaction capability, is relative to a person, a goal, and a context. Documentation and help
  count as part of the system being judged, and maintainers count as users.
- No source gives a universal target value. ISO/IEC 25023 assigns no ranges, SEI declines to set targets, and the
  one public certification model with thresholds calibrates them against its own benchmark.

## Where They Diverge

- **Product, code, or project.** ISO judges a product, the SIG certification model only source code, SEI an
  architecture, and OpenSSF and CHAOSS an open-source project. No standard judges a document set or a set of agent
  instruction files.
- **Adapt and extend.** IEEE 610.12 treats flexibility as use in other applications or environments and extendability
  as added capacity. ISO 25010:2023 makes flexibility a top-level characteristic that includes adaptation by end
  users. SEI makes extensibility a separate attribute about planned extension points.
- **Documentation.** ISO 25010 mentions documentation only in passing. OpenSSF's silver level is the only source
  found that requires documentation to stay current, and the research names out-of-date docs as a reported problem
  without measuring its cost.
- **Measuring.** ISO and SIG use code metrics, SEI scenarios first and metrics later, OpenSSF self-certified
  checklists, and CHAOSS interviews and walkthroughs. A 2009 systematic review found little evidence that metrics
  predict maintenance effort.

## Open Questions

- The published ISO/IEC 25010:2023 wording, its table of sub-characteristics, and ISO/IEC 25023's measures were not
  read. The skill paraphrases where only the final draft or a secondary source was seen.
- No validated instrument exists for how usable a repository is; the presence checklists from GitHub and OpenSSF test
  that files exist, not that a newcomer succeeds.
- Evidence that agents work better in well-organized, well-documented repositories exists only as preprints or
  vendor-authored studies.
