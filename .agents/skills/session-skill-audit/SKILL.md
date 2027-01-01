---
name: session-skill-audit
description: "Audits recorded Claude Code, Codex and Oh-My-Pi sessions to find where skills, rules or checks failed the work, and names the repair that would have prevented it. Use to review how recent sessions went, to find waste or code-quality defects that recur across sessions, or to judge whether a skill that never loads should have. Not for reviewing one skill without sessions (`skill-review`) or repairing a skill (`skill-writing`)."
license: MIT
metadata:
  author: Joonas Onatsu
  scope: repo-local
---

# Session Skill Audit

Grade what the agent **did**, from sessions that already happened, and convert the result into a repair.

This skill is for the `agent-skills` repository, and runs its `just` recipes from the repository root. It reads the
user's own session history on this computer.

**Never put session content into a tracked file, a commit message, or an issue,** because this repository is public.
That covers quoted text, file and project names, paths, and session ids. Show them to the user in the conversation, or
in a file under `.scratch/`, which Git ignores.

**The finding is the product, not the score.** A session that went badly is only interesting once you can name
what would have prevented it. Every judgment below ends in that name or it is discarded.

## Workflow

### 1. Collect the evidence yourself

```bash
just sessions-coverage                                                # which skills load, per agent
just sessions-extract --out .scratch/<YYYY-MM-DD>-session-audit --limit 20
```

`sessions-extract` reads Claude Code, Codex and Oh-My-Pi histories. It finds Oh-My-Pi sessions under
`$PI_CODING_AGENT_DIR` or `~/.omp/agent`, and skips any that `omp gc` has compressed, so name those as a
coverage limit in the report rather than reporting the audit as covering every agent.

It writes one document per session plus an index, at `0600`, holding excerpts of private session text. Each
document carries metric values keyed by metric id, a declared-omission excerpt, and a `completeness` block.

Read two fields before judging a session.

`completeness.clean` matters because a thin session and a badly parsed one look identical in an excerpt, and
only this tells them apart. Judge a session whose `clean` is false only if you say so in the finding.

`extraction.degradation` says what the budget ladder cut to make the excerpt fit. `null` means nothing was cut.
Otherwise it names the window used and any cap applied to model or human text, in that order of severity: a
`user_cap` means a person's words were shortened, so weigh a correction you can only partly read accordingly.
`exceeded: true` means the anchors alone did not fit and the excerpt was emitted whole instead. That is the
session with the most errors and corrections, and the one worth reading closely.

### 2. Judge each session against both rubrics

Load [references/efficiency.md](references/efficiency.md) and
[references/code-quality.md](references/code-quality.md). Apply each to one session at a time, so the evidence
for the session under judgment is in context. A session is judged when both rubrics have a verdict and a reason
for it.

Both rubrics end by requiring a named cause. That clause is the point of the review: keep it even when the
verdict is positive, because a session that went well because a skill fired is evidence that skill earns its
place.

Judge a session by its outcome. A session that solved the problem without a skill is a good session: coverage
says which skills never fire, not that a session should have used one.

### 3. Ground every reason in the extraction

A reason must cite what the document actually contains: a metric id and its value, a `seq` from the excerpt,
or a quoted line. A reason that could have been written without reading the document is not evidence; it is the
model agreeing with itself.

Treat an absent signal as unknown, in both rubrics. The excerpt is selected, and its gap markers carry the `seq`
ranges it left out. A judgment that depends on what happened inside a gap, or on a diff the extraction does not
show, gets `insufficient_evidence`, and that session drops out of the counts for that rubric. "No error markers
appear" is not "the session succeeded", and `skill_observations` reports what was witnessed, never more.

### 4. Aggregate across sessions, then route

One bad session is an anecdote. Report a finding when the same cause appears in two or more sessions, as the
named cause and the count of sessions that showed it. Labels and counts are the whole result; a letter grade or
composite score would imply a comparability between runs that no two samples or judges share.

Report each harness separately. Claude records an explicit error flag and a typed single-operand read; Codex
infers errors from output text and batches reads, which costs it delivery attribution, so a lower number may be
the detector.

Before you compare coverage across harnesses, or call a silent skill a description defect, check what each client was
shown. Claude Code's `skillOverrides` setting can make a skill `name-only`. The skill then stays installed and can be
called by name, but the agent never sees its description, so it rarely loads by itself. The tool does not read that
setting. Look for it in the user's `settings.json`, and name it in the finding.

Then route each finding:

| Cause named by the rubric | Goes to |
| -- | -- |
| A skill's description did not match the request, or its content is wrong, thin, or misleading | `skill-writing` |
| Guidance for a moment nobody verbalizes | the user's own agent instructions, not a skill: a skill for such a moment does not activate |
| A missing check, lint rule, or hook | the gates of the repository the session worked in; a check that exists but is not wired in is the repair |
| Nothing exists that would have prevented it | a new skill, or an accepted cost stated as such |

Report the findings to the user in the conversation. For each one, give the cause, the number of sessions that showed
it, and where the repair belongs. If the user wants to keep the report, save it as
`.scratch/<YYYY-MM-DD>-session-audit-report.md`, and tell them that a cleanup of that folder can delete it.

If the user wants a repair of a skill here tracked, describe what the skill lacks in `TODO.md`, in general words and
without the session it came from.

Then delete the extraction folder, because it holds private session text. The audit ends at the report: each repair is
a separate change that the user has to agree to.
