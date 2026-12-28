---
name: writing-readmes
description: "Write, rewrite, or audit a README so a stranger learns what the project or files are, whether they fit, and how to start, with every command and claim checked against its source. Use for a new README, one that reads flat, template-filled, or confusing, one for an internal, personal, or configuration repository, a monorepo root README, a README for a folder, dataset, archive, or shipped bundle outside a repository, or a request to judge whether a README is good. Not for a GitHub profile README, CONTRIBUTING, SECURITY, and other community files (common-repo-documents), a standalone quickstart (writing-developer-quickstarts), a changelog (writing-changelogs), or a docs site and its landing page (documentation-architecture)."
license: MIT
compatibility: Requires the plain-language-writing skill, which owns the sentences of the README. The bundled audit script needs bash 3.2 or later.
metadata:
  author: Joonas Onatsu
---

# Writing READMEs

A README is the landing page and router for whatever it sits beside: a repository, a package, a folder of files, a
dataset, or a downloaded bundle. In about ten seconds it tells a stranger what the project is
and whether it is for them, then shows it working, gets them started, and points onward. Judge it as a landing page,
never as documentation that must be complete. A reader who decides not to use the project has reached a correct
outcome, so do not write that decision away.

## Scope

You own the README file: drafting, rewriting, refreshing, and critiquing it. Send the neighbouring jobs to their
skills, and link their files from the README in one line each.

