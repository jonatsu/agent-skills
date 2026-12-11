---
name: common-repo-documents
description: "Choose, write, refresh, or critique a repository's common documents from bundled templates: CONTRIBUTING, SECURITY, CODE_OF_CONDUCT, SUPPORT, GOVERNANCE, FUNDING.yml, ROADMAP, LICENSE, and issue and pull request templates. Use when a repository needs one of these, when deciding which ones a project needs, when they need refreshing, or when someone asks whether one is good. Not for the README (writing-readmes), a standalone quickstart page (writing-developer-quickstarts), a CHANGELOG or release notes (writing-changelogs), tutorials, how-tos, references, or runbooks (writing-documentation), for checking whether their claims are still true (documentation-architecture), or for config files and hooks (repo-setup)."
license: MIT
compatibility: Requires the plain-language-writing skill, which owns the sentences of every document this skill writes.
metadata:
  author: Joonas Onatsu
---

# Common Repository Documents

Use this skill for the documents a visitor opens with a specific question about a project: how to get a change
accepted, how to report a vulnerability privately, how they will be treated, where to get help, who decides, where
the project is going, or whether they may use it.

- `writing-readmes` owns the README, which points to each of these files in one line.
- `writing-documentation` owns tutorials, how-to guides, references, explanations, runbooks and decision
  records.
- `writing-changelogs` owns `CHANGELOG.md`, release notes, and change notes.
- `repo-setup` owns configuration files, hooks, and the repository bootstrap that calls this skill.
- `documentation-architecture` owns the truth audit that checks a document's claims against the tree.
- `plain-language-writing` owns the sentences. Load it before drafting prose, and finish with its reader-ready pass
  as well as this skill's Before Delivery checks.
- `markdown-rewrap-and-checks` owns mechanical Markdown work. Where the repository wraps lines with trailing-backslash
  hard breaks, rewrap a finished document with its `mdwrap.py` rather than by hand.

A review request splits by what is being judged. "Does it read well" is this skill; "is it still true" is
`documentation-architecture`'s truth audit. A thorough review wants both.

## Iron Law

**Every section answers a reader question, or it goes.**

A section earns its place by answering something the reader is actually asking at the moment they reach it.
Convention and presence in a template earn nothing. Given a list of sections, an agent fills all of them, and
the result is uniformly flat because nothing in it was chosen.

## Workflow

