# AGENTS.md: docs

Work inside `docs/`: dated records, findings, and the skill conventions.

## Dated Records

- Put each record by what it holds: model runs of our skills in `evaluations/`, an assessment of this repository or
  its skills without model runs in `reviews/`, and what outside sources say in `research/`. Name it
  `YYYY-MM-DD-<subject>.md`, or `YYYY-MM-DD-<subject>/` with its own `README.md` index when it spans several files,
  and list it in that folder's `README.md`.
- Write one only for a proper evaluation, review, or research that answers a decision question, such as whether a
  tool could replace one we use and what we would gain. A quick check of one tool or repository gets one line under
  "Declined Sources" in `research/README.md` instead, with its URL, commit, read date, and reason. A tool that a
  skill would run, tested and rejected, goes in that skill's `README.md` instead, so the record travels with the skill.
- A record stays while a skill, `TODO.md`, an instruction file, or another kept document cites it, or while a pending
  decision will need it and redoing it would cost real work. Once its decision is settled, move its lasting facts to
  their owner (the skill, its `ATTRIBUTIONS.md`, `TODO.md`, or `skill-conventions.md`) and delete it; Git keeps it.

## Findings

- Add each new finding note to the symptom table in `findings/README.md`, so an agent that meets the symptom finds
  the note.
