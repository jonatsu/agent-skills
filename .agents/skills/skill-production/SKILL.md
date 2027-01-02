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

- **Work that is already open,** such as "Go on with the draft from yesterday": find the draft in `skill-drafts/`, and
  read it with its record. If it is not there, look for a record with a section "Open work" in `skills/` and
  `.agents/skills/`. That section, which step 2 describes, says what is done and what comes next. Go on with the next
  step, and repeat nothing that is done. If more than one draft fits the request, ask which one the user means. If the
  record has no such section, ask what is already done before you start a run or a review.
- **A small change,** such as one passage, or an addition to the job that fits in one sentence and leaves every old job
  as it is: follow "How to make a small change" below, and skip the numbered steps.
- **A new skill, a merge, a split, any other changed job, or a rework of larger parts:** follow all the steps.
- **No skill is needed:** say so in step 1, with the reason and a better way. That is a good result too. If the user
  agrees, stop there. For an existing skill, still name each job that would be lost, and retire it as the repository's
  rules say.

### How to make a small change

Read the skill's record, which step 2 describes, if it has one. If the change goes against a decision there, ask first.
Then take the first case that fits:

- **The user gave the exact text,** such as "Change 'five days' to 'seven days'": the request is the agreement. Make the
  change and show it, without waiting for an answer.
- **The change adds to the job:** say in one sentence what the new job is, and offer a test run. Wait for the user's yes
  to the job before you edit. Start the run only if they agree to it too. Then show the result.
- **You choose the wording:** show the user the new text, and wait for their yes before you put it into the skill.

Make the change yourself with `skill-writing`, and compare the skill with the record. Then add to the record what the
user decided. If the skill has no record, compare it with its old version instead, and do not start a record.

If a draft in `skill-drafts/` will replace this skill, alone or as part of a merge, make the same change in the draft
and its record. Otherwise, the change is lost when the draft replaces the skill. If the change does not fit the draft,
ask the user.

## 1. Agree on the job

Load `skill-writing` first, because its rules on third-party skills apply from here on. Read `references/learnings.md`,
and the skill's record if it has one.

Then find out what makes the skill useful: what would an agent get wrong, or not know, without it? That can be a fact
about the project, a trap in a tool, or a preference of the user. One such thing can be enough. Name it in the proposal.

If the skill exists, read all of it, and list every job that it does. The proposal says for each one whether it stays,
changes, or goes. The user cannot object to a loss that nobody mentions. Also list each preference that the old skill
states, such as a favorite library, and ask in the proposal whether it is still the user's. An old text does not prove
that, and the user may otherwise notice it only in the finished skill. For a merge, do this for each of the skills.

**For a merge, a split, or a new name of an existing skill,** read `references/renaming-and-merging.md` of
`skill-writing`, and do its steps 1 to 3 before the proposal. Put the questions from its step 3 into the proposal. Do
these steps and the later switch yourself, because a clean session sees only a few files.

If you doubt that a skill is needed, for example because an everyday model may already do the task well, suggest a test
before the proposal: one or two real requests in clean sessions, with an everyday model and without the skill. Always ask
the user before you start these runs, because no yes covers them yet. If the results are already good, recommend that
there is no skill. If they are not, use what went wrong for the proposal. If the user does not want the test, write the
proposal, and say in it what you doubt.

**Before you write the proposal, read `references/job-examples.md`.** It shows jobs that users agreed to, how they
corrected them, and what was still missing.

When you know what the user wants, write a complete proposal, and let them correct it. Fill each gap with what you
recommend. Use at most about 150 words, not counting the old jobs. Always name every old job, however long the list
gets, because a shortened list hides a loss. For a simple skill, one sentence can be enough. The proposal says:

- for a new skill, the name that you recommend, with the other good ones beside it. Choose them as section "Write the
  name and description" of `skill-writing` says. The user decides
- what the skill is for, for whom, and where it stops, in the user's own words where you have them
- for a merge, a split, or a new name, what becomes of each skill: which name stays, what happens to the folder of a
  skill that disappears, and which skill the places that name it will name instead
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

