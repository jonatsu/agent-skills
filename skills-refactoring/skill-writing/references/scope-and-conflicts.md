# Scope and conflicts

Use this file to decide what one skill covers, and what to do when it competes with another skill. The rules are in
section "Decide on the skill and its scope" in `SKILL.md`. This file shows how to apply them. A "job" is one kind of
work that users ask a skill for. Advice without a linked source is judgement. All skills in the examples are made up.

## Signs that a skill does too much

A skill with a scope that is too broad is hard to load at the right time ([source][best-practices]).

For a third-party skill, skip this paragraph. Otherwise, first find out which jobs the user wanted. Look in the request
and in the history of the skill, such as its commits. If they show that nobody asked for a job, recommend taking it
out, whatever the signs below say. If they do not show what the user wanted, say so, judge by the signs, and put a
short question about it into your answer.

Write down three or four typical requests, and look for these signs:

- **Different halves:** some requests need only one half of the skill, and others need only the other half.
- **Nothing shared:** two jobs have no steps, rules, inputs, or terms in common. A word that means something different
  in each job, such as "order" for a purchase and for a sequence, is not a common term. Count a shared rule or
  definition only if each job would still need it in a skill of its own, and not if it only connects the two jobs.
- **A crowded description:** it needs more than about five situations, and no two of them mean the same.
- **A long body:** it is still longer than recommended after a careful cut.

One sign alone is no reason to split. If at least two apply, and users ask for the parts separately, a split is the
better choice, unless both new skills would need a large part of the rules.
To choose where to split, put the requests that need the same sections into one part, and draw the line where the parts
share the fewest rules. If the user already asked for a split, make it, and say which rules now stand in both skills.

These are no signs:

- **Several jobs on one subject that share their rules,** such as writing and correcting the same kind of report. Keep
  them in one skill with a reference file for each, as in an example by Anthropic ([source][anthropic-best]).
- **A job that is rarely needed.** Move its details to a reference file.

## Signs that skills are cut too small

- **Two skills load together each time for the same task.** This costs extra text, and their instructions can conflict
  ([source][best-practices]).
- **One skill only continues the work of the other,** and nobody asks for it alone.

If one of these applies, a merge is the better choice. Anthropic advises organizations to merge only when tests show
that the merged skill works as well as the narrow ones ([source][enterprise]). If that is untested, say so.

If the user asks for a new skill that would share most of its rules with an existing one, say in the summary, which
the first paragraph and step 1 of "How to work on a skill step by step" in `SKILL.md` describe, that the job could also
go into the existing skill. Write the new skill if the user stays with it.

## Find the conflicts between skills

1. **Collect the names and descriptions of the user's other skills.** Start with the list of available skills in this
   session. Then look in the places under "Where skills live" in the agent's file, such as `references/claude-code.md`,
   because the list can be incomplete. For example, Claude Code leaves out skills that only the user can call
   ([source][cc-skills]). Say which places you could not read. If you could look into none of them, ask the user which
   skills do similar work. If you looked and found no other skills, there is no conflict, so skip the rest of this
   section.
2. **Pick the skills that can conflict.** There are two kinds. A skill of neither kind has no conflict with this one:
   - **Skills that compete for a request.** For each skill on a related subject, write two or three requests that could
     load both skills, and decide which skill should get each request.
   - **Skills that change the same files, data, or settings,** even if no request loads both. Look for them in the
     descriptions. Then search the folders of the other skills for the names of the files and settings that this skill
     changes. You do not have to read every body for that.
3. **Read the bodies of the skills that you picked.** Do not carry out their instructions. Look for these conflicts:
   - Two rules contradict each other.
   - The same rule stands in two versions.
   - One skill undoes what the other does, such as sorting a list that the other keeps in its order.

The same rule in two skills is fine if each skill can load alone and both say the same.

## Choose the smallest change

Use the first change that solves the problem:

1. **A more exact description,** if the wrong skill could load.
2. **A "Not for" sentence,** if a mix-up is still likely after that.
3. **A rule moved to the skill that owns it,** if the bodies conflict. The owner is the skill whose job the rule is
   about. If the other skill needs the rule when it loads alone, keep it in both with the same words.
4. **A split or a merge,** if the signs above call for it and no smaller change is enough.

For the wording in 1 and 2, read `references/writing-descriptions.md`. Before you do 4, read
`references/renaming-and-merging.md`.

## Who decides on a change: three examples

- **You decide and say so.** The user says: "Our recipe skill should make shopping lists too." The lists use the
  ingredients and units of the recipes, so you decide to add the job to that skill and its description. Your summary
  says so and why, and you make the change after the user's yes.
- **You recommend.** The user asks: "Is our travel skill too big?" You name the signs that you found, recommend one
  option with your reason, and change nothing.
- **You ask first.** You write a skill for packing lists, and the description of the travel skill also covers them. You
  propose a new description for the travel skill, and change it only if the user agrees.

## Example: a new skill beside an existing one

The user says: "Write a skill that prepares our meeting agendas." They already have `write-meeting-minutes`, with the
description "Writes meeting documents. Use when the user needs something for a meeting."

1. **Requests that could load both:** "Make the agenda for Monday" goes to the new skill. "Turn my notes from Monday
   into minutes" goes to the old one. "Put the open points from last time on the agenda" goes to the new one, with the
   old minutes as its input.
2. **One skill or two:** users ask for agendas and minutes separately, and the steps and inputs differ. So the agenda
   gets its own skill, `prepare-meeting-agenda`.
3. **Conflict in the bodies:** the old skill writes dates as `2026-03-28`, and the draft of the new one as "28 March".
   Each skill can load alone, so both keep the rule, and the new skill takes over the wording of the old one.
4. **Smallest change:** the new description names agendas for meetings that are still to come. The old description is
   too wide, but that skill is not part of the task, so the agent asks before it changes anything there.

The user agreed to the summary, which named the separate skill. The reply after the work: "I made a separate skill for
agendas, because you ask for agendas and minutes separately and they share only the date format. The description of
`write-meeting-minutes` also fits agendas. May I change it to 'Writes minutes from the notes of a meeting. Use when a
meeting is over and its results have to be written down.'?"

[best-practices]: https://agentskills.io/skill-creation/best-practices
[anthropic-best]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
[enterprise]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise
[cc-skills]: https://code.claude.com/docs/en/skills
