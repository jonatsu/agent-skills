# Skill Evaluations

`just evaluate` runs a skill's eval cases as real agent runs in Claude Code and Codex, through
[promptfoo](https://www.promptfoo.dev/), each run in its own container. It answers two questions: does the skill load
when it should, and is the work better with it than without it, or than with its older version. It uses your Claude and
Codex subscriptions and passes no API key.

The cases are the `evals/*.json` files of each skill. Their format is in
[`eval_cases.schema.json`](../checks/skill_checks/eval_cases.schema.json).

## Setup

You need Linux, [mise](https://mise.jdx.dev/), rootless [Podman](https://podman.io/) with `catatonit`, and Claude Code
and Codex CLI on `PATH`. Run the commands from the repository root.

`claude` and `codex` are mounted into the containers from your computer, so the tested version is yours. Both must be
real binaries, not version-manager shims, and `codex` must lie in the `bin/` of its own package folder.

1. Install the pinned tools and packages. The packages take about 1.1 GB in `evaluations/node_modules/`.

   ```bash
   mise install
   just evaluate-install
   ```

2. Build the container image. It holds Python, Git, and CA certificates. Building it again removes the one it replaces.

   ```bash
   just evaluate-image
   ```

3. For Claude, make a long-lived token with your subscription and put it in the environment. It is a password: keep it
   out of files that you share or commit.

   ```bash
   claude setup-token
   read -rsp 'Token: ' SKILL_EVALS_CLAUDE_TOKEN && export SKILL_EVALS_CLAUDE_TOKEN
   ```

4. For Codex, make a home that only evaluations use, and log in there. Your everyday Codex home would load your own
   instructions and skills into every run.

   ```bash
   mkdir -m 700 ~/.codex-evals
   CODEX_HOME=~/.codex-evals codex login
   ```

5. Name that folder in the environment. Add the line to your shell profile to keep it.

   ```bash
   export SKILL_EVALS_CODEX_HOME=~/.codex-evals
   ```

The folder must hold no `AGENTS.md`, and it cannot be `~/.codex` or what `CODEX_HOME` names, also not through a link.
The command checks that `auth.json` exists and never reads it.

## Run an Evaluation

Without `--max-runs`, the command prints the plan and starts nothing:

```bash
just evaluate writing-changelogs
```

The plan ends with the number of agent runs. To start them, give that number or a higher limit. The command refuses a
plan that is larger than the limit.

```bash
just evaluate writing-changelogs --case removed-in-minor-release --repeat 1 --max-runs 2
```

A loading test (the default) sends each activation case's prompt as it is, and checks whether the agent loaded the
skill. A result test runs each behaviour or review case with the skill and without it, and a grader marks the outcomes.
Each task run then costs one more grading run, which counts against `--max-runs`. The grader is Claude Sonnet 5.5, also
for Codex runs.

```bash
just evaluate writing-changelogs --test result
just evaluate writing-changelogs --test result --baseline HEAD~5
```

For a draft skill outside `skills/`, give its folder and its case file:

```bash
just evaluate path/to/my-skill --cases path/to/activation.json
```

| Option | Meaning | Default |
| -- | -- | -- |
| `--test loading\|result` | What to measure | `loading` |
| `--cases FILE` | A case file from elsewhere | the skill's `evals/*.json` |
| `--case ID` | Run this case; repeatable | every case of the test's kind |
| `--product claude\|codex` | Repeatable | both |
| `--claude-model`, `--codex-model` | Repeatable | `claude-sonnet-5-5`, `gpt-6.2-sol` |
| `--baseline none\|GIT_REF\|PATH` | Compare with no skill or with an older version | `none` |
| `--with SKILL` | Another skill to install; repeatable | see below |
| `--codex-descriptions` | Codex lists descriptions too | names only, as Codex does |
| `--repeat N` | Runs of each case | 3 |
| `--jobs N` | Runs in parallel | 6 |
| `--max-runs N` | Start, with at most this many agent runs | start nothing |

Other installed skills compete with the one under test, so they change what loads. Without `--with`, the command
installs the other skills in the same group folder and those that the description names. The plan and the summary list
them.

## What Success Looks Like

The command exits 0 when every planned run finished, whatever the tests say. It exits 2 for a wrong invocation or case
file, and 130 after Ctrl-C, `SIGTERM`, or a closed terminal (`SIGHUP`). It exits 1 when runs could not be done, when a
run is invalid, or when a run added instructions to the Codex home.

The summary goes to the terminal, and the same numbers to `summary.json`. This is an invented example:

```text
result test of writing-changelogs (abc1234)
beside it: git-commits-and-recovery, writing-readmes
versions: promptfoo 0.128.0, claude 2.1.358 (Claude Code)
baseline: none

claude claude-sonnet-5-5, version new
  skill loaded in 2 of 3 runs; the others say nothing about its text
  removed-in-minor-release: outcomes met 83%, all met in 2/3, 41 s, 61,000 tokens

claude claude-sonnet-5-5, version none
  removed-in-minor-release: outcomes met 50%, all met in 0/3, 33 s, 38,000 tokens

runs: 6 planned, 6 with a result, 0 invalid
```

Read it like this:

- `skill loaded in 2 of 3 runs` is in a result test, for each version that has the skill. It counts the valid runs, over
  all cases, in which the agent loaded the skill or read its `SKILL.md`. A result run's prompt can name the skill and
  its path, so the number does not show that the description would have loaded it: a loading test shows that. A run
  that did not load it says nothing about the skill's text.
- `loaded 2/3` in a loading test is the number of valid runs that loaded the skill. For a case that should stay out, 0
  is the good result.
- `outcomes met` is the average share of outcomes the grader marked as met, and `all met` is the number of runs that
  met all of them.
- Versions are `new` (the skill as it is now), `none` (no skill), and `base` (the `--baseline` version).
- Times and tokens are medians over valid runs, without grading.
- `FAILED ... at the turn limit` (or budget limit) counts a run that used up its allowance. It is a failed run: in a
  result test it met no outcome. It counts as loaded only if the log shows that the skill loaded.
- `INVALID` runs failed for a technical reason, such as a login, a usage limit, a refusal by a safeguard, a container
  that did not start, or a broken grader. They count as neither passed nor failed.
- `not run` names each case the command cannot run correctly, with the reason.
- A skill commit marked `with uncommitted changes` cannot be rebuilt from Git.

Each run keeps its files in `.scratch/evaluations/<UTC time>-<skill>-<suffix>/`: `promptfooconfig.json`,
`results.json`, `promptfoo.log`, `summary.json`, and `summary.txt`. Never commit them. The raw results hold local
paths, which include your user name, and whatever the agents printed.

## When a Step Fails

| Message or symptom | What to do |
| -- | -- |
| `promptfoo is not installed` | Run `just evaluate-install`. |
| `podman is not on PATH` | Install rootless Podman and `catatonit`. |
| `the container image is missing` | Run `just evaluate-image`. |
| `SKILL_EVALS_CLAUDE_TOKEN is not set` | Do setup step 3 in the same terminal. |
| `SKILL_EVALS_CODEX_HOME is not set`, `has no auth.json`, or `has AGENTS.md` | Redo setup steps 4 and 5. |
| `promptfoo exited with ... and left no results` | Read the `promptfoo.log` that the message names. |
| Claude runs are invalid with a `401` error | The token is wrong or has expired. Make a new one. |
| `agent-box: error: podman ... failed` | Read the Podman message after it, in `results.json` or the terminal. |
| `agent-box: error: cannot mount ...` | The message names what may not be mounted. Set `TMPDIR` to another place. |
| `WARNING: a run added ... to the Codex home` | Remove what it names from the evaluation Codex home, and run again. |
| Containers or networks named `agent-box-...` stay | Run `just evaluate-cleanup`. It leaves running ones alone. |
| A loading or grading result looks wrong | Open `results.json`, and read that run's commands and the grader's `reason`. |

A run that ends, is interrupted, or reaches its time limit removes its containers and networks, also when its launcher
is killed with `SIGKILL`. Only a power cut or the loss of every process can leave some behind.

## How a Run Is Kept Apart

Every run, the grader's too, gets its own rootless Podman container. The products' own sandboxes and permission prompts
are off inside, because the container is the boundary.

Each task run starts from a fresh one-commit Git project in a temporary folder, with the case's fixture and only that
product's skill folder. A skill's `evals/` is never installed. Commits in a run carry the identity `Eval Run`, and Git
reads no user or system configuration.

A run can reach this:

- Files: its own project, the product's program (read-only), and for Codex the evaluation Codex home (writable). Not
  your home folder, other projects, case files, installed skills, or any host socket.
- Network: no route out and no name lookup. A proxy in a second container is the only way. For Claude it takes model
  requests, adds your token, and sends them to `api.anthropic.com`; the container never holds the token. For Codex it
  forwards to `chatgpt.com`, `auth.openai.com`, and `api.openai.com` only.

Subagents, web search, and browser and computer use are switched off for Codex, and Claude gets only the tools that read,
write, and run commands.

The command reads what a run changed through a new Git repository that takes the run's commits and none of its
settings, so that nothing a run writes there runs on your computer.

## Known Limits

- The Codex agent can read `auth.json` in the evaluation Codex home, which holds your account's tokens. Nothing
  prevents that yet. The network limit only narrows where they could be sent.
- The Codex agent can write to that home too, and later runs see what it left. The command warns about added
  `AGENTS.md` files and skills, after the runs. It does not look at `config.toml` or other files.
- A Claude agent cannot read your token, but it can make model requests through the proxy, on your subscription.
- The proxy does not look inside Codex's encrypted connections.
- A container shares your computer's kernel.
- The image has Python and Git but no other tools, so a case that needs more fails.
- Untested: parallel Codex runs that refresh their login at the same time, SELinux systems, and a result test with its
  grader on real logins.
- Only tried on Linux (Ubuntu).
- A Codex load counts when a command names the skill's `SKILL.md`. A command such as
  `cat .agents/skills/*/SKILL.md` does not count.
- Claude Code still lists its built-in `plugin-authoring` skill, and Codex lists its own system skills.
- A case with earlier or later turns cannot run, and neither can a case with `required_inputs` and no fixture. With a
  fixture, nothing checks that it supplies the inputs.
- A case is not run when its prompt holds `{{`, `{%`, or `{#`, or starts with `file://`, because promptfoo would
  rewrite it.
- The grader reads the answer, a log of tool calls, the Git diff, and the files. It does not run the `grade.py`
  scripts that some skills carry.
- The grading is only partly blind. The log leaves out output that holds a line of an installed skill, but an answer
  or a changed file can still cite the skill's rules.
- Three repeats of one case show a large difference, not a small one.

## Tests

`just test` runs the tests of the command and the check that a container keeps a run in. The check needs Podman, the
image, `claude`, and `codex`, and is skipped where one is missing. `just evaluate-box-test` runs the slower container
tests. All of them use a local stand-in for the model, so they cost nothing.

## Use the Launcher on Its Own

`agent_box/agent_box.py` knows nothing about evaluations. It runs one headless agent in the same container, with the
folder you choose, which stays afterwards, and read-only mounts at paths you choose. Standard input, output, the exit
status, and the product's arguments after `--` pass through. It refuses your home folder, the root folder, and sockets.
`--time-limit` is in seconds, 1800 by default. These examples have a skill reviewed, and the report stays in
`.scratch/review`:

```bash
mkdir -p .scratch/review
echo 'Review the skill in /inputs/skill and write report.md.' |
  python3 -I evaluations/agent_box/agent_box.py run claude --workdir .scratch/review \
    --mount skills/documentation/writing-changelogs:/inputs/skill --claude-token-env SKILL_EVALS_CLAUDE_TOKEN -- \
    -p --model claude-sonnet-5-5 --dangerously-skip-permissions
```

```bash
mkdir -p .scratch/review
echo 'Review the skill in /inputs/skill and write report.md.' |
  python3 -I evaluations/agent_box/agent_box.py run codex --workdir .scratch/review \
    --mount skills/documentation/writing-changelogs:/inputs/skill --codex-home "$SKILL_EVALS_CODEX_HOME" -- \
    exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox --model gpt-6.2-sol -
```
