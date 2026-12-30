# Skills in Codex

"Tested" marks what was run on 2026-12-28 with Codex CLI 0.180.0 (gpt-6.2-sol). The test commands and the signs in the
log were tried with one sample skill, most of them only once. Try a command that is not marked "tested" once before you
rely on it. Other facts are from the [skills page][codex-skills] unless another page is named.

**Contents:** Where skills live, How to control when a skill loads, What the agent sees in its skill list, What stays of
a skill in long sessions, How to run a test of the skill, How to read the log of a test, What to check when a skill does
not load, Features outside the specification, An example of `agents/openai.yaml`, Sources.

## Where skills live

| Subject | Codex |
| -- | -- |
| Project skills | `.agents/skills/<name>/`, in the start folder and its parents up to the repository root |
| Personal skills | `~/.agents/skills/<name>/` |
| Other places | `/etc/codex/skills`, plugins, skills that come with Codex, and the old personal folder `$CODEX_HOME/skills`, which is `~/.codex/skills` by default |
| Same name twice | Both can appear |
| Project instructions for every session | `AGENTS.md` |

- **Symbolic links:** Codex followed a symbolic link to the skill or its folder (tested). So Codex and other agents,
  such as Claude Code, can share one source folder.
- **The old personal folder:** the documentation no longer names it, but version 0.180.0 still loads skills from it
  ([source code][codex-roots]), and OpenAI's own skill for writing skills puts new ones there ([source][codex-creator]).
  Do not install a skill there. Look there for copies before a run without the skill, a rename, or a removal.
- **A project's `.codex/skills/`:** look there for copies too. The same source code loads skills from the `skills`
  folder beside a project's `config.toml` (not tested), but the documentation does not name it.

## How to control when a skill loads

- **Direct call:** `$<skill_name>` in the message (tested).
- **Run only on request:** set `allow_implicit_invocation: false` under `policy` in `agents/openai.yaml` in the skill
  folder. The setting travels with the skill. OpenAI's own skill for writing skills advises to do this only if the user
  asks for it. For a risky step, it advises to leave the skill visible and to ask for approval right before that step
  ([source][codex-creator]).
- **Switch off:** add a `[[skills.config]]` entry in `~/.codex/config.toml` with `enabled = false`, and either `path`
  (the full path of one `SKILL.md`) or `name` (every copy with that name). Then restart.
- **A skill that is switched off can still be read.** With `enabled = false` set for one run, the skill was gone from
  the list. But when the prompt named it, Codex found its `SKILL.md` in the project and followed it (tested once).

To run a skill only on request, `agents/openai.yaml` holds:

```yaml
policy:
  allow_implicit_invocation: false
```

## What the agent sees in its skill list

Since CLI 0.176.0, the list has only names and locations by default. Codex shows descriptions only with
`omit_skill_descriptions = false`. "What to check when a skill does not load" says where to set it.

**The limit:** by default, the names, locations, and descriptions of all skills together may use 2% of the context
window. The setting `max_context_tokens` under `[skills]` in `~/.codex/config.toml` changes this, up to 10,000 tokens
([source][codex-config]).

**If the list is too long,** version 0.180.0 does this ([source code][codex-render]):

1. It shortens the descriptions. Each skill gets one character of its description in turn, until the space is used up.
   So short descriptions stay whole, and all longer ones lose their end at about the same length. Nothing in the list
   marks the cut, and no warning names the skill.
2. If not even the names and locations fit, it removes all descriptions, leaves out some skills, and shows a warning.

**Example,** computed and not measured: with 127 skills, a limit of 6,000 tokens, 4 characters for each token, and about
100 characters for each name and location, about 90 characters are left for each description. That is as long as
"Creates and validates Postgres schema migrations. Use when adding or changing a migration,".

**If the user has many skills** and shows descriptions, look at the length of all descriptions together, because the
space that a short one does not use goes to the others. Suggest shorter descriptions, or a higher `max_context_tokens`.
Ask before you change the user's settings.

## What stays of a skill in long sessions

The sources do not say what Codex keeps of a skill after a long conversation is shortened.

## How to run a test of the skill

