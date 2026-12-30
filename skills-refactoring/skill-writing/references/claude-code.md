# Skills in Claude Code

"Tested" marks what was run on 2026-12-28 with Claude Code 2.1.358 (Sonnet). The test commands and the signs in the log
were tried with one sample skill, most of them only once. Try a command that is not marked "tested" once before you rely
on it. Other facts are from the [skills page][cc-skills] unless another page is named.

**Contents:** Where skills live, How to control when a skill loads, What the agent sees in its skill list, What stays of
a skill in long sessions, How to run a test of the skill, How to read the log of a test, What to check when a skill does
not load, Features outside the specification, How to make a skill run in a subagent, Other Anthropic products, Sources.

## Where skills live

| Subject | Claude Code |
| -- | -- |
| Project skills | `.claude/skills/<name>/`, in the start folder and its parents up to the repository root. Also in a folder below the start folder, once Claude reads or edits a file there |
| Personal skills | `~/.claude/skills/<name>/` |
| Other places | Organization settings, plugins, added folders, MCP servers, and skills synced from claude.ai |
| Same name twice | An organization's copy replaces a personal copy, and a personal copy replaces a project copy |
| Project instructions for every session | `CLAUDE.md`. Without one, `AGENTS.md`, since version 2.1.277 ([source][cc-memory]) |

- **Skills below the start folder** do not load this way while the sandbox is on, or after you turn it off until you
  restart. Then start in that folder, or use `/cd` with its path.
- **`CLAUDE.md` beside `AGENTS.md`:** by default, Claude Code reads `AGENTS.md` only if the start folder and the folders
  above it have no `CLAUDE.md`, `.claude/CLAUDE.md`, or `CLAUDE.local.md`. The setting "Project instructions" in
  `/config` can make it read both. Do not add one of these files to a project with an `AGENTS.md`, because Claude Code
  can then miss `AGENTS.md`. There are two exceptions, and one of them is enough: that setting is on, or the project has
  a `CLAUDE.md` that imports `AGENTS.md` with `@AGENTS.md`. That import also helps in older versions and in the sessions
  where Claude Code cannot read `AGENTS.md` itself ([source][cc-memory]).
- **Symbolic links:** Claude Code followed a symbolic link to the skill or its folder (tested). So Claude Code and other
  agents, such as Codex, can share one source folder.
- **Git worktrees:** since version 2.1.277, a linked worktree without `.claude/skills/` at its root loads the skills of
  the main checkout.
- **Reserved names:** Claude Code does not load a skill folder of your own named `synced` or `anthropic-skills`.

## How to control when a skill loads

- **Direct call:** `/<skill_name>` at the start of the message (tested).
- **Run only on request:** set `"user-invocable-only"` for the skill under `skillOverrides` in the settings. This keeps
  the skill agent-agnostic. Put it in `.claude/settings.json` if the repository should keep it, and tell the user that
  this file reaches others only after a commit. Commit it only if they asked for that. For one person, put it in
  `.claude/settings.local.json` ([source][cc-settings]). If the skill is made only for Claude Code, use the field
  `disable-model-invocation: true` instead, because it travels with the skill. The documentation recommends that field
  for workflows with side effects, such as a deployment. If the skill has side effects, tell the user about this advice,
  and let them choose.
- **Switch off:** set `"off"` for the skill under `skillOverrides`.
- `skillOverrides` does not affect skills from marketplace plugins. Use `/plugin` for those.

A `skillOverrides` entry looks like this:

```json
{
  "skillOverrides": {
    "my-skill": "user-invocable-only"
  }
}
```

## What the agent sees in its skill list

The list has the names of all skills that Claude may load, and their descriptions. Above 1% of the context window,
Claude Code drops descriptions, starting with the least used skills. With `"name-only"` under `skillOverrides`, the list
shows only the name of that skill, so a new description cannot help.

## What stays of a skill in long sessions

After the conversation is shortened, Claude Code keeps the first 5,000 tokens of each skill and 25,000 tokens for all of
them together, newest first. Older skills can drop out completely. If Claude stops following a skill in a long session,
call the skill again. This restores its full text.

