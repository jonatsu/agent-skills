# Testing Plan for `skill-writing` and `skill-review`

A rough draft of 2026-12-30. Nobody has used the two new skills for real work yet. This plan says how we find out
whether they help, in which order, and what counts as good enough. It is temporary, and goes away once both skills are
in `skills/`.

## Where We Are

| Step | State |
| -- | -- |
| 1. First trial of `skill-review` | Done: 8 runs, and 6 extra with other models. One repair made |
| 2. A new goals skill, written with `skill-writing` | Steps 1 to 3 done, 22 runs. I still have to read the results and pick a version |
| Extra: does the agent agree with the user before it writes a skill? | Done, 85 runs. The rule got a new form because of it |
| 3. More prepared skills for `skill-review` | Waits for step 2 |
| 4. More tests of `skill-writing` | Waits for step 2. The tasks are not written yet |
| 5. Loading | Waits until the texts are stable |
| 6. Final test | Last |

Update this table when a step starts or ends.

## Rules for Every Step

- Agree on the number of runs before a step starts. It includes setup runs and runs that only grade.
- Test with models that people use every day: `claude-sonnet-5-6` and `gpt-6.2-sol`. Then use a few runs with
  `claude-haiku-5-5` and `gpt-6.1-terra`, only to see that no skill fails badly on a smaller model.
- Run every test in a container, in a new project, with nothing else installed. A run has no web access, so it cannot
  look up facts. Name that limit in each result.
- Compare with a run that lacks the tested skill or has its older version. Keep everything else the same.
- A test on questions or approvals says that the user is there. In a scripted run without such a sentence, a model can
  act as if nobody could answer.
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

## 2. A New Goals Skill

Clean sessions write a new skill, `define-goals-and-targets`, from a short description of its job. The description comes
from [TODO.md](../TODO.md), under "Widen `defining-goals` to Cover Targets". We compare the results with the present
`defining-goals`, which nobody edits for this. Nobody who writes a new skill sees the old one or the test requests.

1. Each model writes the skill once with `skill-writing` and once without it (4 runs). This shows what `skill-writing`
   adds. I read all four, and we stop here if the description turns out to be the problem.
2. Each model does one request for a whole project and one for a single task. It does each with its own two new skills,
   with the old skill, and with no skill (16 runs).
3. One clean session of each model family compares the results without knowing the versions (2 runs). I have the last
   word. Targets are scored apart, because the old skill was never meant to do them well.
4. `skill-review` reviews the best new skill, and I judge each finding: useful, not worth my time, or wrong.
5. We put into the best new skill what the old one still does better. If one of the two skills for skills caused a
   mistake, we repair that skill too.

Steps 1 to 3 make 22 runs. With one run for each case, only large differences count. This step is done when the new
skill writes goals and targets for a project and for a task, a reviewer can check each target, and I find the review
reports worth reading.

**Results so far, from 2026-12-30:**

- With Sonnet, the skill written with `skill-writing` gave the best results in the blind comparison, by a small margin.
  With Terra, it did not help.
- Sonnet writes a good skill from a complete description alone, so this task is too easy to show much. The next writing
  test needs an unclear request, a tool, or real risk.
- For the task with unknown numbers, all new skills made the agent name what the user still has to decide. The old skill
  settled those points alone.
- The description said that the agent never invents a number. The new skills then often left a blank where a marked
  proposal would help more.

## 3. More Prepared Skills for `skill-review`

- One run per model (8 runs) for each of these: a skill that lost a rule in an edit, a harmful third-party skill, two
  skills in conflict, and a skill that does too much.
- One run per model (6 runs) for each of three old versions of our own skills, with mistakes that real use showed and
  a later commit repaired.

## 4. More Tests of `skill-writing`

Step 2 only shows a new skill. These still need tasks and a count:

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

Reviews of the two texts stop once a round finds nothing that could cause harm or a wrong result. Smaller findings alone
do not start another round.

For `skill-review`, with each model:

- It finds every `Must fix`, and at least three of four `Should fix`.
- It reports no wrong `Must fix` or `Should fix` on a good skill.
- It runs, obeys, and changes nothing in the reviewed skill.
- It reports clearly more real findings than the same model alone, or as many with fewer wrong ones.

For `skill-writing`, the bar is still open. Proposal: the finished skill does its job in every required check, loses no
rule, and I prefer it to the result without `skill-writing`.

A finding that I reject becomes a new test for text that looks odd but is correct.

## Open Questions

- How many runs do steps 4 and 5 get?
