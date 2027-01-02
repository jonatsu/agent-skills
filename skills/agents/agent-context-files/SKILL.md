---
name: agent-context-files
description: "Sets up and maintains a project's instruction files for agents: AGENTS.md, CLAUDE.md, nested files, and rule files. Use when creating, updating, cleaning up, or auditing these files, when a line in them is outdated or a change makes it wrong, when the project's stack, shared commands, or top-level folders change, when an agent does not load one, when moving from CLAUDE.md to AGENTS.md, or when a rule should load only for one folder or one kind of file. Not for the wording of a single instruction, global instructions, or skills."
license: Apache-2.0
compatibility: Requires Python 3.9 or later on PATH for scripts/check-agent-context.py. Everything else works without it.
metadata:
  author: Joonas Onatsu
---

# Set up and maintain a project's instruction files

**Say what needs to be said, and drop everything else.** A line belongs in these files if agents would do worse without
it. Every other line costs something: in a study of 138 tasks, such files raised the costs by up to about 20%, and
agents did not solve significantly more tasks. Agents also follow an outdated line when they notice that the code
disagrees.

**Before you write or reword a line, load the skill `writing-for-agents`,** if you have it, and follow it for the
wording. Drop whole lines that nobody needs, but do not squeeze the ones that stay. Write them as complete sentences
that a person understands without this conversation, because people read these files too.

This skill does not cover global instructions, such as files in the user's home folder. It covers `AGENTS.override.md`,
which Codex reads instead of the `AGENTS.md` beside it. Follow the defaults here unless the task needs something else.
Then change only that part, and tell the user.

Ask before you edit an instruction file that a symbolic link takes from outside the project, because other projects can
use it too.

**You notice during other work that a line is wrong:** if it is a fact, correct it in the same change, mention it in one
line of your reply, and go on. If it is a decision, follow it for now, and ask about it at the end. Leave the rest of the
file alone.

**The user asks for work on these files:** do only the part that they asked for. For a review or an audit, change
nothing, and read `references/audit-report.md`, which has the form of the report.

## Tell facts from decisions

- **A fact** is something that the project shows, such as a command, a path, or a version. Correct and add facts, and
  remove wrong ones, without asking. Mention it in your reply.
- **A decision** is something that only a person could have chosen, such as "Ask before a release". Ask before you
  change or remove one. If nobody can answer, leave it as it is, and report it. Add one only if the user made it. Put
  your own ideas for rules into your reply.
- **Some lines hold both.** In "Run `make test` before each push", the command is a fact, and when to run it is a
  decision. If the command is now `make check`, correct only the command.
- **If you cannot tell,** or the project does something else than a decision says, treat the line as a decision. The
  project can be what is wrong.

Check a fact where it is defined, such as in the build file or the CI configuration.

Never run a command that deploys, deletes, or sends something only to check a line. Read its definition instead.

## Decide which lines belong

Write these:

- one plain sentence that says what the project is
- an exact command that an agent would otherwise get wrong, with what it needs
- a trap that the next agent would run into too, such as a generated file that looks handwritten
- a limit or another decision of the user, with its reason
- a choice that differs from what agents do by default, with one short code example if it is a style

Leave out filler:

- advertising, and any description of the project beyond that one sentence
- a file tree, a list of features, or a plain list of commands. Overviews did not help agents find files sooner.
  - A comment in such a list can hold a trap. Turn `just render  # rewrites all files, needs network` into "`just render`
    rewrites all files and needs the network", and drop the commands without one.
  - If such an overview says which part may use which, keep that as a limit.
- general advice that fits any project, such as "write clean code"
- the story behind a rule, such as dates and incidents. Keep the rule and its reason.

## Put each line where it is needed

| The line is needed | Put it into |
| -- | -- |
| for all work, or a miss does harm | the root `AGENTS.md` |
| only for work in one folder | an `AGENTS.md` in that folder |
| only for one kind of file, in any folder | a rule file in `.agents/rules/` |
| only for one task with several steps | a skill, which the root file names with its task |
| every time, and a tool can enforce it | a check, a hook, or a permission. Propose it, and keep the line until it exists |

**A rule that must not be missed stands in the root file itself,** even if it is about one folder. A pointer is not
enough: in real sessions, agents reached under a tenth of the documents through a pointer in the main file.

Do not make a nested file for a few lines. If the root file has more than 200 lines, look for lines to drop or move.
This is a guide, not a limit.

These mistakes show no error:

- **Claude Code does not load a nested `AGENTS.md` without a `CLAUDE.md` beside it** if the root has a `CLAUDE.md`. Put
  a link beside each one.
- **Codex, started at the root, loads neither nested files nor rules.** Name each one in a table in the root file that
  says what to read before which task, and why, as in the example below.
- **A rule without `paths` loads in every session in Claude Code.** Give it that field, or put its text into the root
  file.
- **Text imported with `@` loads in every session,** even from a rule with `paths`. Write the text into the rule itself.