## How to run a test of the skill

These steps need the `claude` command, signed in. Check with `claude auth status`, which ends with 0 if the user is
signed in ([source][cc-cli]). If the command is missing or not signed in, ask the user to [set it up][cc-setup], or test
by hand in a new interactive session. The commands below are for a Unix shell. In another shell, change the quoting and
`</dev/null`.

- Set `PROMPT` to the task text and run
  `claude -p "$PROMPT" --output-format stream-json --verbose --no-session-persistence </dev/null`. The command was
  tested without `--no-session-persistence`. Choose the model with `--model` and the effort with `--effort <level>`
  (tested).
- With `--no-session-persistence`, Claude Code does not save the transcript, so less is left to clean up. Some other
  session files are still saved, and you cannot resume the session ([source][cc-cli]). Leave the flag out if a test has
  to resume it.
- To switch memory off, set the environment variable `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` for the run (not tested,
  [source][cc-memory]). Otherwise Claude Code can load notes from earlier sessions in the same repository. It keeps them
  outside the project folder, and this is on by default in local sessions.
- `claude -p` runs the project's hooks, connects its MCP servers, and applies the `allowed-tools` of its skills without
  asking, even in a folder that the user never trusted ([source][cc-permissions]). So read them first.
- To turn off hooks for one run, add `--settings '{"disableAllHooks": true}'` (not tested). Hooks from an organization's
  managed settings still run ([source][cc-hooks]). If you need several settings, put them into one JSON value.
- To leave out the configured MCP servers for one run, add `--strict-mcp-config`. Claude Code then loads the servers
  that you pass with `--mcp-config`, such as a test version. It can still load its built-in server for artifacts, which
  publishes pages on claude.ai ([source][cc-cli]). To turn that off too, set the environment variable
  `CLAUDE_CODE_DISABLE_ARTIFACT=1` for the run ([source][cc-artifacts]). Neither was tested.
- For a task that changes files, add `--permission-mode acceptEdits`. Most other shell commands still need permission,
  so allow only the commands that the skill needs, for example with `--allowedTools "Bash(make check-migrations)"`. The
  flag was tested with `'Bash(python3 *)'`.
- **For runs without the skill,** no copy may be left in the places listed above. Do not use a Git worktree as the
  project without the skill, because Claude Code can then load the skills of the main checkout.
- **If you cannot remove a copy,** you can switch it off for one run, unless it comes from a marketplace plugin. Add
  `--settings '{"skillOverrides": {"my-skill": "off"}}'`. The skill was then gone from the `skills` list in the `init`
  event and was not called (tested once). Its files stay in place, so also check that the log shows no read of them.
  The setting matches only the name, so do not use it to switch off one of two copies with the same name.
- **A subagent is enough for the first trial** (not tested, [source][cc-subagents]). It starts without this
  conversation, unless it is a fork. Most types still see `CLAUDE.md`, and a subagent can load every installed skill, so
  remove or switch off the skill before a run without it.
  - It starts in the current folder of this session. Put the full path of the run's own folder into its task, and tell
    it to work only there. If a copy of the skill is in the project, use `claude -p` for the run without the skill.
  - You cannot switch off memory for one subagent alone (judgement). If memory is on in this session, use `claude -p`
    with memory off.
  - If this session has hooks or connected tools that can reach real data, use `claude -p` and turn them off there.
- **For a skill in a plugin,** `claude plugin eval` can run the tests (not tested, [source][cc-evals]). It needs version
  2.1.269 and its own format for cases, so `assets/evals.json` does not work there. By default, it runs each case three
  times with the plugin and three times without it. Count these 6 runs for each case, and the calls of graders that use
  a model, before you ask the user. A grader with `type: tool_used`, `tool: Skill`, and an `input_match` for the skill's
  name shows whether the skill was called. The user's own settings, `CLAUDE.md`, and other skills are missing in these
  runs, so they do not show how the skill loads in the real setup. The baseline is "no plugin", not an old version. Add
  `--no-publish`, because a run that no Claude Code session started can publish its report to the user's claude.ai
  account.
