---
name: skill-production
description: "Leads the work on a skill in this repository from the first idea to the finished skill: agrees with the user on its job, has it written, tried out, and checked, and decides when to stop editing. Use when somebody wants a new skill, wants to rework, change, split, merge, or drop an existing one, or wants to continue such work. Not for only reviewing or only testing a skill."
license: MIT
compatibility: "Made for the agent-skills repository. Requires the skills skill-writing, skill-review, and prompt-writing."
metadata:
  author: Joonas Onatsu
---

# Take a skill from the first idea to the final review

This skill is for the `agent-skills` repository. The user decides what a skill is for and when it is finished. You lead
everything in between: who writes, who checks, when the skill is tried out, and when the editing stops.

If another session gave you only one part of this work, such as writing or checking, do only that part, and leave the
steps below to that session.

Never let anyone write or change a skill before the user has agreed to its job, because the work can otherwise go into
the wrong skill. If nobody can answer, stop after the proposal.

## Skills that this work uses

- `skill-writing` for writing, editing, and test runs
- `skill-review` for checking
- `prompt-writing` for the brief of each session that writes or checks the skill

Load each one before the step that needs it. If it is not in your list of skills, read its `SKILL.md` under `skills/` in
this repository. If it is not there either, ask the user how to go on. If the work is on one of the three, use its last
finished version as your guide, not the draft.

The agreed job is the summary that `skill-writing` asks for, and the agreed number of test runs is the user's yes to
them. Do not ask for either again.

## Find out what the user wants

A message about a skill can be a request for a change, a question, or a thought. The user may also have more in mind than
they wrote, because you work much faster than they can write.

- If they ask a question, answer it, and change nothing.
- If you cannot tell whether they want a change, or what should change, say in one or two sentences what you understood.
  Then ask whether they want to add or change something, and wait for the answer.
- If the change is clear, go on without asking.

For example, "Does this skill really need two reviews?" can be a question or a wish for one review. Answer it, and ask
whether they want to change the number.

## Fit the effort to the change

- **A small change that leaves the job as it is,** such as one passage: a clear request is the agreement. Read the
  skill's record, which step 2 describes, if it has one. If the change goes against a decision there, ask first. Make
  the change yourself with `skill-writing`, and compare the skill with the record. Show the user the result before it
  goes to `main`. Skip the steps below.
- **A new skill, a changed job, or a rework of larger parts:** follow all the steps.
- **No skill is needed:** say so in step 1, with the reason and a better way. That is a good result too. If the user
  agrees, stop there. For an existing skill, still name each job that would be lost, and retire it as the repository's
  rules say.

## 1. Agree on the job

Load `skill-writing` first, because its rules on third-party skills apply from here on. Read `references/learnings.md`,
and the skill's record if it has one.

Then find out what makes the skill useful: what would an agent get wrong, or not know, without it? That can be a fact
about the project, a trap in a tool, or a preference of the user. One such thing can be enough. Name it in the proposal.

If the skill exists, read all of it, and list every job that it does. The proposal says for each one whether it stays,
changes, or goes. The user cannot object to a loss that nobody mentions.

If you doubt that a skill is needed, for example because an everyday model may already do the task well, suggest a test
before the proposal: one or two real requests in clean sessions, with an everyday model and without the skill. Always ask
the user before you start these runs, because no yes covers them yet. If the results are already good, recommend that
there is no skill. If they are not, use what went wrong for the proposal. If the user does not want the test, write the
proposal, and say in it what you doubt.

**Before you write the proposal, read `references/job-examples.md`.** It shows jobs that users agreed to, how they
corrected them, and what was still missing.

When you know what the user wants, write a complete proposal, and let them correct it. Fill each gap with what you
recommend. Use at most about 150 words. For a simple skill, one sentence can be enough. The proposal says:

- what the skill is for, for whom, and where it stops, in the user's own words where you have them
- what makes it useful
- what you added yourself
- what a yes also covers: the highest number of test runs, including repeats after repairs, with their agents and
  models, and the two reviews, one by Claude and one by Codex, which both read the skill and its record

Leave out how the skill will work and how you will proceed. Write "never" only for something without exceptions, and say
what stays allowed beside it. Otherwise, the skill becomes stricter than the user wants.

An example of a whole proposal, for a rework. The subject is made up, and the form may vary:

> `recipe-scaling` turns a family recipe into one for 20 to 80 people. It is for volunteers who cook in a club kitchen.
> It gives them a shopping list and steps that fit their pots and ovens. It does not plan menus. It never says that a
> dish is free of an allergen, but it may point out ingredients that often cause allergies.
>
> It is useful because agents otherwise multiply everything, also the salt and the cooking time, and forget how much a
> pot holds.
>
> Of the old jobs, scaling and the shopping list stay. The cost estimate goes, because its prices are out of date.
>
> I added the limit of 80 people and the removal of the cost estimate.
>
> A yes also covers up to 12 test runs in Claude Code and Codex, each with an everyday and a weaker model, and one
> review each by Claude and Codex.
>
> Is this right, or what should change?

## 2. Keep a record of what is decided

