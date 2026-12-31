---
name: repo-audit
description: Audit an existing repository read-only, then land the fixes the user approves. Covers its linter, type-checker, and formatter configuration (stale suppressions and exclusions, outdated or misconfigured checkers, unused rules worth enabling with their violation counts) and its hygiene (tracked files that should be ignored, large files and history blobs, committed secrets and personal paths). Use for a lint or config audit, a cleanup assessment, a scan of the repository for committed secrets or large files, or to enable a checker rule and fix its violations. Setting up hooks and config files belongs to repo-setup, and a security review of the code to security-review.
license: MIT
compatibility: Runs the repository's own checkers, so each one the audit covers must be installed; the hygiene audit uses git and a credential scanner such as Betterleaks. Reading latest releases needs network access.
metadata:
  author: Joonas Onatsu
---

# Repository Audit

Find what a repository's checks miss and what it tracks that it should not, without changing anything until the
user decides. The audit has two kinds:

- **Checker audit:** make the checks catch more without losing anything they catch today. It finds suppressions
  whose reason is gone, checkers that are stale or misconfigured, and rules worth enabling, each backed by a count
  the agent ran. Follow steps 1 to 6.
- **Hygiene audit:** find tracked files that should be ignored, large files, committed secrets or personal
  paths, and patch files Git may rewrite. Follow [Hygiene Audit](#hygiene-audit).

Run the kind the request names, and both when it asks for a full audit. The request may also narrow the focus,
such as one language, a category such as security, or everything. Audit only that focus, and name what you left
out.

These audits cover what the checks catch and what the repository tracks. Whether the project as a whole is easy to
use, adapt, and maintain belongs to `project-quality-review`, which may bring this audit in for its hygiene surface.

The audit is read-only. Every change to configuration, code, or tracked files waits for the user's decision on
that specific finding. Enabling a rule rewrites code across the tree, and suppressing one removes protection.
Untracking a file or rewriting history can lose data.

## Hygiene Audit

Run each scan in the focus and change nothing:

- Gitignored but tracked files: `git ls-files -ci --exclude-standard`.

- Large tracked files: `git ls-files -z | xargs -0 du -k -- | sort -rn | head`. The NUL separators and the `--`
  keep a file name such as `-big file` from being read as an option.

- Committed secrets: `betterleaks git .`, or the repository's established credential scanner.

- Personal paths and project-specific patterns, where the repository configures Secretlint:
  `pre-commit run secretlint --all-files`. It reads the working tree, not history.

- Patch protection, where `git ls-files '*.patch' '*.diff'` lists any file:
  `git check-attr text whitespace -- <one listed file>` must report both as `unset`. The fixing hooks must
  exclude those files, and `.editorconfig` must unset its rules for them. Without `-whitespace`, a global
  `apply.whitespace=fix` makes `git apply`, `git am`, and apply-based rebases strip context-line spaces inside
  a patch file and corrupt it.

- Large blobs anywhere in history: offer this heavier scan, and run it only when the user wants it:

  ```sh
  git rev-list --objects --all |
    git cat-file --batch-check='%(objecttype) %(objectsize) %(rest)' |
    awk '$1 == "blob"' | sort -k2 -rn | head
  ```

Report each finding in [the shape step 5 sets](#5-report), with its path and remediation, and never with a
secret's value. When the audit should also
check whether the README or other documents are still true, run `documentation-architecture`'s truth audit beside it.

The hygiene audit is done when every scan in the focus has run, or is reported as not run with its reason. Each
finding must also name its path and remediation.

Land each approved hygiene fix on its own, after the user decides that finding:

- **Tracked but ignored file:** untrack it with `git rm --cached -- <path>`, which keeps the working copy. Where
  the ignore rule itself is wrong, fix `.gitignore` instead, as `repo-setup` describes.
- **Large file:** move it out of the tree or to Git LFS, as the user chooses.
- **Unprotected patch file:** add the missing protection, as `repo-setup`'s assets show.
- **Leaked credential:** have the owner rotate it first, because removing it from history does not revoke a copy
  someone already has. Hand the history rewrite to `git-commits-and-recovery`.

## 1. Inventory the Checkers

Find every place a check runs: the pre-commit configuration, CI workflows, task-runner recipes, and each
tool's own configuration file. A checker can run in several layers with different settings, and a gap between
layers is a finding.

Record for each checker:

- the version the repository runs, and the latest release, read from its registry or changelog, never from
  memory;
- every configuration file it reads, including sections inside a shared file such as `pyproject.toml`;
- the rules it enables, ignores, and ignores per file; and
- the layers that run it, and whether they pass it the same configuration.

Read the configuration's comments as you go. A comment explaining why a rule is off is a recorded decision,
and step 4 respects it.

The step is done when every language in the focus has its checkers listed, or is reported as unchecked.

## 2. Prove Every Suppression

A suppression is anything that turns a check off for some code: a global ignore, a per-file ignore, an inline
directive, a path exclusion, or an environment override such as a parser option or a set of declared globals.
Each exists for a reason in the code, and a suppression whose reason is gone is stale.

Use the checker's own unused-suppression detection first, since it is exact and cheap.
[references/checker-recipes.md](references/checker-recipes.md) lists it per tool. Where a tool has none, lift the
suppression and rerun the check on exactly the code it covers: zero violations means it is stale. For an
environment override, search the covered code for the construct it allows, such as a Node global in browser
code.

**Zero violations means stale only when the command could have reported one.** A count taken with the
repository's configuration still applies every other suppression, so a rule silenced by a per-file ignore
reports clean under `--select`. Lift the suppression under test in the command itself, and prove the command
can see the rule by running it once on a file that violates it.

Check the layers against each other too: a path excluded in one layer and checked in another gets formatting
without linting, or linting without formatting.

The step is done when every suppression in the focus is classed as still needed, with the violation count or
construct that proves it, or as stale.

## 3. Find Misconfiguration

Look for duplicated or conflicting entries, rules the current version renamed or removed, exclusions naming
paths that no longer exist, and checkers whose runs disagree with their editor or CI copies. Most tools warn
about unknown rules when they run; read that output rather than trusting a silent exit.

Where a formatter and a linter govern the same syntax, run them in configured order twice. A sound pair
reaches a fixed point: the second pass changes nothing and every checker passes.

## 4. Count Candidate Rules

List the rules the installed version offers but the configuration does not enable. Skip a rule the
configuration documents as rejected, unless you have a concrete way around the recorded reason; name that way
in the report.

Count each candidate's violations across the focus, with the command from step 2's proof. A candidate at zero
is a free guardrail: enabling it costs no code change. For the rest, pick two or three real violations that
show why the rule matters here.

Rank candidates by value to this repository against the effort to fix. A rule that catches real defects
outranks a style preference, an auto-fixable rule costs less than one needing judgment, and a rule echoing a
convention the repository already documents in its style guide or agent instructions ranks higher.

## 5. Report

Report in these parts:

1. **Verdict:** `Ready` when no Must fix finding is open, `Ready after changes` when the listed changes fix it,
   and `Not ready` when a finding needs a decision the audit cannot make, such as rotating a leaked
   credential. Then one sentence on what the checks miss, such as "the linter never runs in CI (F1), and two
   suppressions are stale (F2, F3)".
2. **Scope:** the audit kinds and the focus, what was left out, each checker and layer examined, and open
   branches or pull requests that change the same configuration, so the user can batch.
3. **Findings**, tagged `F1`, `F2`, and so on, by tier. Within each tier, keep this order, because each group
   costs less to act on than the next:
   - **Misconfiguration and staleness:** stale suppressions with their proof, available version updates,
     invalid or conflicting entries, and layer gaps.
   - **Free guardrails:** every zero-violation candidate, listed together as one finding.
   - **Rules worth enabling:** one finding per candidate, in rank order.
   - **Tightenings:** stricter modes of enabled rules, lower thresholds, and broad ignores that could narrow
     to the files that need them.
4. **Unverified:** suppressions or rules whose count the command could not prove, each with the check that
   would.
5. **Next checks:** scans not run, with the reason for each, the heavier history scan if the user wants it,
   and the reviews to run next.
6. **What holds**, only when a configuration decision should survive the changes: at most two sentences, with
   its location.

When the report is saved in the repository, put it in `<reviews-folder>/YYYY-MM-DD-<subject>.md`, where
`<reviews-folder>` is the repository's own home for reviews (`docs/reviews/` when it has none), never with research
notes.

Give each finding one tier:

- **Must fix:** a check does not run where the repository believes it does, or a tracked file is harming the
  repository: a committed secret, or a patch file Git may corrupt.
- **Should fix:** a stale suppression, a misconfiguration, a version update, a tracked-but-ignored or large
  file, the free guardrails, and a rule worth enabling that catches real defects.
- **Consider:** a rule that enforces a style preference, and a tightening. Report at most five, and say how
  many you left out.

Write each rule worth enabling as:

````markdown
#### F<n>: <tool> <rule>: <what it catches> (<count> violations)

Tier: <Should fix or Consider>.

<Why it matters for this repository.>

`<path>:<line>`, before and after:

```<language>
<the real code, then the fixed code>
```

Effort: <auto-fixable, mechanical, or needs judgment>.
````

Then ask which findings to act on, and stop.

## 6. Apply Approved Changes

Land each approved finding as its own commit, in the repository's commit convention, so a reviewer can accept
or revert one rule without the others:

- **Enable a rule or tighten one:** change the configuration, fix every violation, and rerun the rule to zero.
- **Remove a stale suppression or fix a misconfiguration:** change only that entry.
- **Reject a candidate:** add a comment beside the configuration saying why it stays off, so the next audit
  respects the decision.

Fix a violation without changing behavior. When the only fix changes behavior, or you cannot tell, stop and
report that violation; adding a new suppression to finish the rule would remove protection the user did not
agree to lose. Run the formatter after fixing, and the tests that cover changed files.

Before each commit, diff the configuration: it adds or removes exactly the approved entry, and no existing
rule or exclusion has vanished. After a rebase, check again for duplicated or lost entries. Then run the
repository's full checks.

Branches, pushes, and pull requests follow the repository's conventions and need the user's authorization.

The work is done when every approved finding has landed or been reported as blocked, each commit passes the
repository's checks, and the undecided findings are listed for the user.