- Do not use `--bare` for loading tests, because the model then gets no list of skills. Claude Code still loads the
  skills from a folder that you add with `--add-dir`, but it does not tell the model about them. Bare mode will become
  the default for `-p` in a future release, so check this first if skills suddenly stop loading
  ([source][cc-headless]).

## How to read the log of a test

- **Loaded, when the model chose the skill:** a `Skill` tool call whose `input.skill` is the skill name (tested), and a
  `tool_result` for the same call ID that is not an error. This check was right in one run that loaded the skill and in
  one where the skill was not expected to load.
- **Loaded, after a direct call with `/<skill_name>`:** the skill was followed, but the log had no `Skill` call (tested
  once), because the model did not choose the skill. Look for an output or action that depends on the body. If there is
  none, count loading as unknown. The log cannot show "not loaded" for a direct call.
- **Loaded, after a direct call of a skill with `context: fork`:** the log has messages whose `parent_tool_use_id`
  starts with `forked-command-` ([source][cc-headless]).
- If `/<skill_name>` matches nothing, the prompt goes to the model as an ordinary message ([source][cc-sdk]). Check
  that the name is right.
- **Finished:** the `result` event has `is_error` set to false. Do not rely on its `subtype`, which can be `success`
  after an API error. Look for blocked tools in `permission_denied` events and in `permission_denials`.
- The sample loop on the agentskills.io [page about descriptions][descriptions] reads `--output-format json`. Use the
  command and the signs above instead.

## What to check when a skill does not load

- Check `skillOverrides`, and ask "What skills are available?" in a session.
- Add `--debug-file '<path>'` to a run (tested) and look in that file for a warning that the skill list is over its
  limit, which means that some descriptions were dropped. The warning itself was not tested.
- The Skills row in `/context` shows the size of the list. The `skills` list in the `init` event of a scripted run shows
  which skills the user can call, not what the model was shown.
- **A listed skill can still have broken YAML.** The documentation says that Claude Code still loads such a skill on a
  direct call, but without its description. But Claude Code listed two such skills, with the description as raw text
  (tested). Other tools can reject such a skill.
- The documentation recommends `claude plugin validate .claude/skills` to find broken YAML. Do not rely on it alone. It
  passed two files whose YAML the specification's validator rejects, one with an unquoted colon and one with an unclosed
  bracket (tested).
- With one easy release-notes task and a skill named `write-release-notes`, Claude Code loaded the skill in 1 of 1 run
  with default settings. This was one skill, one task, and one model.

## Features outside the specification

Use these only when the user asks for a skill that uses Claude Code's own features. The skill is then
agent-specific, so tell the user. The [frontmatter reference][cc-frontmatter] has the current list and the exact values.
Open it before you use a field.

| Field | What it does |
| -- | -- |
| `disable-model-invocation: true` | Claude cannot load the skill on its own. It runs when the user starts a message with `/<skill_name>`. If `/<skill_name>` stands later in the message as a separate word, Claude decides whether to run it |
| `user-invocable: false` | Only Claude can load the skill, and it is not in the `/` menu |
| `when_to_use` | More text about when to load the skill. By default, the list cuts it off after 1,536 characters, counted together with the description |
| `paths` | File patterns that activate the skill |
| `arguments`, `argument-hint` | Names for the arguments of a call, and a hint for the user |
| `disallowed-tools` | Tools that Claude Code denies after the skill is called, but only until the end of that turn. Do not rely on it for later turns |
| `model` | The model for that turn. It applies only when the user calls the skill or with `context: fork` |
| `effort` | The effort level for the rest of that turn. The variable `CLAUDE_CODE_EFFORT_LEVEL` overrides it |
| `context: fork` | Runs the skill in a subagent, which does not see the conversation. So the body must hold the whole task |
| `agent` | The type of that subagent. It has an effect only with `context: fork` |
| `background: false` | Waits for the result of that subagent, which otherwise runs in the background. It has an effect only with `context: fork`. With `-p`, Claude Code always waits |
| `hooks` | Commands that run at set events while the skill is used |
| `shell` | The shell for commands that run while the skill loads |

