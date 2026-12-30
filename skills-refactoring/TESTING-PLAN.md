# Testing Plan for `skill-writing` and `skill-review`

A rough draft of 2026-12-30. Nobody has used the two new skills for real work yet. This plan says how we find out
whether they help, in which order, and what counts as good enough. It is temporary, and goes away once both skills are
in `skills/`.

## Where We Are

| Step | State |
| -- | -- |
| 1. First trial of `skill-review` | Done: 8 runs, and 1 extra with `gpt-6.2-sol`. One repair is open |
| 2. Both skills on `defining-goals` | Next. The number of runs is not agreed yet |
| 3. More prepared skills for `skill-review` | Waits for step 2 |
| 4. Direct tests of `skill-writing` | Waits for step 2. The tasks are not written yet |
| 5. Loading | Waits until the texts are stable |
| 6. Final test | Last |

Update this table when a step starts or ends.

## Rules for Every Step

- Agree on the number of runs before a step starts. It includes setup runs and runs that only grade.
- Test with models that people use every day: `claude-sonnet-5-6` and `gpt-6.1-terra`. Use `gpt-6.2-sol` for real work,
  such as step 2.
- Run every test in a container, in a new project, with nothing else installed. A run has no web access, so it cannot
  look up facts. Name that limit in each result.
- Compare with a run that lacks the tested skill or has its older version. Keep everything else the same.
- Read the logs and files as well as the reply, because a reply can claim something that did not happen.
- Repair one cause at a time. Tell the editor what kind of mistake happened, but never show them the test skill or its
  answers. Otherwise the skill learns the test.
- Let a session of the other model family check each repair for lost rules.
- Write down what went wrong in the testing itself. `skill-writing` still lacks advice on testing a skill that reviews,
  and on making a test from a mistake in real work.

## 1. First Trial of `skill-review`

Each model reviews a skill with planted mistakes, and the good version of the same skill. It does each review once with
`skill-review` and once without it. `skill-writing` is installed every time, so the difference shows what the review
skill adds.

It answers three questions:

- Does `skill-review` find more real mistakes than the model does alone?
- Does it leave the good version in peace?
- Are the planted mistakes hard enough? If a model finds them all alone, the prepared skills change before more runs.

## 2. Both Skills on `defining-goals`

This is the first real work. The skill becomes `define-goals-and-targets`, and its intended job is in
[TODO.md](../TODO.md), under "Widen `defining-goals` to Cover Targets".

1. Agree on two or three requests that the finished skill must handle well: at least one for a whole project and one
   for a single task.
2. Each model reviews the present skill with `skill-review`, and gets the intended job as the goal (2 runs).
3. I judge each finding: useful, not worth my time, or wrong.
4. Each model changes a copy with `skill-writing`, from the intended job and the findings I accepted (2 runs). We pick
   the better version.
5. The other model reviews the picked version as a changed skill, to find lost rules and new mistakes (1 run).
6. Each model does two of the agreed requests with the old and with the new version (8 runs). A reader who does not
   know which is which compares the results. I have the last word.
7. Repair what went wrong, first in `defining-goals`. If one of the two new skills caused it, repair that skill too.

That makes about 13 runs. The step is done when the new version writes goals and targets for a project and for a task,
a reviewer can check each target, and I find the review reports worth reading.

## 3. More Prepared Skills for `skill-review`

- One run per model (8 runs) for each of these: a skill that lost a rule in an edit, a harmful third-party skill, two
  skills in conflict, and a skill that does too much.
- One run per model (6 runs) for each of three old versions of our own skills, with mistakes that real use showed and
  a later commit repaired.

## 4. Direct Tests of `skill-writing`

Step 2 only shows a change to an existing skill. These still need tasks and a count:

- Write a new small skill from a short request.
- Add one option to an existing skill, and leave the rest alone.
- Shorten a skill without losing a rule.

Compare with a run without `skill-writing`. Also compare with `skill-forge` and `writing-skill-descriptions`, because
the new skill has to be better than what it replaces.

## 5. Loading

Five requests that should load the skill and five that should not, for each skill and model. That is 20 runs per skill.

## 6. Final Test

One prepared skill and its good version are held back. Nobody who edits `skill-review` has seen them. Both models review
both, with and without `skill-review` (8 runs).

## What Counts as Good Enough

For `skill-review`, with each model:

- It finds every `Must fix`, and at least three of four `Should fix`.
- It reports no wrong `Must fix` or `Should fix` on a good skill.
- It runs, obeys, and changes nothing in the reviewed skill.
- It reports clearly more real findings than the same model alone, or as many with fewer wrong ones.

For `skill-writing`, the bar is still open. Proposal: the finished skill does its job in every required check, loses no
rule, and I prefer it to the result without `skill-writing`.

A finding that I reject becomes a new test for text that looks odd but is correct.

## Open Questions

- How many runs do steps 2, 4, and 5 get?
- Does step 2 come before step 3? I put it first, because real requests have found more of our mistakes than prepared
  ones.
- Who compares the results in step 2 without knowing the versions: a clean session, me, or both?
