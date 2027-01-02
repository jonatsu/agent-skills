# Learnings about making skills

What earlier work on a skill taught that also helps with a different skill. Each learning says what to do, and why.
Step 6 of `SKILL.md` says how to keep this file short.

- When a new version replaces an old one, run the old one on the same cases too. Without that, nobody can say whether the
  new one is better.
- Before a test run, check that the agent can do what the skill asks: the packages, tools, files, and network are there.
  An agent cannot follow an instruction without them, and the run then shows a fault of the test, not of the skill.
- Before you test a new rule, look for an older rule in the skill that goes first in that situation. The run otherwise
  shows the older rule, and says nothing about the new one.
- Name a rule with the word that the user would look for. Under a technical name, people read past it and think that
  it is missing.
- After you add a rule that makes agents ask or propose instead of act, run a whole task again. Some models then leave
  the work undone and only list it, which can be worse than no skill.
- If a skill puts a standing line into the user's files, test that line in a session without the skill, because it has to
  work there alone.
- Before a test, compare its subject with the examples in the skill. If both are about the same thing, the agent can copy
  the example, and the run proves nothing.
- If the user finds many flaws in both texts of a pair, stop asking which is better. Repair the skill first, and then ask
  for each new text whether it is good enough to work on.
- If a question matters to the user, give it a short section of its own, and not one line in a list. Weaker models skipped
  such a line, and answered it as soon as it had a heading. The same holds for a sign that only a table names: ask for it
  in the steps that come before the work.
- Plan a round of grouping and shortening after the reviews. Each finding adds text, and after a repair the skill can be
  half as long again.
- Before you add a rule, ask what goes wrong if an agent follows it too eagerly, and give the rule the visible sign that
  calls for it. "Make code reusable" alone leads to layers that nobody needs. "When a second place needs it" does not.
