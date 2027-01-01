# Session Reports

This tool reads the sessions that Claude Code, Codex, and Oh My Pi have recorded on your computer. It shows which
skills they loaded, and collects evidence for a review of how they went. It counts and never judges: the skill
[`session-skill-audit`](../.agents/skills/session-skill-audit/SKILL.md) does the judging.

**The output can hold private session text, and this repository is public.** Write it only under `.scratch/`, which Git
ignores, and delete it when you are done. The tool sends nothing over the network, and no hook or test reads your
sessions.

## Commands

Run them from the repository root, after the setup in the [README](../README.md#working-on-the-skills).

| Command | Shows |
| -- | -- |
| `just sessions-coverage` | How many sessions used each skill, and which installed skills none of them used |
| `just sessions-extract --out DIR` | Counts and an excerpt for each of the newest sessions, as JSON |
| `just sessions-first-reads --out DIR` | Where an agent could have seen the path of each Markdown document before it read it |

Add `--help` to see the options, such as `--harness codex` for one agent. The first and the third command read all
sessions unless you limit them, which can take a minute or more.

The tool finds the sessions through `CLAUDE_CONFIG_DIR`, `CODEX_HOME`, and `PI_CODING_AGENT_DIR`, and otherwise in each
agent's default folder.

## What counts as using a skill

- **Claude Code:** a call of the `Skill` tool, or a read of a file of an installed skill
- **Oh My Pi:** a read of a `skill://` address, or of a file of an installed skill
- **Codex:** a command that prints a file of an installed skill, or a skill loaded through the `load_skill` tool of an
  MCP server

Codex does not always record that a command read a file. The tool then infers the read from commands such as `cat` and
`sed`. Such a read counts as use, but not as proof that the text reached the model. Reading a skill's source in this
repository does not count, because that is work on the skill.

A skill that no session used is not necessarily a bad one. The sessions may have had no work for it, or the agent may
never have been shown its description.

## Renamed skills

Sessions keep the name that a skill had that day. The report reads later renames from this repository's Git history,
counts both names as one skill, and shows the old one as `(was old-name)`.

Git follows a rename if the same commit does not also rewrite the skill. So commit the rename first, and the rewrite
second. If both went into one commit, add a line to [`skill_renames.toml`](sessionlib/skill_renames.toml).

A skill that was split or merged into another keeps its old name and is marked `[not installed]`. In a shallow clone,
the report warns that it cannot follow renames.

## Rules for changes

- **Report counts, never a score or a verdict.** Thirteen edits to one file can be careful work or thrashing, and a
  count cannot tell.
- **Keep the agents apart.** Claude Code and Oh My Pi mark a failed command, and for Codex the tool has to infer it from
  the output. An average over them would compare the measurements, not the agents.
- **Keep the names of the metrics,** such as `turns.user`, because reviews cite them.
- **Shorten what people wrote last.** Corrections by the user say the most about a session. Every excerpt marks what it
  leaves out.
- **Write output only to the folder that the user names,** through `private_files.py`, so that only they can read it.
- **Build test data by hand.** Never copy it from a real session, and keep totals of your own sessions out of comments.
- **Try a changed reader on real sessions too.** The tests show that the logic is right, not that the agent still
  writes its files that way. If `completeness.clean` is false in many new sessions, the format has changed.
- **Keep what is special about one agent in its reader:** `claude.py`, `codex.py`, or `omp.py`. The rest works on the
  common events in `events.py`.
