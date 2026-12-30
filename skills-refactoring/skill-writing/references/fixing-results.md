# Fixing what an agent does with a skill

This table helps you find the cause and the kind of fix. "Match the wording to the mistake" below says how to word it.

**Try deleting before adding,** because instructions that do not apply can send agents down wrong paths
([source][best-practices]). Add text when it prevents an error that you have seen or can clearly expect. If only some
models or cases need help, put the text behind a condition that the agent can see, not behind the name of a model.

**Try an example before another rule.** If a model misses or misreads a rule, show the rule in a short example, because
mid-range models follow examples better than rules (judgement). If the rule is about a choice, show a right and a wrong
one.

| What the logs show | Likely fix |
| -- | -- |
| An instruction was ignored or misread | Look for a line that contradicts it. Make it clearer with an example, or move it to the step that needs it. If a miss does real harm, put it in its own paragraph before the steps instead. If tests show that the agent still skips it, write a firm rule. |
| The steps ran in the wrong order, or one was skipped | If it works in one agent and not in another, first compare which version and which files each one read. Number the steps in the order of the work, and put each condition before its action. If a later paragraph names something that must happen earlier, move it to that step. At the step that ran too early, say what must be finished first, and why. |
| The agent lacked a fact or a command | Add it to the place that "Decide what stays in `SKILL.md`" gives for it. |
| A script fails on another computer | Do not assume that something is missing there. Look at the command, the script, and the first error: did the program that runs the script start at all, or did the script start and fail later? Ask the user for the exact command and error only if the files and logs do not show the cause. Then read section "Decide whether to add a script" in `SKILL.md` and the files that it names for the language of the script, and repair the call or the script. |
| A tool, variable, or setting was missing on another computer | In a skill for general use, read section "Skill types and what they may rely on" in `SKILL.md`, and apply all four points, unless it is a common tool. |
| A needed file was not read, or every run opens a file for one fact | Say more clearly when to read it, or move the key line into `SKILL.md`, as "Decide what stays in `SKILL.md`" says. |
| The agent tried several approaches, or did needless work | Give one default. Delete or narrow what caused the work. |
| The agent stopped early or asked needlessly | State when the work is done, and what needs no approval. |
| The model refused the task | Look for text that asks it to write out its reasoning, such as a `<thinking>` section or a field named `thought`. Ask for the evidence or a short explanation instead. |
| Results change from run to run | Remove a double meaning or a setup difference. If you find neither, repeat the case before you add text, if the agreed number of runs allows it. |
| A fragile step still fails, or every run writes the same helper | Use a tested script that runs in every agent that the skill is for. |

## Match the wording to the mistake

Use this once you know the cause.

| What goes wrong | What to write |
| -- | -- |
| The output has the wrong shape | Describe what it should look like, not what to avoid |
| A required part is missing | Add a field for it in the template |
| The right action depends on the situation | A condition that the agent can check |
| Tests show that the agent knows the rule but skips it | A firm rule that names the exact action and the shortcut that the agent takes |

**Example of a firm rule:** "Run `make check-migrations` after your last edit. A pass from before that edit does not
count." It names the exact action and the shortcut, without pressure.

**Why to describe the wanted output:** one author reports that, in their own tests, a list of "don'ts" gave more of the
unwanted output than a positive description did ([source][superpowers]).

## Sources

- [Agent Skills best practices][best-practices] (agentskills.io, CC-BY-4.0).
- [`writing-skills` in Superpowers][superpowers], by Jesse Vincent (MIT). "Match the wording to the mistake" adapts its
  section "Match the Form to the Failure".

[best-practices]: https://agentskills.io/skill-creation/best-practices
[superpowers]: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/SKILL.md
