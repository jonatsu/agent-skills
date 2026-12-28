---
name: writing-developer-quickstarts
description: "Write, revise, or audit developer quickstarts for an API, SDK, CLI, or self-hosted tool. Use when developers need a guide to their first working result, when product onboarding steps stall at a command or hide a prerequisite, or when a first-run guide needs checking from a fresh environment. Use writing-readmes for repository READMEs, writing-documentation for tutorials and contributor setup, docs-structure-audit for navigation across pages, and docs-code-sample-standards for testing code samples in CI."
license: MIT
metadata:
  author: Joonas Onatsu
---

# Writing Developer Quickstarts

Get a developer who knows the problem and is new to the product to one working result. Link the quickstart
from the README or docs landing page so readers find it. Link to the project's contributor setup, tutorial, and reference
when they answer questions the reader will have next.

## Choose the Path

1. Establish the reader's starting point and the result they should see. Use the project and the request to
   answer both. Ask only when the answer changes the path. Choose a result that demonstrates the product's value,
   such as reading back the record the reader just created or inspecting the file the CLI just generated.
2. Choose a supported environment and the shortest path that produces that result. Check whether the project
   already offers a sample, scaffold, or sandbox that removes setup. Link to other verified environments when
   readers need them. Where a page shows multiple paths, verify each as a complete quickstart.
3. Identify the prerequisites before writing the steps. Include supported versions, account or credential access,
   network access, and any cost that can block the reader. Include how to check each requirement where practical.
   Link to the existing owner for substantial setup and tell the reader when to return. For gated access, say
   what readers need to request and who can provide it. Include access delays in any timing claim that covers them.

Use a regular docs page by default. Choose tabs, a console, a notebook, or a sandbox when it removes a specific
blocker. Check credential and data handling, fallback access, and who will keep it running before depending on it.

## Write or Revise the Guide

For a revision, walk the current path first where possible. Record what worked and where a new reader got stuck.
For a new guide, check commands and expected results against the supported product version before drafting.

When readers report getting stuck, or a metric shows them dropping off, find the first blocker before you rewrite.
Establish what the report or metric counts. Get the page and one concrete failure, then walk the published path from
a fresh start to the first step that fails as written. Report that step as observed. Keep any claim about how many
readers it stops, or why, unverified until reader evidence supports it.

1. Open with the result the reader will see and the prerequisites they need. State a time estimate only when a
   timed run supports its scope. Identify any separately timed setup or provisioning.
2. Give each step an outcome-led heading. State where to run the command or put the file. Use copyable commands
   and complete files where needed. Keep shell prompts and sample output outside command blocks. Use clear
   placeholders, such as `<YOUR_TEST_API_KEY>`, and use the product's approved credential handling.
3. Show what the reader should see when each step needs a check. Use observed output or describe the stable part
   when values vary. If a likely failure would block progress, give the shortest recovery or link to its guide.
4. End with the check that proves the promised result. Link to the most relevant next task, reference, or help.
   Keep background, configuration choices, and production guidance in their own documents.

Read the [page pattern](references/page-pattern.md) when drafting the page or choosing how to show a step.

## Verify the Reader's Path

Use the [clean-run protocol](references/verification.md) for a draft or an existing guide. Start without cached
credentials, developer defaults, or tools the page does not account for. Follow the published path, including any
required setup links, and use an authorized test environment. Record any differences from the reader's environment.

The path passes when the prerequisites are discoverable before they are needed, the instructions work as written,
and the documented result matches what the reader can observe. If the guide promises a time, check it against the
stated starting conditions. After a fix, rerun the full affected path. If access or a tool prevents verification,
mark what was unverified and give the environment, steps, and result needed to finish the check.

When asked how to stop a verified guide from going stale, read the [maintenance guidance](references/verification.md#keep-the-path-working).

## Report an Audit

For an audit, deliver the report. Revise the page when the request includes a revision. Save a requested report as
`<reviews-folder>/YYYY-MM-DD-<subject>.md`, where `<reviews-folder>` is the project's review convention, `docs/reviews/`
when none exists.

1. **Verdict**. Use `Ready`, `Ready after changes`, or `Not ready`. Follow it with one sentence answering whether
   the quickstart gets the intended reader to its promised result. Use `Ready` only when a clean run covers the path
   to the promised result and no Must fix finding is open. Without that run, use `Ready after changes` and make the
   run a Next check. Use `Ready after changes` when the fixes are sufficient. Use `Not ready` when the path needs
   rework or a decision.
2. **Scope**. Name the page, reader, path, environment, and checks performed.
3. **Findings**. Order them by impact. Label each `F1`, `F2`, and so on. Give the step, observed evidence,
   consequence, and proposed fix. Mark blockers or misleading success claims as Must fix. Use Should fix for
   material friction and Consider for optional improvements. Limit Consider to five and state how many were omitted.
4. **Unverified**. Give each open question and the check that would settle it.
5. **Next checks**. Name the commands or walkthroughs to run after fixes.
6. **What holds**. When useful, name one specific thing to preserve in at most two sentences.

A clean report gives the verdict, scope, and next checks. Include Unverified when evidence is missing, and keep
unobserved defects out of Findings.