- **Draft.** Establish what the project is and who it serves before writing a line. Where the repository does
  not settle it, ask; an invented purpose is the one error nothing downstream repairs. Start from the file's
  template in `assets/`. Deliver the plain document. Done when every [Before Delivery](#before-delivery) item
  passes.
- **Refresh.** Inventory the common documents the repository has and where each lives. Decide which ones its
  kind of project needs, using [Choose the Files](#choose-the-files). Propose the set: each file to add, rewrite,
  or leave, with its reason. Then draft or rewrite each approved file. Done when every approved file passes its
  checks and every file left alone is named.
- **Rewrite.** Diagnose against the visitor's questions first: which are unanswered, which are answered out of
  order, which sections answer nothing. Show the diagnosis before the replacement. This mode changes the
  framing, not the facts. Done when every accurate claim of the original survives or is listed as cut with its
  reason. Every Before Delivery item must pass too.
- **Critique.** Report as [Critique Report](#critique-report) describes. Judge quality only, and route factual
  verification to `documentation-architecture`'s truth audit. Done when every section is mapped to a question or
  reported as answering none.

Return text or a diff for an existing file unless the user asked for an in-place edit.

Before drafting, rewriting, or critiquing a file, read [references/landing-files.md](references/landing-files.md):
the rules each file's template cannot carry, and the check that tells you each file is done.

## Choose the Files

Each file answers one visitor question. Add a file when its question will be asked; a file nobody needs is one
more to keep true.

| File | Visitor question | Add it when |
| -- | -- | -- |
| `LICENSE` | May I use this? | The user has chosen a licence |
| `CONTRIBUTING.md` | How do I get a change accepted? | Outsiders may send changes |
| `SECURITY.md` | How do I report a vulnerability privately? | The project is public |
| `CODE_OF_CONDUCT.md` | How will I be treated, and whom do I tell? | People other than the maintainer interact |
| Issue and pull request templates | What do the maintainers need from me? | Outsiders open issues or pull requests |
| `ROADMAP.md` | Where is this going, and is my need on it? | Users plan around the project's direction |
| `SUPPORT.md` | Where do I get help? | Help requests arrive in the wrong channel |
| `GOVERNANCE.md` | Who decides, and how? | More than one person holds merge or release power |
| `FUNDING.yml` | How do I pay for this? | The maintainers accept money |

Each file's template sits in `assets/` under the file's name, such as `assets/SECURITY.template.md`. The issue
templates are in `assets/ISSUE_TEMPLATE/`, and the pull request template is `assets/PULL_REQUEST_TEMPLATE.md`.
`LICENSE` has none; use the licence's canonical text.

Fill a template completely, and replace every `{{PLACEHOLDER}}` with a fact from the repository or the user. A
plausible invented contact, command, or response time misleads the visitor who acts on it. When no source supplies
a fact, leave its placeholder and name it in your report. Delete each section that answers no question for this
project.

### Place the Files

Follow the repository's convention first. Many repositories keep `ROADMAP.md` under `docs/`.
Without a convention, propose the root for each file, or `.github/` for the files below, alongside the draft, and
create it once the user agrees. The issue templates, the pull request template, and `FUNDING.yml` go in `.github/`
instead. GitHub reads the community files from `.github/`, the root, or `docs/`, in that order. The community files
are `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, and `SUPPORT.md`. A copy in `.github/` therefore hides
one at the root. `FUNDING.yml` works only in `.github/`, and `LICENSE` stays at the root by convention.

The README points to each of these files that exists, in one line, at the path where it lives. When you add or move
a file, update that pointer, or name the change for whoever maintains the README.

## Write for a Stranger

The reader does not share your knowledge anywhere on the page. Explain each term they may not know, whether
project-specific or a standard, format, or technique, once at first use. Link an unfamiliar tool or standard to
its own documentation rather than describing it.

Bold only the one-line label above a code block or a hazard the
reader must not miss. Never bold the opening words of every list item. Keep every fact, number, and condition the
project's own sources give, and state nothing they do not.

## Match the Set Before Imposing a Default

When the project already has documentation, infer its conventions before drafting: heading style, register,
example density, decoration. Two documents make a convention; one is a coincidence. An evidenced house
convention outranks this skill's defaults for anything it covers, because consistency across a project serves
a reader more than one improved page. `writing-documentation` carries the fuller method for building a style
profile. With no documentation set to match, this skill's defaults govern.

## Before Delivery

For every file:

- Is every placeholder replaced by a sourced fact, or left in place and named in your report?

- Does the file sit where the repository's convention, or the placement default, puts it?

- Does the README's pointer name the path where the file lives, or is the missing pointer named in your report?

- Did `plain-language-writing`'s reader-ready pass run over the finished file?

- Is every term a stranger may not know explained or linked at first use?

- Does each section lead with its point, with bold limited to code-block labels and hazards?

- Did every fact, number, and condition from the project's sources survive, with nothing added they do not state?

- Did the file's own check in `references/landing-files.md` pass?

## Critique Report

A critique judges how well each file answers its visitor's questions, and changes nothing. Report:

1. **Verdict**: `Ready`, `Ready after changes`, or `Not ready`, then one sentence saying whether a visitor gets
   the file's questions answered, in order. Any open Must fix finding rules out `Ready`; use `Not ready` when the
   file needs a rewrite rather than local fixes.
2. **Scope**: the files and their revision, the template judged against, and the section map: each section with
   the reader question it answers, or "none".
3. **Findings**, most consequential first, each tagged `F1`, `F2`, and so on. Give each its tier, the section,
   the reader question it fails, what that costs the visitor, and the fix as a concrete change.
   - **Must fix**: the file fails the question it exists for. Examples are a `SECURITY.md` with no private
     channel, a `CONTRIBUTING.md` that never says how a change gets accepted, and a placeholder or invented fact
     left in.
   - **Should fix**: a question answered late or out of order, a section that answers no question, a term a
     stranger cannot follow, or template filler.
   - **Consider**: an optional improvement. Report at most five, and say how many you left out.
4. **Unverified**: each claim whose truth the critique cannot judge, such as a command or a contact, left for
   `documentation-architecture`'s truth audit.
5. **Next checks**: that truth audit, and any check from `references/landing-files.md` still to run.
6. **What holds**, only when something specific should survive a rewrite: at most two sentences, with its
   location.

A clean file gets the verdict, the scope, and the next checks.
