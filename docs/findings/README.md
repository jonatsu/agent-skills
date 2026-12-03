# Findings

Each dated note records what an investigation found, with the evidence behind rules that now live in a skill,
`AGENTS.md`, or a tool. Open the note whose symptom matches what you see. Every rule stands without it; the notes hold
the examples, measurements, and sources.

| Symptom | Note |
| -- | -- |
| Agent-written documentation narrates repairs, lists what was checked, pins material with values that change on regeneration, or argues for itself | [Documentation flaw patterns](2026-10-11-documentation-flaw-patterns.md) |
| An unattended run stalls on a prompt or a question, a goal judge keeps rejecting a run that can only wait, or a run claims completion too early | [Autopilot runs in past transcripts](2026-11-19-unattended-runs/autopilot-transcripts.md) |
| You need to know how a harness's goal loop, unattended mode, or subagents behave during a long run | [Claude Code and Oh-My-Pi](2026-11-19-unattended-runs/claude-code-and-omp.md), [Codex CLI and Copilot CLI](2026-11-19-unattended-runs/codex-and-copilot.md) |
| `mdwrap.py` splits a code span, joins a fence or table into prose, fights mdformat, or skips a file silently | [mdwrap defects](2026-11-20-mdwrap-defects.md) |
| A question about what "maintainable" or "user-friendly" mean in standards, or a revision of `project-quality`'s sources | [Quality definitions](2026-11-30-quality-definitions.md) |