These steps need the `codex` command, signed in. Check with `codex login status`, which ends with 0 if the user is
signed in ([source][codex-commands]). If the command is missing or not signed in, ask the user to
[set it up][codex-setup], or test by hand in a new interactive session. The commands below are for a Unix shell. In
another shell, change the quoting and `</dev/null`.

- Set `PROMPT` to the task text and run `codex exec --json --ephemeral "$PROMPT" </dev/null` (tested). Outside a Git
  repository, add `--skip-git-repo-check`. Codex would add piped text to the prompt, so keep `</dev/null`.
- Choose the model with `--model` and the effort with `--effort <level>` (tested). The older form
  `-c model_reasoning_effort=<level>` still worked, but printed that it is deprecated (tested).
- A direct call with `$<skill_name>` works in the prompt (tested). Put such a prompt in single quotes, or the shell will
  replace `$write`: `PROMPT='$write-schema-migration Add a due date to invoices'`.
- Memories are off by default ([source][codex-memories]). If the user has turned them on, you can switch them off for a
  run with `-c memories.use_memories=false -c memories.generate_memories=false` (not tested).
- Codex loads a project's own settings and MCP servers only if the project is trusted.
- To turn off hooks for one run, add `-c features.hooks=false`. To turn off one MCP server, add
  `-c 'mcp_servers.<server_name>.enabled=false'`. The keys are from the [configuration reference][codex-config], and
  neither command was tested.
- For a task that changes files, add `--sandbox workspace-write`, because the default is read-only. This sandbox blocks
  network access. If the task needs it, add `-c sandbox_workspace_write.network_access=true`.
- **For runs without the skill,** use a project that does not hold its files, and leave no copy in the other places
  listed above. Switching it off with `-c 'skills.config=[{name="my-skill", enabled=false}]'` only hides it. The skill
  was gone from the list, but with `$my-skill` in the prompt, Codex searched the project, found `SKILL.md`, and followed
  it (tested once). The setting may also replace the user's own entries for that run.
- **Do not count a subagent as a fresh session.** Version 0.180.0 has two forms of the tool that starts a subagent, and
  one of them passes on the whole conversation by default ([source code][codex-spawn]). The
  [page about subagents][codex-subagents] does not say what a subagent sees of the conversation. Use `codex exec` or a
  new session, including for the first trial.
- The help text of 0.180.0 lists `--effort` and calls the whole `-c` option deprecated, but the online command reference
  does not list `--effort`. Check `codex exec --help` before you rely on either in another version.
- The user's `shell_environment_policy` can keep environment variables away from the commands that Codex runs
  ([source][codex-config]). So a variable that is set in the user's own shell can be missing in a run.

## How to read the log of a test

- **Loaded:** a completed `command_execution` item whose command reads the intended `SKILL.md` (tested) and returns its
  body. A command that only mentions or lists the file is not enough. No event for a loaded skill is documented. In
  eight runs, a line that the test skill told the agent to print appeared in exactly those where this sign showed a
  load.
- **Finished:** the log ends with `turn.completed`. This shows only that the turn ended, not that the work is right, so
  grade the work separately. A `turn.failed` or `error` event means that something went wrong.

## What to check when a skill does not load

- Check that the skill is in the right folder, and look for a warning about skills left out. If descriptions are shown,
  the end of this one can still be missing without a warning, as "What the agent sees in its skill list" explains.
- **A listed skill can still have broken YAML.** Codex listed two such skills, with the description as raw text
  (tested).
- Check `omit_skill_descriptions` in `~/.codex/config.toml`. Without that setting, only names and locations are shown,
  so a new description cannot help.
- **To test with descriptions shown,** add `-c features.omit_skill_descriptions=false` for one run (tested, but see the
  note on `-c` above). For all sessions, set `omit_skill_descriptions = false` under `[features]` in
  `~/.codex/config.toml` and restart Codex. That affects all skills and uses up more of the list limit.

With one easy release-notes task and a skill named `write-release-notes`, these runs loaded the skill (tested):

| Setting | Loaded |
| -- | -- |
| Default (names only) | 0 of 3 |
| Descriptions shown | 2 of 2 |
| Default, prompt says "use the skill for writing release notes" | 1 of 1 |
| Default, `$write-release-notes` | 1 of 1 |