In the body, `$ARGUMENTS` holds the arguments of the call, from the user or from Claude, and `${CLAUDE_SKILL_DIR}` holds
the path of the skill folder. `` !`<command>` `` runs a command before Claude reads the skill. If such a command fails
or is not allowed, Claude does not see the skill at all. So the skill's own text cannot check the tools for it. Tell the
user what it needs, and test it with the permissions that the user really has.

What happens with these fields elsewhere:

- **Claude Code** ignores a field that it does not know, without an error. Check the spelling.
- **claude.ai, the Skills API, and Anthropic's `package_skill.py`** reject a skill with any field outside the
  specification.
- **Validators:** `skills-ref` 0.1.1 reports an error for a field outside the specification, and `skill-validator` 1.8.0
  a warning (tested). For a skill made for Claude Code, these findings are expected.
- **Other agents, such as Codex:** check their documentation. If it does not name the field, assume that the field has
  no effect there (judgement). For example, a skill with `disable-model-invocation` could then load on its own.

Claude Code is also less strict about standard fields. It accepts a list in `allowed-tools`, and a file without `name`
or `description`. Follow the specification anyway.

## How to make a skill run in a subagent

This example was not tested. The facts below it are from the [skills page][cc-skills].

```markdown
---
name: find-unused-code
description: "Finds functions and files that nothing uses, and reports them. Use when the user asks for dead or unused code. Not for deleting it."
context: fork
agent: Explore
background: false
---

# Find unused code

Find functions and files in this repository that nothing uses. Change no files. If the call names a folder, list only
functions and files from that folder: $ARGUMENTS

Before you list something, search the whole repository for uses of it, including configuration files and tests. A use
outside the named folder counts too.

Reply with a list. Each entry has the path, the name, and what you searched for.
```

- **Put the task in the body.** A skill with only guidelines and no task gives the subagent nothing to do, and it
  returns no useful result.
- **Choose the type of subagent.** Without `agent`, it is `general-purpose`. `Explore` and `Plan` start without the
  project instructions, so repeat the project rules that the task needs. A type from `.claude/agents/` also works.
- **Decide whether to wait.** A subagent in the background has fewer tools. Set `background: false` if the skill needs
  a tool that is missing there, or if the next step needs the result.
- **If the task depends on the conversation,** do not use `context: fork`.

## Other Anthropic products

- Anthropic's guide does not allow `claude` or `anthropic` in the name, or XML tags in the name or description
  ([source][anthropic-best]). Claude Code itself documents less: it shows `<` and `>` in a description as `&lt;` and
  `&gt;`. Follow the stricter rule, so that the skill works in all of these products.
- In the Claude API, a skill has no network access and cannot install packages. In Claude Code, install packages locally
  and not for the whole computer ([source][anthropic-overview]).

## Sources

The pages linked above, the [CLI reference][cc-cli], the [settings][cc-settings], and [Skills in the Claude Agent
SDK][cc-sdk], as of 2026-12-29.

[cc-skills]: https://code.claude.com/docs/en/skills
[cc-frontmatter]: https://code.claude.com/docs/en/skills#frontmatter-reference
[cc-headless]: https://code.claude.com/docs/en/headless.md
[cc-cli]: https://code.claude.com/docs/en/cli-reference.md
[cc-settings]: https://code.claude.com/docs/en/settings.md
[cc-hooks]: https://code.claude.com/docs/en/hooks
[cc-sdk]: https://code.claude.com/docs/en/agent-sdk/skills.md
[cc-setup]: https://code.claude.com/docs/en/setup.md
[cc-permissions]: https://code.claude.com/docs/en/permissions.md
[cc-memory]: https://code.claude.com/docs/en/memory.md
[cc-subagents]: https://code.claude.com/docs/en/sub-agents.md
[cc-evals]: https://code.claude.com/docs/en/plugin-evals
[cc-artifacts]: https://code.claude.com/docs/en/artifacts.md#disable-artifacts
[anthropic-best]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
[anthropic-overview]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
[descriptions]: https://agentskills.io/skill-creation/optimizing-descriptions