- `common-repo-documents` owns `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `SUPPORT.md`, `GOVERNANCE.md`,
  `ROADMAP.md`, `FUNDING.yml`, and the issue and pull request templates.
- `writing-developer-quickstarts` owns a standalone quickstart page. The README keeps a short example that shows the
  project working and links the quickstart.
- `writing-changelogs` owns the changelog and release notes. `documentation-architecture` owns the structure of a docs
  site, its landing page, and the audit of whether a whole documentation set is still true. `writing-documentation`
  owns tutorials, how-to guides, and references.
- `plain-language-writing` owns the sentences. Load it before you draft prose, and finish with its reader-ready pass.
- A GitHub profile README is outside this skill, and no skill here covers it. Say so rather than stretching this one.

## Iron Law

**Every section answers a reader question, or it goes.** A section earns its place by answering what the reader asks
when they reach it. Presence in a template earns nothing. Given a list of sections, an agent fills all of them, and the
result is uniformly flat because nothing in it was chosen.

## Workflow

Establish what the project is and who reads the README before you write a line. Read the repository for the answer, and
ask only what it cannot give you: the audience and how they adopt (one person deciding alone, or a company that
approves a licence and a security posture), the honest project status, the alternatives readers already know, and any
legal text that must appear. A missing alternative is a finding, because a maintainer who cannot name one usually
writes a README that cannot differentiate. Invent no purpose, status, or contact.

- **Draft.** Read [references/reader-questions.md](references/reader-questions.md), pick the template under
  [Choose the Shape](#choose-the-shape), and write the plain document. Write three candidate one-liners on different
  axes (what it does mechanically, what problem it removes, what it lets you stop using). Use your recommended one in
  the draft, and show the other two with their trade-offs. Then list the devices you recommend and the trigger each
  meets. Done when every [Before Delivery](#before-delivery) item passes.
- **Refresh.** The README exists and the project moved. Check every claim against the code, update what drifted, and
  keep the framing and voice. Done when every claim is verified or listed as unverified, and each change is shown.
- **Rewrite.** Diagnose against the reader questions first: which are unanswered, answered out of order, or answered by
  sections that answer nothing. Show the diagnosis before the replacement. Change the framing, not the facts. Done when
  every accurate claim of the original survives or is listed as cut with its reason.
- **Critique.** Judge and change nothing. Report as [Critique Report](#critique-report) says, with the checks in
  [references/audit-checks.md](references/audit-checks.md). Done when every section is mapped to a reader question or
  reported as answering none, and every check is judged, or named under Unverified with the reason it was not.

Return text or a diff for an existing README unless the user asked for an in-place edit. An internal or enterprise
audience may need support and security pointers. Link `SUPPORT.md` and `SECURITY.md` rather than inlining their
content.

## Gather Evidence

Never judge from memory of what good READMEs look like.

1. Read the README in full and note where you got confused. Your first-read confusion is the nearest thing you have to
   a cold reader.
2. From the project root, run `bash "<skill-dir>/scripts/readme-audit.sh" <repository-root or README file>`,
   where `<skill-dir>` is this skill's folder. It reports a shadowed copy, size, the heading tree, words before the
   first code block, badges, images
   without alt text, raw HTML, broken relative links, leftover placeholders, and a hand-written contents list. It
   reports facts. A section count of 25 is a question to answer, not a verdict.
3. Read the repository around the README: manifests for the real runtime requirements, the licence file, recent commit
   dates, and whether the examples it names exist on disk.
4. When you can browse, open the package registry page and compare it with the code host's render. The registry page
   often has more readers and different rules.

## Check Every Claim

A README is a set of claims about a codebase, and a reader cannot tell a verified line from an invented one. You can,
because you have the repository. List every command, flag, default, environment variable, config key, endpoint,
exported symbol, file path, version requirement, and behavioural verb ("automatically reconnects", "retries three
times", "case-insensitive"). Verify each against its own source of truth by reading it: the argument parser, the
definition site, the route table, the manifest. A flag in the README that the parser lacks is an invention, not a typo.

Then run the install path from a clean state, such as a container, a fresh virtual environment, or a temporary
directory.

1. Run the documented install command exactly as written, then the first usage example exactly as written.
2. Record every gap: an undocumented runtime version, a system package assumed present, a required environment
   variable, an output that differs from the README.
3. Fold each gap into the README as a prerequisite or a verification step, and run the sequence again from clean.

Repeat until the path runs end to end with no undocumented step. When you cannot run commands, say so, ask the user to
run the sequence and paste the output, and mark the install check unverified. Never mark it passed by inspection.

Any performance number, compatibility matrix, scale limit, or "production ready" claim needs a source in the
repository, such as a benchmark script, a CI matrix, or a changelog entry. Without one, cut it or downgrade it to what
you can verify, and say which part is unconfirmed. Print only output you have verified, and never fabricate a
plausible transcript. State no statistic you cannot source, and promise no percentage lift from a rewrite.

## Choose the Shape

Classify what the README describes, then start from its template in `assets/`. When the type is unclear, ask, and
default to the generic template rather than assuming open source.

| Repository | Reader | Template |
| -- | -- | -- |
| Public open-source project | Evaluates, installs, may contribute | `README.oss.template.md` |
| Internal service or tool | A new teammate who needs setup and runbooks | `README.internal.template.md` |
| Personal project or portfolio piece | Future you, and visitors | `README.personal.template.md` |
| Configuration directory, dotfiles, scripts | Future you, probably confused | `README.config.template.md` |
| Folder, dataset, archive, or shipped bundle outside a code repository | Someone who found or received the files | `README.files.template.md` |
| Unclear | Unknown | `README.template.md` |

[references/readme-by-audience.md](references/readme-by-audience.md) holds the section matrix per type and, for a public
project, the section order by what the reader is deciding (a library, a CLI, an application, a framework, a template).
Order sections by how fast each lets a reader walk away, widest and most disqualifying first. Fill a template
completely and replace every `{{PLACEHOLDER}}` with a sourced fact. When no source supplies one, leave the placeholder
and name it in your report. Delete each section that answers no question for this project.

Where the repository already has documentation, infer its conventions first: heading style, register, example density,
decoration. Two documents make a convention, and one is a coincidence. An evidenced house convention outranks this
skill's defaults for anything it covers, because consistency across a project serves a reader more than one improved
page.

## Outside a Repository

When the README describes files outside a code repository, such as a shared folder, a dataset, an archive, or a bundle
shipped to a customer, keep every other rule and change these. Wherever this skill says repository, read the material
the README sits beside.

- **Evidence.** List the folder or archive, open each file the README names, and read the source of any data it
  describes.
- **Positioning.** Skip the three candidate one-liners, the alternatives, manifests, commit dates, and the registry
  render, unless the material has a counterpart. Ask instead where the files came from, who keeps them current, and
  whether a newer or official copy exists.
- **Claims.** Check each claim against those files: a file name, a count, a column, a format, a version, or a checksum.
  Where nothing installs, run the reader's first step instead, such as extracting, opening, or loading the data, and
  record what that step needs.
- **Critique.** Judge the reader's first step and what it needs, in place of an install run and a copyable command.
  The audit script's hints about commands, installing, and registries assume a code project; read them as questions.
- **Shape.** Start from `assets/README.files.template.md`.
- **Rendering.** Find out where the reader opens it. A file browser or a text editor shows the raw text, so write
  Markdown that reads well unrendered, or a `README.txt` where the files around it are plain text. Leave out badges,
  raw HTML, and images that need a renderer.
- **Placement.** Put it at the top of the folder or archive it describes. The code-host placement rules in "Write for a
  Stranger" don't apply.

## Write for a Stranger

The reader shares none of your knowledge. Explain each term they may not know, once, at first use, or link the tool or
standard to its own documentation. Replace every unfalsifiable word ("simple", "blazing fast", "developer-friendly")
with something a reader can check: a number, a dependency count, a supported-platform list, a named trade-off. State
what the project deliberately does not do and when to use something else. That line costs one sentence and earns more
trust than any claim about yourself. Bold only the one-line label above a code block or a hazard the reader must not
miss.

Place the README in the repository the way the host reads it. A host renders one README, choosing `.github/`, then the
root, then `docs/`, so a second copy silently diverges. Keep one. In a monorepo, make the root README a router to the
per-package READMEs rather than a cover of every package.

Read [references/devices-and-rendering.md](references/devices-and-rendering.md) before you add or judge a badge, a
contents list, a masthead, raw HTML, an image or demo, the repository's description and topics, or anything that must
render on a package registry page.

## Default Fix Order

When a critique or rewrite finds several defects and the user's deadline or effort limit allows only some, fix in this
order, by return per hour spent: the status line, the install path, the claim check, the differentiation paragraph,
the badge row, the funnel restructure. The status line and badge row are one edit each, but a status answers a question
every evaluator asks and a badge row rarely answers one. The install path catches the most real damage. Promote the
funnel restructure when a cold reader answered wrong because they never scrolled far enough, or when a launch is the
reason for the work, and say you are promoting it against the order. Delete a fix the user's limit rules out rather
than parking it last, because a parked item reappears as scope.

## Before Delivery

- Can a stranger say what this is, and whether it is for them, from the first five lines alone?
- Is there evidence it works before the install instructions, and is every example real, with verified output?
- Does the README state what the project does not do, and its status as the reader needs it?
- Does a reader reach a working result by the shortest path shown, without leaving the page?
- Does every section map to a reader question, and are Contributing, Changelog, and License, where each exists,
  one-line pointers to the file where each lives?
- Is every claim verified, or named as unverified with the reason?
- Is every placeholder replaced by a sourced fact, or left and named in your report?
- Is each device present because the user asked for it or the surrounding documentation already uses it, and did you
  name the devices you left out with the trigger that would justify each?
- Did `plain-language-writing`'s reader-ready pass run over the finished file?

## Critique Report

Report in this shape, and change nothing.

1. **Verdict**: `Ready`, `Ready after changes`, or `Not ready`, then one sentence saying whether a visitor gets the
   five reader questions answered, in order. An open Must fix finding rules out `Ready`. Use `Not ready` when the
   README needs a rewrite rather than local fixes.
2. **Scope**: the README and its revision, the template or audience row judged against, how you judged it (reading, the
   audit script, a run of the install path), and the section map: each section with the reader question it answers, or
   "none".
3. **Findings**, most consequential first, tagged `F1`, `F2`, and so on. Each gives its tier, the section, the reader
   question it fails, what that costs the reader, the evidence, and the fix as a concrete change.
   - **Must fix**: the README fails the question it exists for, or states something false. Examples are a README that
     never says what the project is, a documented flag the parser lacks, and an install that fails.
   - **Should fix**: a question answered late or out of order, a section that answers nothing, a term a stranger cannot
     follow, or template filler.
   - **Consider**: an optional improvement. Report at most five, and say how many you left out.
4. **Unverified**: each claim you could not check, with the check that would settle it. An install path you could not
   run belongs here.
5. **Next checks**: the cold-reader test, a truth audit of the wider documentation set (`documentation-architecture`),
   and any check still to run.
6. **What holds**, only when something specific should survive a rewrite: at most two sentences, with its location.

Leave out scores, grades, and percentages. A clean README gets the verdict, the scope, and the next checks.

## Failure Modes

| Failure | Prevention |
| -- | -- |
| Rewriting before diagnosing | Fix the prose and keep a broken install, and nothing improved. Diagnose first. |
| Padding to look serious | A four-section README for a single-purpose project is complete. Extra sections read as abandoned. |
| Marketing voice | Superlatives without evidence lower trust. Make each claim checkable or cut it. |
| Fabricated status | Never write "production ready", "battle-tested", or a user count the user did not give you. |
| Judging one render target | Check the registry page and the code host separately. |
| Leading with the cheapest fix | The badge row is fast and rarely valuable. Follow the default fix order. |

## References

- [references/reader-questions.md](references/reader-questions.md): read before drafting, rewriting, or critiquing. The
  five reader questions, the opening, positioning, showing it working, what to cut, and humor.
- [references/readme-by-audience.md](references/readme-by-audience.md): read when choosing a template or section order.
- [references/devices-and-rendering.md](references/devices-and-rendering.md): read for badges, contents lists, images,
  demos, registry rendering, and the repository's own description and topics.
- [references/audit-checks.md](references/audit-checks.md): read before a critique, and for the cold-reader test.
- [references/exemplars.md](references/exemplars.md): read for the evidence behind the rules and the finer moves.
