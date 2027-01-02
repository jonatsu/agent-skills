# Findings

Each dated note records what an investigation found, with the evidence behind rules that now live in a skill,
`AGENTS.md`, or a tool. Open the note whose symptom matches what you see. Every rule stands without it; the notes hold
the examples, measurements, and sources.

| Symptom | Read |
| -- | -- |
| Agent-written documentation narrates repairs, lists what was checked, pins material with values that change on regeneration, or argues for itself | [Documentation flaw patterns](2026-10-11-documentation-flaw-patterns.md) |
| The skill use of two agents differs a lot, a count of the session tool looks too high, or a skill seems never to load | [Session measurement thresholds](2026-09-12-session-measurement-thresholds.md) |
| An unattended run stalls on a prompt or a question, a goal judge keeps rejecting a run that can only wait, or a run claims completion too early | [Autopilot runs in past transcripts](2026-11-19-autopilot-transcripts.md) |
| `mdwrap.py` splits a code span, joins a fence or table into prose, fights mdformat, or skips a file silently | [mdwrap defects](2026-11-20-mdwrap-defects.md) |