Keep an unfinished skill, with its record, in `skill-drafts/<skill>/`. For a rework, a merge, or a split, each old
version stays in its place meanwhile. When the user calls the new one finished, move it to `.agents/skills/` if it is
for this repository only, and otherwise to its group under `skills/`.

After the yes, write the skill's record, `SKILL-JOB.md` in the skill's own folder. If an old version has a record, start
from its decisions, because they still hold unless the user changed them. The record holds:

- the job, in the agreed wording
- each decision of the user with its reason, including proposals that they turned down and flaws that they accepted
- while the work is open, a section "Open work", from which a new session can go on without this conversation:
  - the next step, and which steps are done
  - the number of test runs that are left, the agents and models that the user agreed to, and the reviews that they
    allowed
  - the request of each run and what it showed, what each review found, and what became of each finding
  - each comment of the user, and whether the skill takes it into account yet
  - the number of repair rounds that are used
  - for a merge, a split, or a new name, each place that has to change in the switch, and how

Add each new decision when it is made. Only the user changes the job or a decision, so ask before an edit that would.

Update "Open work" before you start a run or a review, and as soon as anything in it changes. The session can end at any
time, and the next one would otherwise pay for the same work again.

`SKILL-JOB.md` and the learnings are public. Write everything in them so that it names no private project, person, or
path.

After every edit, compare the whole skill with the record, not only the changed lines. A row of edits that each look
sensible can still remove what mattered most.

## 3. Have the skill written, tried out, and checked

Give the writing and the review to clean sessions. A clean session starts without this conversation, without the user's
global instructions, and without other installed skills, because those can bring in rules that do not belong to the task.
It gets only the files and skills that its task needs. A subagent is usually not clean, because it gets the global
instructions and can load every installed skill.

**Before you start a clean session, read and follow `references/clean-sessions.md`.** It has the commands for Claude
Code and Codex. They hide all skills, so copy the ones that the task needs into the session's folder, and name their
paths in the brief. Afterwards, check in the log which skills the session loaded.

Give a session that only reviews read-only access. Never give a session full access without the user's yes, because it
could then change anything on the computer.

If you cannot start a clean session for writing or for a repair, do that part yourself, and tell the user so in the
final review. For a review, do what point 3 below says.

Each brief names the record, the rules of the repository, the skill to use, and each old version if there is one. It
says that the job is agreed, that nobody can answer questions, and that the session starts no test runs. For a merge, a
split, or a new name, it also says that the session writes only the new skill, and that you make the switch.

Always keep the test requests and the expected results away from the writer and the reviewer, because the skill is
otherwise fitted to the tests. So give them a copy of the record without its section "Open work", which also holds the
findings of the other review.

1. **Write:** one clean session writes the first version. Compare it with the record, and send back what is missing. Then
   tell the user where it is, that it is untested, and that reading it now is optional. Users often notice only in a
   finished text what the job left out. Go on without waiting for an answer. If comments come, collect them, and make
   them part of the next repair.
2. **Try it out** before anyone polishes the text, because a skill can read well and still fail in use. Use real tasks
   from the job, with an everyday model and a weaker one. Repair what failed.
3. **Review:** two clean sessions check the same version of the skill against the record, one in Claude Code and one in
   Codex, because models of different companies find different mistakes. Collect the findings of both before you repair
   anything. One review from each is enough. If one of them is missing or the user did not allow it, use only the
   other, and say so in the final review. If both are missing, check the skill yourself with `skill-review`, and say
   that too. Your own check never counts as one of the two reviews, because you know things that the skill does not say.
4. **Repair** only what has a reason from "Decide when to stop editing" below. Then check the changed passages, not the
   whole skill again.

**How to repair:** you may repair a single passage yourself. Give anything larger to a clean session. Describe the
problem, where it showed, and what must stay. Do not pass on finished wording, including the wording that a review
proposes, because its mistakes would go into the skill unseen. If the repair changes what an agent does, try it with a
request that uses other words than the new text and the failed request.