Create the links with these commands:

```sh
ln -s AGENTS.md CLAUDE.md              # in the root, and in each folder with its own AGENTS.md
mkdir -p .agents/rules .claude         # in the root, only if the project has rules
[ -e .claude/rules ] || ln -s ../.agents/rules .claude/rules  # a second link would land inside .agents/rules
```

If a real `CLAUDE.md`, `.claude/CLAUDE.md`, or `.claude/rules` already exists, or the project is used on Windows, first
read and follow `references/changing-the-layout.md`. Read it too before you split a file.

Never overwrite or merge an `AGENTS.md` and a `CLAUDE.md` that differ without the user's answer, because each can hold
decisions that the other lacks. Show what differs, and ask what should stay.

A rule file starts with its `paths`. Add no fields for other agents:

```markdown
---
paths:
  - "**/*.sql"
---

Name an index `<table>_<columns>_idx`.
```

Read `references/what-each-agent-loads.md` if the project uses an agent other than Claude Code and Codex, if an agent
misses a file, or before you call a file never loaded.

## Set up new files

Take the facts from the project's files. Ask the user which limits and traps no file shows. If nobody can answer, leave
them out, and say so. Write nothing about tools that the project has not chosen yet.

Put these two sentences into each root `AGENTS.md` that you write or clean up, word for word, because this skill is not
loaded during ordinary changes: "If your change makes a fact in this project's instruction files wrong or missing,
correct it in the same commit. Ask before you change a rule." This is the only rule that you add without asking. Name it
in your reply. If the project keeps only a `CLAUDE.md`, put the sentences there.

This example is for a made-up project. Copy the kind of lines, not the sections or their order:

````markdown
# Tidewatch

Tidewatch collects water levels from harbor sensors and warns the port office by text message.

If your change makes a fact in this project's instruction files wrong or missing, correct it in the same commit. Ask
before you change a rule.

## Limits

- Ask before you run `make send-test`, because it sends real messages to the port office.
- Never edit a migration that is on `main`, because the harbors have already run it. Add a new one.

## Commands and traps

- Run `make check` before each commit. It needs the database that `make db-up` starts.
- Run one test with `make test T=<name>`. Plain `pytest` skips the sensor tests without a message.
- `src/codes.py` is generated. Change `codes.csv`, and run `make codes`.
- Sensors send local time without a zone. Read it with `parse_sensor_time()`, or levels are an hour off in summer.

Name the sensor and the value in each error:

```python
raise ReadingError(sensor_id, f"level {level_cm} cm is out of range")
```

Read these before any work on a file there, including a review:

| Before work on | Read | Because |
| -- | -- | -- |
| `web/` | `web/AGENTS.md` | how the display works without a network |
| `*.sql` | `.agents/rules/sql.md` | the names of indexes |
````

## Clean up old files

Read all instruction files of the project, including those for a single agent, and compare each line with the project.
Leave the instruction files of vendored code alone. If a file is generated, change its source.

| What you find | What you do |
| -- | -- |
| A fact that the project disproves | Correct it, or remove it if nothing takes its place |
| The same line twice for the same readers | Keep the copy that reaches everyone who needs it |
| The same line in the root file and in a nested one | The root copy reaches everyone, so drop the nested one. If only work in that folder needs the line, keep the nested copy instead |
| A file that no agent loads | If its name, a note, or the Git history shows that it was switched off on purpose, leave it, and ask. Otherwise, make it load, or move its lines into a file that does |
| Filler, as listed in "Decide which lines belong" | Remove it without asking, even if it is true. Keep each trap, limit, or decision that stands in it, and each command that an agent would otherwise get wrong |
| Another true line that looks unnecessary, or would fit better elsewhere | Leave it. Propose the change, with a reason for each line. Name a linter or formatter as the reason only if it fails on a violation and covers the whole line |
| A decision that looks outdated, or two that contradict each other | Leave it, and ask |
| A fact that you cannot check | Leave it, and say so |
| The same wrong fact in another document, such as the README | Mention it in your reply, and leave it as it is |

A missing path alone proves nothing, because a build or a user can create it. Look for what creates it first. Two lines
with different conditions are not the same line.

## Check the files and report

After you change any of these files, run the check. `<skill-dir>` is the folder of this skill, and `[root]` is the
project's root:

```sh
python3 <skill-dir>/scripts/check-agent-context.py [root]
```

It changes nothing. It names the folders that it skipped. Run it again with one as `[root]` if your task covers
instruction files there. It ends with 0 if there are no errors, 1 if there are, and 2 if it could not run. It
cannot tell whether a line is true or needed. Fix the errors that belong to your task, and report the others. Judge
each warning, because the line can be right. If Python is missing, offer to install it, or check links and paths by
hand and say so.

Then compare the old and the new text line by line. Name each line that you removed or moved in your reply, with the
reason or its new place. Add your proposals and open questions.
