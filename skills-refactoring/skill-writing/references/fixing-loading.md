# Fixing how a skill loads

This file helps you find out why a skill does not load as it should. Work through the sections in order.

- **"The agent's file"** is the file for the agent in which the problem happens: `references/claude-code.md` for Claude
  Code, `references/codex.md` for Codex.
- **"The wording file"** is `references/writing-descriptions.md`. It has the method for changing a name or description,
  and you need it only if one of them may change.

`SKILL.md` tells you to read both as well. Start a run only within the number of runs that the user agreed to. If a step
below needs a run that you may not start, say what you could not check.

## 1. Check the skill setup

Do this before you think about the name or description, because a new wording cannot repair the setup. These checks need
no log and no run:

- **The YAML:** use the validator from "Check the skill draft" in `SKILL.md`, because broken YAML can hide or change the
  description. Do not rely on the skill being listed.
- **The folder:** compare it with "Where skills live" in the agent's file. If the skill lies only in the folder of
  another agent, such as in `.claude/skills/` when the problem is in Codex, it needs a link. Create the link only if the
  user asked for a fix that includes installing the skill there. Otherwise, name the folder, and ask. Section "Create
  the `SKILL.md`" in `SKILL.md` names what to read for a skill in more than one agent. Do not move the skill, because
  the other agent then loses it.
- **Other skills with the same name,** which can replace this one or be used instead.
- **The settings:** see whether automatic loading is allowed. If the skill is meant to run only on request, this is
  correct, so do not turn automatic loading on.
- **The length of the list:** some agents leave out whole skills when the list is too long.

If the skill loads on its own for other requests in the same setup, the setup is probably fine. Then go on with
section 2.

If the cause is here, fix it. Ask before you change the user's personal settings. Then run the prompt that failed once
more, if the agreed number of runs allows it. If it does not, report the fix as unverified. If the skill now loads when
it should, or no longer loads when it should not, leave the wording as it is, and skip the next sections. Then test
loading as section "Retest the skill and decide when to stop" in `SKILL.md` says.

## 2. Find out what the model was shown

Read "What the agent sees in its skill list" and "What to check when a skill does not load" in the agent's file, and do
the checks there. They show what was probably listed. They do not prove the exact text that the model received.

## 3. Decide whether to change the name or description

If the fix may change the name or description, first set prompts aside, as section "Improve the name or description from
failed prompts" in the wording file says.

- **Only the name was shown.** If the skill was missed and the name is not clear, make it say more clearly what the
  skill works on and what it does. If the name is clear already, keep it, and go on with section 4. If the skill loads
  for the wrong tasks, make the name more specific. A change to the description cannot help.
- **The name and the description were shown.** Change the description. If its end may have been cut off, as the agent's
  file explains, new words at the end do not help. Shorten the text, or move the missing situation to the front. If it
  already names the situation, go on with section 4.
- **You cannot tell.** Record it as unknown. If the agent has a setting that shows descriptions, compare with a run that
  uses it. If not, compare an ordinary request with a direct call, and report what you could confirm.

To change the name or description, read and follow section "Improve the name or description from failed prompts" in the
wording file. Go on with section 4 if the skill is still missed.

## 4. What to do if the skill is still missed

Use this section if the name is clear, and the description too if the agent shows it, but the skill is still missed.
A session can skip a skill because the task looks easy ([source][descriptions]), such as a pasted diff with one short
question. It can also skip a skill with a clear name when the agent shows no descriptions. Do this section in both
cases. Keep the name, and look at the results of those runs, or of the session that the user tells you about.

**If the results are as good as with the skill,** that case may not need the skill. If you have set a bar for a test,
compare the results with the bar.

**If they lack something that the skill adds,** such as a required format or a check, look at what the agent shows:

- **It shows only names by default:** test the skill with descriptions shown. Report those runs separately from runs
  with the user's real settings. Do the next point only if the skill is still missed there.
- **It shows descriptions:** add one calm clause that names this situation, such as "including when the user only pastes
  a diff and asks what is wrong". Do not add pressure. Then test again with new prompts of this kind and new near
  misses, because the prompts that you already know cannot show whether the clause works for others. Keep the clause
  only if the skill now loads for the new prompts and stays out for the near misses (judgement).

If the skill is still missed with the user's real settings, or you may not start a run, tell the user what they can do:
turn descriptions on if the agent has a setting for it, call the skill by name, or ask for it in plain words. The
agent's file has the setting and what was tested.

## Sources

[Optimizing skill descriptions][descriptions] (agentskills.io, CC-BY-4.0), for skills that are skipped on easy tasks.
The [notes on tests][osmani] in `addyosmani/agent-skills` (MIT), for the clause that names such a task.

[descriptions]: https://agentskills.io/skill-creation/optimizing-descriptions
[osmani]: https://github.com/addyosmani/agent-skills/blob/702dac3bb2282d8c88c003acb15070e21331cd08/evals/README.md
