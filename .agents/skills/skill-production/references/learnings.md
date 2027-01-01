# Learnings about making skills

What earlier work on a skill taught that also helps with a different skill. Each learning says what to do, and why.
Step 6 of `SKILL.md` says how to keep this file short.

- When a new version replaces an old one, run the old one on the same cases too. Without that, nobody can say whether the
  new one is better.
- Before a test run, check that the agent can do what the skill asks: the packages, tools, files, and network are there.
  An agent cannot follow an instruction without them, and the run then shows a fault of the test, not of the skill.
- Show the user each preference that comes from an old skill, and ask whether it is still theirs. An old text does not
  prove that, and the user otherwise notices it only in the finished skill.
- Before you test a new rule, look for an older rule in the skill that goes first in that situation. The run otherwise
  shows the older rule, and says nothing about the new one.
- Name a rule with the word that the user would look for. Under a technical name, people read past it and think that
  it is missing.
