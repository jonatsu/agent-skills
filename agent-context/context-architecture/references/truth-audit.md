# Truth Audit

Find where a repository's documentation no longer tells the truth, or will soon stop, and hand the user a
menu of verified fixes to choose from. The audit covers any natural-language artifact that teaches a reader
what is true: READMEs, guides, runbooks, plans, decision records, notes, and agent instruction files. Code,
configuration, tests, and live behavior are the evidence, not the target; code comments and docstrings are left
to a code review.

A README accuracy check is this audit with a one-file surface; run the same steps. It asks whether the README
is still true, not whether it reads well; the second question belongs to a README-writing review, and a
thorough review asks both.

The audit is read-only. Nothing changes until the user selects items from the menu.

## Contents

- 1. Learn the repository's conventions
- 2. Map the claims
- 3. Verify before reporting
- 4. Classify the problems
- 5. Tier and rank
- 6. Report and ask
- 7. Execute the selected items

## 1. Learn the Repository's Conventions

Read the always-loaded instruction file (the `AGENTS.md` or `CLAUDE.md` an agent loads in every session), the
documentation index, and any style or contributing guide first. Learn where each kind of knowledge is filed, how
documents are named and dated, and how a finished plan or an archived note is marked. Every move, archival, or promotion
you later propose lands in the home the repository defines, next to an existing sibling of the same kind. Where the
repository has no convention for a case, say so, and propose one consistent with its structure.

Decide each document's freshness expectation from its genre before judging it. A dated investigation or a superseded
decision record is supposed to describe the past; it is stale only when it reads as current guidance.

## 2. Map the Claims

List the durable claims in the surface, and for each one the source that owns it:

- behavior of the product or system;
- setup, usage, operation, deployment, and recovery procedures;
- meanings of configuration, data, and API fields;
- permission, privacy, and safety boundaries;
- names, lifecycle, ownership, and deprecation state; and
- decisions, their rationale, and migration status.

A claim with no clear owner, with several competing statements, or living only in a fragile place such as a
copied example, an old plan, or a commit message, is already a finding.

## 3. Verify Before Reporting

Check each checkable claim against the source that owns it:

- commands against the task runner, package scripts, build files, and CI workflows;
- paths, file names, headings, and anchors against the tree;
- flags, environment variables, and defaults against the code or the tool's `--help`;
- capabilities and supported versions against code and dependency manifests;
- links against their targets; and
- present-tense operational claims against live behavior, when a safe probe exists.

Search for every reference to a document before proposing to move, merge, rename, or archive it. A claim you
cannot verify with the evidence available goes under Unverified, with the evidence that would settle it, never
under Findings.

## 4. Classify the Problems

Name each finding by its class, and fix the root rather than each symptom: three stale copies of one setting
usually need one owner and two pointers, not three edits.

- **Stale claim:** a command, path, link, name, or behavior that no longer matches its source.
- **Duplicated or unowned fact:** the same fact stated in several places, conflicting explanations, or a fact
  with no owner, including generated output edited by hand.
- **Mirror of a volatile fact:** a list of values, defaults, flags, routes, versions, or command output copied
  from a source a reader can look up. It adds an edit site to every change of the source. Replace it with a
  pointer plus whatever meaning or gotcha the source lacks. A self-referential count, such as "the three steps
  below", is the smallest case: delete the number and let the list speak.
- **Misleading status:** a finished plan that reads as active, an investigation that reads as a contract, a
  draft that cannot be told from current guidance at first glance, or a ledger entry for work that is done,
  handled elsewhere, or stale.
- **Wrong home:** a fact far from the file someone edits when the fact changes; a concept used by two areas
  but documented inside one of them; a lasting rule trapped in a dated investigation.
- **Area content in an over-budget root file:** once the root file passes its budget, about 200 lines, the passages
  about each of its largest areas are a Should fix finding, largest first. Its fix is the move: put them in that area's
  `AGENTS.md`, creating it with a `CLAUDE.md` symlink when it is missing, and replace them at the root with a link
  line. Give the exact move in the finding, and offer to apply the moves once the report is read. A must-follow rule
  stays at the root as one line when an agent can break it from outside the area, or when breaking it is a security or
  data-loss defect. Area text in a root file within its budget is not a finding. Count only the passages that apply to
  that area alone: orientation lines and repository-wide rules that name a path stay.
