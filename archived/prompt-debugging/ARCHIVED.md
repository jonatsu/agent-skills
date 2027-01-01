# prompt-debugging — archived 2027-01-01

Archived at the user's direction because it saw no use. In the recorded sessions since 2026-11-17, no session of Claude
Code, Codex, or Oh My Pi loaded it.

## What it was

It found out from recorded runs why a prompt kept failing, and repaired the prompt with one hypothesis at a time. It was
renamed from `prompt-optimizer` on 2026-09-28. A static review called it `Ready`, and its seven evaluation cases were
never run.

## Where it was deployed

- Group: `skills/agents/`, last at commit `ef98687` of `main`
- Claude Code listed it by name only.

## What covers the work now

No skill has this job. `prompt-writing` improves a prompt before it is sent again, but does not study recorded runs.

## Reviving it

Move the folder back to `skills/agents/prompt-debugging` on `main`. `SKILL.md` is byte-identical to the last deployed
version. Run the evaluation cases before it is deployed again.