This was one skill, one task, and one model. It shows that a clear name can be missed, not how often or why.

## Features outside the specification

The documentation names no frontmatter field beyond the required `name` and `description`, and does not say what Codex
does with other fields. So do not add any for Codex. Its own features are in the file `agents/openai.yaml` in the skill
folder. Use them when the user asks for them, or when a skill must run only on request. The [skills page][codex-skills]
has the current list. Open it before you use a key. The section after this one has an example of the whole file, and
says how to edit one.

| Key | What it does |
| -- | -- |
| `policy.allow_implicit_invocation` | With `false`, Codex does not choose the skill itself. A direct call still works |
| `interface` | How the skill looks in the ChatGPT desktop app, such as `display_name`, `short_description`, icons, and `default_prompt` |
| `dependencies.tools` | The connected tools that the skill needs, such as an MCP server with its address |

- By default, Codex may ask to install a missing MCP server that a skill needs ([source][codex-config]). Still name the
  server in the body, because other agents, such as Claude Code, may not read this file.
- The specification allows additional files, so the skill stays valid. But the settings in the file are for Codex. For
  "only on request", every other agent needs its own setting. A skill that depends on a setting that other agents do not
  have is agent-specific, so tell the user. A server under `dependencies.tools` does not change that if the body
  also names it and says what to do if it is missing.
- `skill-validator` 1.8.0 warned about a folder that it did not know, `evals/` (tested). It may do the same for
  `agents/`. That was not tested.

## An example of `agents/openai.yaml`

This example was not tested. The keys are from the [skills page][codex-skills], and the values are made up.

```yaml
interface:
  display_name: "Weekly Report"
  short_description: "Turn the weekly report into a PDF"
  default_prompt: "Use $convert-weekly-report to make a PDF of this week's report."

policy:
  allow_implicit_invocation: true

dependencies:
  tools:
    - type: "mcp"
      value: "report-server"
      description: "Server with the data of the report"
      transport: "streamable_http"
      url: "https://reports.example.com/mcp"
```

- **Write only the parts that the skill needs.** Without the file, Codex can choose the skill on its own.
- **Edit an existing file in place.** Change only the keys that the user asked for, and keep all others. If a rewritten
  file loses `allow_implicit_invocation: false`, the skill can load on its own again.
- **For a server,** take the real name and address from the user or the project's settings, and ask if you cannot find
  them. The page shows only a server with an address. For one that starts with a command, tell the user that the page
  names no keys for it.
- **Rules that only OpenAI's own skill for writing skills has** ([source][codex-creator]), not the skills page: put text
  values in quotes, give `short_description` 25 to 64 characters, let `default_prompt` name the skill as
  `$<skill_name>`, and use only `mcp` as the `type`. The paths in `icon_small` and `icon_large`, two more keys under
  `interface`, start at the skill folder, as in `./assets/icon.svg`. Put the files there.

## Sources

The pages linked above, [non-interactive mode][codex-exec], the [command reference][codex-commands], and [approvals and
security][codex-security], as of 2026-12-29. The source code is that of version 0.180.0. The example of
`agents/openai.yaml` takes up ideas from the `skill-creator` skill of [OpenAI][codex-creator].

[codex-skills]: https://learn.chatgpt.com/docs/build-skills
[codex-render]: https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/ext/skills/src/render.rs
[codex-config]: https://learn.chatgpt.com/docs/config-file/config-reference
[codex-memories]: https://learn.chatgpt.com/docs/customization/memories.md
[codex-exec]: https://learn.chatgpt.com/docs/non-interactive-mode.md
[codex-commands]: https://learn.chatgpt.com/docs/developer-commands?surface=cli
[codex-security]: https://learn.chatgpt.com/docs/agent-approvals-security.md
[codex-setup]: https://learn.chatgpt.com/docs/cli.md
[codex-subagents]: https://learn.chatgpt.com/docs/agent-configuration/subagents.md
[codex-spawn]: https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/src/tools/handlers/multi_agents_spec.rs
[codex-roots]: https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/ext/skills/src/host_roots.rs
[codex-creator]: https://github.com/openai/codex/tree/rust-v0.180.0/codex-rs/skills/src/assets/samples/skill-creator
