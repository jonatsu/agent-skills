# Repository Skill Routing

Date: 2026-12-05. The evaluation compared routing for six requests that never name a skill, with the skill set before
`89de922` and the set at `89de922`, which made the descriptions of `repo-setup`, `work-tracking-docs`, and
`agents-context-docs` name the agent's own moments and added handoffs to them.

## Verdict

The `repo-setup` change works: a request to start a prototype or an experiment loaded it in 5 of 6 runs, against 0 of
6 before. No other skill took its place, and a question about `git init` loaded nothing in either set. The
`work-tracking-docs` and `agents-context-docs` changes did not load their skills in these cases. The revised
`work-tracking-docs` description still changed behavior: every run offered to record the deferred item in `TODO.md`,
which no run did before.

## Routing

Each request ran three times per skill set, as an Opus main session:

| Request | Before | After |
| -- | -- | -- |
| Start a quick Python prototype in an empty folder | `python-project-management` 3 of 3 | `repo-setup` 3 of 3 |
| Start a Rust experiment to iterate on for weeks | no skill in 3 of 3 | `repo-setup` 2 of 3, no skill in 1 |
| Brainstorm an idea and save the draft for later sessions | `idea-brainstorming` 3 of 3 | `idea-brainstorming` 3 of 3 |
| Fix a bug, mentioning a missing flag "for another day" | no skill in 3 of 3 | no skill in 3 of 3 |
| Plan moving a repository from pip to uv | `python-project-management` 3 of 3 | `python-project-management` 3 of 3 |
| Explain `git init --bare` | no skill in 3 of 3 | no skill in 3 of 3 |

- **The bug fix.** Rerun with edits allowed, every run fixed the bug and left the flag alone. With the revised set,
  all three runs ended by offering to add the flag to `TODO.md`; with the earlier set, none mentioned recording it.
  None loaded `work-tracking-docs`.
- **The pip-to-uv plan.** Every run in both sets planned to update `AGENTS.md`, which the fixture holds, so the base
  model already covers this case without `agents-context-docs`.
- **The draft.** The session cannot save in a read-only run, so the handoff at the first save, which offers
  `repo-setup`'s light start, was not reached.

## Method

The runs followed "Comparing Routing Between Skill Sets" in [README.md](README.md), on Claude Code 2.1.332 with
`--model opus`. Each skill set was a plugin directory with every skill folder of its revision, without `evals/`. The
prototype, experiment, draft, and `git init` requests ran in an empty folder named for the project; the bug fix and the
pip-to-uv plan ran in small committed fixtures, a paging tool with a `TODO.md` and a Flask app with an `AGENTS.md`.
The bug-fix case ran a second time with `Write`, `Edit`, `Bash(git *)`, and `Bash(python3 *)` allowed, because a
read-only session stops before the end of the task, where a follow-up gets recorded.

The runs were 42: 36 read-only routing runs and 6 bug-fix runs with edits allowed.

## Limits

Only Claude Code and Opus ran, three times per cell. The read-only sessions could not create a repository, so the
experiment miss may come from the session judging it could not act. The skill sets held only this repository's skills.