**Group the instructions by the behavior that they ask for,** not by topic or by when they were added. After a few
repairs, rules about the same behavior often stand far apart, and the user can hardly see what the skill does. Put
them together under a heading that says what to do, and order the groups by the course of the task. Ask for this in
the brief of the writer. Check it again after the last repair, and compare rule by rule afterwards, because a move can
lose one.

## 4. Decide when to stop editing

The skill is good enough when it does its whole job, well with everyday models and decently with weaker ones. The job
decides this, not each single rule, the verdict of `skill-review`, or the bar in `skill-writing`.

An edit needs one of these reasons:

- A run failed at the job.
- You can show with a realistic request that the text does harm.
- A part of the job or a decision is missing.
- The user commented on it.
- A validator or a command of the skill fails in the checks of step 5.

If you only doubt how an agent will read a passage, settle it with one of the agreed runs before you change the text.

A flaw may stay if another edit would not fix it or would cost more than it gains. Note it for the final review. A
missing part of the job is no such flaw.

If nothing open has such a reason, go to step 5. After the review, do at most two rounds, each with one repair and one
check of the changed passages. Then go to step 5 with what is still open, even if the last check found something new,
because a check almost always does. If one rule needs a second repair, put its old wording back, or settle it once for
all its cases. Never put back a wording that failed at the agreed job, because it would fail again. What still fails
after the two rounds goes to the user as open.

## 5. Hand over for the final review

After the last edit, and before the user gets the skill, do these three checks yourself. A clean session without a shell
cannot do the last two, and the repository's checks skip `skill-drafts/`.

- Read the skill once only for its words, as an agent that has never seen this work. Ask these questions about each term,
  and if one has no clear answer in the text, use plain words, or add an example where the term first stands:
  - **Of what, or to what?** "A check at the entry": the entry to what? "Keep files at the edges": the edges of what?
  - **For whom?** "A public name": public to whom?
  - **Which one, or what kind?** "A condition on a kind": a kind of what?
  - **What would I do now?** "Give the rule one home" is a picture. "Put the rule in one place" is an action.
  - **Does this mean my project too?** "Business rules" sounds as if a driver or a small script had none.
  - **Is this the same thing as before?** "Border" here and "boundary" there can look like two things.
- Run `just skill-check <skill-dir>`, which also works on a draft.
- Try each command of the skill that has not run yet, as step 4 of section "Check the skill draft" of `skill-writing`
  says.

Repair what fails, and run that check once more. This does not count as one of the two rounds. Name as open what still
fails and what you could not run.

Give the user:

- the place of the finished skill
- how it does each part of the job, and what became of each old job
- what the runs showed, and what is untested
- what the agreed job may have missed, each with your recommendation and its cost. Look for it in the old skill, the
  runs, the learnings, and advice that did not reach the writer. Only suggest it, because the user decides on the job.
  If you find nothing, say so
- the known flaws and anything still open, and whether you recommend finishing or another edit

Always wait for the user to call the skill finished before you move it out of `skill-drafts/`, because people install
skills from `skills/`, and agents in this repository load those in `.agents/skills/`. Passing checks do not replace
that. Treat each comment as a reason for an edit, add each decision to the record, and show the result again.

When the user calls the skill finished, move it as step 2 says. For a merge, a split, or a new name, make the whole
switch now, and no part of it earlier: read and follow steps 5 to 7 of `references/renaming-and-merging.md` of
`skill-writing`. Do with each old skill, and each place that names it, what the user agreed to in the proposal.

## 6. Keep what the work taught

When the user has called the skill finished and it is in its place, take the section "Open work" out of the record. Then
work out what would have made this work shorter or its result better, and would also help with a different skill.
Distill it into `references/learnings.md`, in one or two sentences for each learning: what to do, and why.

Keep that file short. Join a new learning with a similar one, and correct or remove one that this work disproved. It is
fine to add nothing. If a learning belongs in this skill or one of the three above, propose that change to the user.
Remove the learning from the file once the skill has it.

If the agreed job is a good example that shows something `references/job-examples.md` does not show yet, add it there
with a made-up subject. Say what the user corrected and what was still missing. If it shows the same as an existing one,
keep the better of the two.

The work is done when the user has called the skill finished, the record and the learnings are up to date, and the
change is in the repository as its rules say.