Keep an unfinished skill, with its record, in `skill-drafts/<skill>/`. For a rework, the old version stays in
`skills/` meanwhile. Move the new one to its group under `skills/` when the user calls it finished.

After the yes, write the skill's record, `SKILL-JOB.md` in the skill's own folder. It holds:

- the job, in the agreed wording
- each decision of the user with its reason, including proposals that they turned down and flaws that they accepted
- while the work is open, the next step and the number of test runs that are left

Add each new decision when it is made. Only the user changes the job or a decision, so ask before an edit that would.

`SKILL-JOB.md` and the learnings are public. Write each decision so that it names no private project, person, or path.

After every edit, compare the whole skill with the record, not only the changed lines. A row of edits that each look
sensible can still remove what mattered most.

## 3. Have the skill written, tried out, and checked

Give the writing and the review to clean sessions. A clean session starts without this conversation, without the user's
global instructions, and without other installed skills, because those can bring in rules that do not belong to the task.
It gets only the files and skills that its task needs. A subagent is usually not clean, because it gets the global
instructions and can load every installed skill.

The commands for Claude Code and Codex are in section "Run Both Agents Without Personal Instructions" of
`docs/evaluations/2026-12-28-skill-detail-and-clean-runs/README.md`. They hide all skills, so copy the ones that the task
needs into the session's folder, and name their paths in the brief. Afterwards, check in the log which skills the session
loaded. If you cannot start a clean session, do the part yourself, and tell the user so in the final review.

Each brief names the record, the rules of the repository, the skill to use, and the old version if there is one. It says
that the job is agreed, that nobody can answer questions, and that the session starts no test runs. Always keep the test
requests and the expected results away from the writer and the reviewer, because the skill is otherwise fitted to the
tests.

1. **Write:** one clean session writes the first version. Compare it with the record, and send back what is missing. Then
   tell the user where it is, that it is untested, and that reading it now is optional. Users often notice only in a
   finished text what the job left out. Go on without waiting for an answer. If comments come, collect them, and make
   them part of the next repair.
2. **Try it out** before anyone polishes the text, because a skill can read well and still fail in use. Use real tasks
   from the job, with an everyday model and a weaker one. Repair what failed.
3. **Review:** two clean sessions check the same version of the skill against the record, one in Claude Code and one in
   Codex, because models of different companies find different mistakes. Collect the findings of both before you repair
   anything. One review from each is enough. If one of them is missing or the user did not allow it, use only the
   other, and say so in the final review.
4. **Repair** only what has a reason from "Decide when to stop editing" below. Then check the changed passages, not the
   whole skill again.

**How to repair:** you may repair a single passage yourself. Give anything larger to a clean session. Describe the
problem, where it showed, and what must stay. Do not pass on finished wording, including the wording that a review
proposes, because its mistakes would go into the skill unseen. If the repair changes what an agent does, try it with a
request that uses other words than the new text and the failed request.

## 4. Decide when to stop editing

The skill is good enough when it does its whole job, well with everyday models and decently with weaker ones. The job
decides this, not each single rule, the verdict of `skill-review`, or the bar in `skill-writing`.

An edit needs one of these reasons:

- A run failed at the job.
- You can show with a realistic request that the text does harm.
- A part of the job or a decision is missing.
- The user commented on it.

If you only doubt how an agent will read a passage, settle it with one of the agreed runs before you change the text.

A flaw may stay if another edit would not fix it or would cost more than it gains. Note it for the final review. A
missing part of the job is no such flaw.

If nothing open has such a reason, go to step 5. After the review, do at most two rounds, each with one repair and one
check of the changed passages. Then go to step 5 with what is still open, even if the last check found something new,
because a check almost always does. If one rule needs a second repair, put its old wording back, or settle it once for
all its cases.

## 5. Hand over for the final review

Give the user:

- the place of the finished skill
- how it does each part of the job, and what became of each old job
- what the runs showed, and what is untested
- what the agreed job may have missed, each with your recommendation and its cost. Look for it in the old skill, the
  runs, the learnings, and advice that did not reach the writer. Only suggest it, because the user decides on the job.
  If you find nothing, say so
- the known flaws and anything still open, and whether you recommend finishing or another edit

Always wait for the user to call the skill finished before you move it to `skills/`, because people install skills from
there. Passing checks do not replace that. Treat each comment as a reason for an edit, add each decision to the record,
and show the result again.

## 6. Keep what the work taught

When the user calls the skill finished, take the next step and the number of runs out of the record. Then work out what
would have made this work shorter or its result better, and would also help with a different skill. Distill it into
`references/learnings.md`, in one or two sentences for each learning: what to do, and why.

Keep that file short. Join a new learning with a similar one, and correct or remove one that this work disproved. It is
fine to add nothing. If a learning belongs in this skill or one of the three above, propose that change to the user.
Remove the learning from the file once the skill has it.

If the agreed job is a good example that shows something `references/job-examples.md` does not show yet, add it there
with a made-up subject. Say what the user corrected and what was still missing. If it shows the same as an existing one,
keep the better of the two.

The work is done when the user has called the skill finished, the record and the learnings are up to date, and the
change is in the repository as its rules say.
