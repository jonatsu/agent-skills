# Session Measurement Thresholds

Date: 2026-09-12, with a correction of 2027-01-02. Status: the two counting defects are fixed in the session tool,
[`sessions/`](../../sessions/README.md). The numbers come from 451 sessions, 362 of Claude Code and 89 of Codex. They
are old, but the mistakes behind them can come back.

Read this before you compare the skill use of two agents, or when a count looks too high.

## A gap between two agents can come from how they read files

Claude Code opens a skill with a tool call that names one file. Codex opens it with a shell command, and often prints
several files at once. Then nobody can tell which output belongs to which file, so the tool holds the delivery of each
file as unknown.

That rule is right, but it hits only one agent:

| Agent | Proven reads | Reads with unknown delivery |
| -- | -: | -: |
| Claude Code | 47 | 0 |
| Codex | 252 | 345 |

While the coverage counted only proven reads, it measured the shell habits of the agents and not their use of skills.
Codex stood at 47% of its sessions, and at 72% once the unknown reads counted too. Claude Code stayed at 45%.

So the tool keeps two thresholds. Coverage counts an attempt to read (`attempted_use`), because a count that is slightly
too high does little harm there. A check whether a skill reached a session that should not have it needs the strict one
(`credits_coverage`). A read that ended cleanly without output counts for neither.

**Correction, 2027-01-02:** the Codex numbers above are still too low. They miss reads that Codex had not recorded as
reads, skills that were renamed since, and skills loaded through an MCP server. Counting these moved the coverage from
36% to 72% on the 92 main Codex sessions of that day. Do not compare a Codex number from before that date with a later
one.

## A record of type `user` is not always a person

Both agents store text from the program as a `user` record. One slash command alone makes three of them, and
notifications and system reminders arrive in the same way. In 162 of the 362 Claude Code sessions, 648 such records
stood beside 4,016 real messages, so `turns.user` was about 14% too high. Excerpts suffered more, because they never
shorten what a person wrote: in four of twelve sessions that were read by hand, program text stood as the opening
request.

Expect another kind of such a record with a later version, and look into a new record type before you trust its name. A
filter has to keep two properties:

- **It compares the start of the text, not any part of it.** Somebody can ask about `<system-reminder>`, and a search
  inside the text would delete that question.
- **It sorts the record out before it counts as inspected.** Otherwise the record lands in two groups, and the totals no
  longer add up.

## A silent skill may never have been offered

Claude Code can show a skill by name only, through `skillOverrides` in its settings. The skill then counts as installed,
but it cannot match a request by its description. At the time, this held for 34 of about 59 skills. The session tool
does not read this setting, and does not warn about it.

So check the setting before you blame the description of a silent skill, and before you compare two agents. It did not
explain the whole gap, though. Counting only the 25 skills that Claude Code showed in full, 9% of its sessions used one,
against 61% for Codex. The five skills that Claude Code loaded most were all shown by name only, so a person had asked
for most of them by name.

Two limits remain. The two agents had done different work, in different repositories and weeks. And a change of the
setting shows only in new sessions, never in the recorded ones.
