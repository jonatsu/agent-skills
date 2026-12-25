---
name: docs-structure-audit
description: Audit the structure, navigation, and coverage of an existing docs set people read, whether for developers, contributors, end users, or operators, in a repository, on a docs site, or in a help centre. Use for a docs audit, gap analysis, or reorganization plan, or when readers cannot find or finish what the docs should cover. Find scattered setup guidance, missing or duplicate pages, and mismatches between navigation and content. Assess whether tutorials, how-to guides, reference, and explanations serve readers, using Diátaxis or the project's existing scheme. Report what readers struggle to find or use and what to fix first. Not for designing a docs layout, placing one document, or how agents route through the docs (documentation-architecture), or writing a page (writing-documentation).
license: MIT
metadata:
  author: Joonas Onatsu
---

# Docs Structure Audit

Trace how readers find and use existing documentation. Identify where the structure blocks a task and propose
the smallest fix that lets the reader continue. Leave changes to the docs and their publication to separately
authorized work. Flag suspected technical inaccuracies for verification by the owner.

## Set the Scope

Start with the request, entry pages, and any visible navigation or repository conventions. Name the audience,
the task, the starting point, and the available evidence. Ask only when a missing answer would change which
readers or tasks you audit. State any assumptions.

Audit the affected paths by default, even when the complaint concerns the whole docs set. For an explicit
site-wide inventory, migration assessment, or baseline measurement, expand the audit using
[Full-set audit](references/full-set-audit.md). Say what you sampled and what you could reach.

## Walk the Reader's Path

1. Pick tasks the requested audience needs to complete. If both users and contributors matter, trace first use
   and contributor setup separately. Start from the entry point each would have, such as a README or docs landing page.
2. Follow the links and labels a new reader would see. Compare them with the relevant files or rendered pages.
   Record where the reader has to guess, backtrack, switch guides, or search for a required step.
3. Check whether each page serves its job. Use the project's own categories if they make sense to its readers.
   For Diátaxis, a tutorial teaches by doing, a how-to accomplishes a task, reference gives facts, and explanation
   builds understanding. Keep facts or explanation beside a procedure when readers need them to finish it.
4. Confirm each gap or duplicate against the available pages and the reader's task. Use support questions, search
   results, or a failed walkthrough when available. A missing required step is evidence even without analytics.
   Mark more speculative gaps as unverified. Confirm apparent orphans against rendered navigation, generated
   routes, and intentional exclusions before reporting them.
5. Prioritize fixes by the task they unblock. Give every routine task one authoritative procedure a reader can follow
   end to end. Link to shared reference material. Propose a move or split only when it improves a reader's path, and
   account for existing links, anchors, and redirects. For duplicates that disagree, identify who can settle which
   instructions are correct.

For end-user docs, the entry points also include in-product help, help-centre search, and links from error messages.
Support tickets and searches that found nothing are the strongest evidence of a gap. Check that the docs name
screens, menus, and settings as the interface labels them now, and that each procedure matches the product version
the reader runs.

The walk is done when each selected task has a traceable route, an evidenced obstacle, or a named evidence gap.

## Report

1. **Verdict.** Use `Ready` when no Must fix finding is open, `Ready after changes` when the listed fixes suffice,
   or `Not ready` when the set needs rework or an unresolved decision. State what the verdict covers.
2. **Scope.** Name the audience, tasks, entry points, evidence, and checks performed.
3. **Findings.** Order by reader impact. Give each finding an ID such as `F1`, location, consequence, evidence,
   and one actionable fix. Use Must fix for a blocked core task, Should fix for material friction, and Consider
   for optional improvements. Give at most five Consider findings and state how many you omitted.
4. **Unverified.** State what you could not establish and the check that would settle each point.
5. **Next checks.** Name the paths to walk after the fixes. If the structure keeps drifting, suggest a check or
   assignable review step for the observed failure.
6. **What holds.** Name a specific structure worth preserving, when one matters.

Report observed measurements with their coverage and source. If asked to save the report, use
`<reviews-folder>/YYYY-MM-DD-<subject>.md`, where `<reviews-folder>` is the project's review location, `docs/reviews/`
when it has none.

See [Attributions](ATTRIBUTIONS.md) for the source and license.