- **No update path:** nothing tells whoever changes the underlying truth to change this document. Propose a
  change-time note beside the source, such as "update the setup guide when changing this file", rather than a
  one-off correction.
- **Knowledge to promote:** the same question answered more than once in sessions, reviews, or chat; a
  commit message that explains the system rather than the change; a procedure improvised twice; a debug note
  whose conclusion is a lasting rule. Promote the rule and point back to the narrative.
- **Knowledge to retire:** a document nothing references, unchanged while its subject changed. Verify it once,
  then archive or delete it by the repository's convention.
- **Generic explanation:** a passage teaching a well-known tool or framework's standard behavior. The test: would
  the sentence be true in any repository using that tool? If yes, name the mechanism and keep only what differs
  here.
- **Missing check:** a runbook step without an observable success condition, or a procedure with no rollback.

## 5. Tier and Rank

Give each finding one tier by what the document does to its reader:

- **Must fix:** a reader who follows the text now acts wrongly, such as running a stale command, trusting a
  finished plan, or crossing a permission or safety boundary.
- **Should fix:** the text is true now but goes wrong at the next change of its source, as with a duplicated or unowned
  fact, a mirror, a wrong home, area content in the root file, or no update path. A defect that costs every session in
  an always-loaded file is also Should fix.
- **Consider:** an optional tidy-up, such as knowledge to promote or retire, or a generic explanation. Report
  at most five, and say how many you left out.

Within each tier, order findings by impact on the reader, confidence of the evidence, and cost of the fix, putting
verified, high-impact, cheap fixes first. Weight by how often the text is loaded: a sentence in the always-loaded file
costs every session, while a page read on demand costs only its readers, so the same cut is worth more there.

## 6. Report and Ask

Report in these parts:

1. **Verdict:** `Ready` when no Must fix finding is open, `Ready after changes` when the listed changes fix it,
   and `Not ready` when a finding needs the owner to decide which source is right. Then one sentence on the
   documents' truth, such as "the setup guide no longer matches the build: two commands fail (F1, F2)".
2. **Scope:** the surface covered, the conventions it was judged against, and how each kind of claim was
   checked: the tree, a command, a safe probe, or reading.
3. **Findings**, tagged `F1`, `F2`, and so on, in tier and rank order. Tags never change meaning within the
   conversation, so the user can answer with them.
4. **Unverified:** each claim the evidence could not settle, with the evidence that would.
5. **Next checks:** probes not run, and the reviews to run next.
6. **What holds**, only when a document's design should survive the fixes: at most two sentences, with its
   location.

Write each finding as:

```markdown
#### F2: Mark the finished auth migration plan as done

- Tier: Must fix
- Class: misleading status
- Evidence: `docs/plans/auth-migration.md` reads as active; the deploy config and `docs/auth.md` show the
  migration completed.
- Why it matters: agents treat its open steps as pending work.
- Change: archive it by the repository's plan convention, and move its two open questions to the backlog.
- Done when: the plan sits in the archive, and the backlog holds both questions.
```

Record the audit in a dated review (`docs/reviews/` or the repository's own home for reviews) where the repository keeps
evidence or the user asks for one.

Then ask which findings to execute. Accept any compact answer, such as `F1 F3`, `all except F4`, or
`investigate the flag default first`.

## 7. Execute the Selected Items

Restate the selected findings in one sentence. Re-read each affected document before editing, because the tree
may have changed since the audit. Change only what the selected items name, and leave unrelated work in the
tree as it is. When re-reading shows an item no longer holds, stop that item and report why.

Before correcting a stale claim, decide whether the document or the implementation states the intended
behavior; a document can be right and the code wrong. Update a "last reviewed" or "verified" date only after
checking the content that date vouches for.

Run each item's done check, and report it as met or not. Items the user did not select stay in the report as
open.
