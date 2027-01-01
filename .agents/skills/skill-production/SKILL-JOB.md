# The job of `skill-production`

## Agreed job

Write a skill that helps an agent take a skill in this repository from the first idea to a finished one, so that the
user only has to agree on the job and do the final review.

- The job of a skill says what it is for, for whom, and where it stops. Nobody writes the skill before the user agrees
  to it.
- The job and the user's decisions are written down, and each later edit is held against them.
- Good enough is judged by what the skill is for, not by each of its rules. The skill does its whole job, well with
  everyday models and decently with weaker ones. Flaws may remain if they are known, and if another edit would not fix
  them or would cost more than it gains.
- It covers new skills and reworks of old ones. The effort fits the size of the change, and "we don't need this skill"
  is a good result too. No job of an old skill disappears without the user knowing.
- The user decides what the skill is for and when it is finished. The agent leads the work: who writes, who checks, when
  the skill is tried out, and when to stop editing.
- What the work teaches about making skills is distilled down into learnings for the next one, in the spirit of
  continuous self-improvement.

It does not explain how to write, review, or test a skill, because other skills do that.

## Decisions

- It is a skill for this repository only, in `.agents/skills/`. It may rely on the repository's files.
- If it is unclear what I want to change, or whether I want a change at all, the agent asks. Agents work faster than I
  can write, so my message may not say everything.
- The proposal names what makes a skill useful. "Worth writing" alone plays that down.
- One review by Claude and one by Codex, because they find different mistakes. Further rounds always found something new,
  often a flaw of the last repair.
- Writing and reviews happen in clean sessions, also without my global instructions and other installed skills. This way
  of working has given good results, so it stays.
- The collection of job examples grows with good new ones.
- The record of a skill is `SKILL-JOB.md` in its own folder, so that it moves along with the skill. `JOB.md` alone was
  confusing.
- Unfinished skills are in `skill-drafts/`, not under `skills/`. A rework has the same name as the old version, and tools
  that install everything under `skills/` would pick up a draft.
- A session that only reviews gets read-only access. Full access needs my yes.

### Small changes

They skip the full process. In each case, the record is updated if the skill has one.

- If I give the exact text, such as "change five days to seven", the agent makes the change and shows it, without waiting.
- If the agent chooses the wording, it shows the text and waits for my yes.
- A small addition to the job gets one sentence about the new job, my yes, the edit, and a test run if I agree to one.
- Instructions about the same behavior stand together, under a heading that says what to do. This made a long text with
  instructions much easier for me to read. Nobody has tested whether agents follow grouped rules better.
