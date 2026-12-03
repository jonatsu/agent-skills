# What "Maintainable" and "User-Friendly" Mean in Standards and Research

Date: 2026-11-30. Status: `project-quality` is built on these sources. The full ISO texts beyond their definitions
remain unread.

Neither "maintainable" nor "user-friendly" is defined for a whole project by any standard. Standards define narrower
qualities of a software product or an interactive system, and every one of them is relative to named users, goals,
and context. `project-quality` therefore reads the sources at project level and proves each quality with a scenario
check instead of a definition or a score.

The skill serves the people who use and maintain a project, including projects built largely by agents. No universal
bar for a usable repository exists, and none of the sources offers a validated one, so the project owner's judgement
sets it, recorded as the project's quality bar. This note records what each source supplies, how far it was read, and
what remains open, for whoever revises the skill. The skill's `ATTRIBUTIONS.md` pins each source.

## How Far Each Source Was Read

Full ISO and IEC standards are paywalled, and the ISO Online Browsing Platform sits behind a terms-of-use gate. The
standards were read through these routes instead:

| Source | Read through | What it supplied |
| -- | -- | -- |
| ISO/IEC 25010:2023 | The IEEE and ISO/IEC vocabulary database, for all three characteristics by clause; a free sample of the published edition, for the scope and clauses 3.1 to 3.4.4 | The maintainability, flexibility, and interaction capability characteristics |
| ISO 9241-11:2018 | Free preview | Usability as an outcome for specified users, goals, and context; it states that usability is wider than "ease-of-use" or "user friendliness" |
| ISO 9241-110:2020 | Free preview of clause 4 and its table of recommendation categories, without clause 5 and Annex A | The seven interaction principles |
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
- **Adapt and extend.** IEEE 610.12 treats flexibility as use in other applications or environments and extendability as
  added capacity. ISO 25010:2023 makes flexibility a top-level characteristic for adaptation to changed requirements,
  contexts of use, or system environment, and its maintainability note also covers adaptation and modification by end
  users, so the two overlap. SEI makes extensibility a separate attribute about planned extension points.
- **Documentation.** ISO 25010 mentions documentation only in passing. OpenSSF's silver level is the only source
  found that requires documentation to stay current, and the research names out-of-date docs as a reported problem
  without measuring its cost.
- **Measuring.** ISO and SIG use code metrics, SEI scenarios first and metrics later, OpenSSF self-certified
  checklists, and CHAOSS interviews and walkthroughs. A 2009 systematic review found little evidence that metrics
  predict maintenance effort.

## Open Question

ISO/IEC 25010:2023's Annex A, the notes under each definition, and ISO/IEC 25023's measures were not read. The final
draft and the published edition agree wherever both were read. No edition of ISO/IEC 25023 aligned to the 2023 model
is published; its revision, ISO/IEC DIS 25000-23.2, closed its draft vote on 2026-11-06.
