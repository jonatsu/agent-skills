# Skill Evaluations

`just evaluate` runs a skill's eval cases as real agent runs in Claude Code and Codex, through
[promptfoo](https://www.promptfoo.dev/). It answers two questions: does the skill load when it should, and is the work
better with it than without it, or than with its older version. It uses your Claude and Codex subscriptions and passes
no API key.

The cases are the `evals/*.json` files of each skill. Their format is in
[`eval_cases.schema.json`](../checks/skill_checks/eval_cases.schema.json).

## Setup

You need Linux, [mise](https://mise.jdx.dev/), and Claude Code and Codex CLI on `PATH`, both logged in. Claude Code
also needs `bubblewrap` and `socat` for its Bash sandbox. Run the commands from the repository root.

1. Install the pinned tools and packages. The packages take about 1.1 GB in `evaluations/node_modules/`.

   ```bash
   mise install
   just evaluate-install
   ```

2. Make a Codex home that only evaluations use, and log in there. Your everyday Codex home would load your own
   instructions and skills into every run.

   ```bash
   mkdir -m 700 ~/.codex-evals
   CODEX_HOME=~/.codex-evals codex login
   ```

3. Name that folder in the environment. Add the line to your shell profile to keep it.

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
| `--isolation product\|podman` | [What keeps a run apart](#run-each-agent-in-a-container) | `product` |

Other installed skills compete with the one under test, so they change what loads. Without `--with`, the command
installs the other skills in the same group folder and those that the description names. The plan and the summary list
them.

## What Success Looks Like

The command exits 0 when every planned run finished, whatever the tests say. It exits 2 for a wrong invocation or case
file, and 130 after Ctrl-C, `SIGTERM`, or a closed terminal (`SIGHUP`). It exits 1 when runs could not be done, when a
run is invalid, or when a run changed an original test project.

The summary goes to the terminal, and the same numbers to `summary.json`. This is an invented example:

```text
loading test of writing-changelogs (abc1234)
beside it: git-commits-and-recovery, writing-readmes
versions: promptfoo 0.128.0, claude 2.1.358 (Claude Code), codex codex-cli 0.180.0
Codex listed skills by: names only

claude claude-sonnet-5-5, version new
  removed-in-minor-release: loaded 2/3 (should load) [writing-changelogs x2], 12 s, 38,000 tokens

codex gpt-6.2-sol, version new
  removed-in-minor-release: loaded 3/3 (should load) [writing-changelogs x3], 20 s, 101,000 tokens

runs: 6 planned, 6 with a result, 0 invalid
```

Read it like this:

- `loaded 2/3` is the number of valid runs that loaded the skill under test. For a case that should stay out, 0 is
  the good result.
- A result test shows `outcomes met`, the average share of outcomes the grader marked as met, and in how many runs all
  were met.
- Versions are `new` (the skill as it is now), `none` (no skill), and `base` (the `--baseline` version).
- Times and tokens are medians over valid runs, without grading.
- `FAILED ... at the turn limit` (or budget limit) counts a run that used up its allowance. It is a failed run: in a
  result test it met no outcome. In a loading test it counts as loaded only if the log shows that the skill loaded.
- `INVALID` runs failed for a technical reason, such as a login, a usage limit, a refusal by a safeguard, or a broken
  grader. They count as neither passed nor failed.
- `not run` names each case the command cannot run correctly, with the reason.
- A skill commit marked `with uncommitted changes` cannot be rebuilt from Git.

Each run keeps its files in `.scratch/evaluations/<UTC time>-<skill>-<suffix>/`: `promptfooconfig.json`,
`results.json`, `promptfoo.log`, `summary.json`, and `summary.txt`. Never commit them. The raw results hold local
paths, which include your user name, and whatever the agents printed.

## When a Step Fails

| Message or symptom | What to do |
| -- | -- |
| `promptfoo is not installed` | Run `just evaluate-install`. |
| `SKILL_EVALS_CODEX_HOME is not set`, `has no auth.json`, or `has AGENTS.md` | Redo setup steps 2 and 3. |
| `cannot build test projects under ...` | A parent of the temporary folder has instruction files. Set `TMPDIR` to another place. |
| `promptfoo exited with ... and left no results` | Read the `promptfoo.log` that the message names. |
| Claude runs are invalid with a login error | Run `claude`, log in with `/login`, and try again. |
| `INVALID` with `Bash sandbox did not start` | Read the error in that run's Bash call in `results.json`, and check `bubblewrap` and `socat`; see [the sandbox setup](https://code.claude.com/docs/en/sandbox-setup.md). |
| That error starts with `apply-seccomp:` | Ubuntu's AppArmor profile `bwrap-userns-restrict` stops Claude Code's seccomp helper ([issue](https://github.com/anthropics/claude-code/issues/43454)). The settings here skip the helper, so check that nothing turned `allowAllUnixSockets` off. |
| `test_sandbox.py` fails after an update | Claude Code's sandbox no longer behaves as described below. Start no run until it passes. |
| A loading or grading result looks wrong | Open `results.json`, and read that run's commands and the grader's `reason`. |

## Run Each Agent in a Container

`--isolation podman` starts every agent run, the grader's too, in its own rootless Podman container. The products' own
sandboxes and permission prompts are off inside, because the container is the boundary. It has run only against a local
stand-in for the model so far.

### Setup

You need rootless [Podman](https://podman.io/) with `catatonit`, besides setup steps 1 to 3 above. `bubblewrap` and
`socat` are not needed.

1. Build the image. It holds Python, Git, and CA certificates. Building it again removes the one it replaces.

   ```bash
   just evaluate-image
   ```

2. For Claude, make a long-lived token with your subscription and put it in the environment. It is a password: keep it
   out of files that you share or commit.

   ```bash
   claude setup-token
   read -rsp 'Token: ' SKILL_EVALS_CLAUDE_TOKEN && export SKILL_EVALS_CLAUDE_TOKEN
   ```

3. For Codex, use the evaluation Codex home from setup steps 2 and 3.

`claude` and `codex` are mounted from your computer, so the tested version is yours. Both must be real binaries, not
version-manager shims, and `codex` must lie in the `bin/` of its own package folder.

### What a Run Can Reach

- Files: its own project copy, the product's program (read-only), and for Codex the evaluation Codex home (writable).
  Not your home folder, other projects, case files, installed skills, or any host socket.
- Network: no route out and no name lookup. A proxy in a second container is the only way. For Claude it takes model
  requests, adds your token, and sends them to `api.anthropic.com`; the container never holds the token. For Codex it
  forwards to `chatgpt.com`, `auth.openai.com`, and `api.openai.com` only.

### Limits of the Container Way

- The Codex agent can read `auth.json` in the evaluation Codex home, which holds your account's tokens. Nothing
  prevents that yet. The network limit only narrows where they could be sent.
- A Claude agent cannot read your token, but it can make model requests through the proxy, on your subscription.
- The proxy does not look inside Codex's encrypted connections.
- A container shares your computer's kernel.
- The image has Python and Git but no other tools, so a case that needs more fails here and may pass with `product`.
- Parallel Codex runs share one Codex home. Whether a token refresh in one disturbs another is untested.
- Whether Anthropic accepts a setup token that the proxy adds, and whether Codex's own connections go through the
  proxy, is untested with the real services. Claude Code documents that a gateway set with `ANTHROPIC_BASE_URL` must
  [forward the login's `Authorization` header](https://code.claude.com/docs/en/llm-gateway-protocol.md#request-headers).
- Only tried on Linux (Ubuntu). SELinux systems are untested.

### When a Container Run Fails

| Message or symptom | What to do |
| -- | -- |
| `the container image is missing` | Run `just evaluate-image`. |
| `SKILL_EVALS_CLAUDE_TOKEN is not set` | Do setup step 2 in the same terminal. |
| Claude runs are invalid with a `401` error | The token is wrong or has expired. Make a new one. |
| `agent-box: error: podman ... failed` | Read the Podman message after it, in `results.json` or the terminal. |
| `agent-box: error: cannot mount ...` | The message names what may not be mounted. Choose another folder. |
| Containers or networks named `agent-box-...` stay | Run `just evaluate-cleanup`. It leaves running ones alone. |

A run that ends, is interrupted, or reaches its time limit removes its containers and networks, also when its launcher
is killed with `SIGKILL`. Only a power cut or the loss of every process can leave some behind.

The container tests use a stand-in, so they cost nothing: `just evaluate-box-test`. `just test` and `just check` leave
them out.

### Use the Launcher on Its Own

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

## How a Run Is Kept Apart

This is `--isolation product`, the default. Every run gets a fresh copy of a one-commit Git project in a temporary
folder, with the case's fixture and only that product's skill folder. A skill's `evals/` is never installed. Commits in
a run carry the identity `Eval Run`, and Git reads no user or system configuration. The command removes the temporary
folders and stops the processes it started, also after an error, Ctrl-C, `SIGTERM`, or `SIGHUP`. `SIGKILL` leaves them
behind.

Claude Code loads only the project's settings. Its file tools refuse to write outside the project, and to read outside
it apart from files that Claude Code itself needs. Bash runs inside Claude Code's sandbox with no network:

- It can write to the project copy, to Claude Code's temporary folder (`/tmp/sbx-*`), and to the folders Claude Code
  always allows, such as `/tmp/claude` and `~/.npm/_logs`.
- It cannot read your home directory, the other projects and runs, or the skill and plugin folders under `~/.claude`
  and `CLAUDE_CONFIG_DIR`. The file tools cannot read those folders either.
- It cannot see anything else under `/run`, `/tmp`, `/nix/var/nix/daemon-socket`, `/nix/var/determinate`, or
  `/var/snap`.
- It can read the rest of the system, such as `/usr`, `/etc`, and `/var/tmp`.

Claude Code normally keeps a command from connecting to Unix sockets with a seccomp helper. Ubuntu's AppArmor stops
that helper, so every Bash call fails. The setting `allowAllUnixSockets` skips it, which would let a run connect to
Docker, D-Bus, libvirt, the Nix daemon, and other services. Hiding the folders where those sockets are, listed above,
makes up for that, so never keep the setting without them. Abstract sockets are out of reach anyway, because the sandbox
has a network of its own.

`tests/test_sandbox.py` tries these limits on the installed Claude Code with the settings that a run gets. A local
server plays the model, so it costs nothing. `uv run --frozen pytest -q evaluations/tests/test_sandbox.py` runs it,
and it is skipped where `claude`, `bwrap`, `socat`, or `git` is missing.

Claude Code's documentation says the Bash sandbox
[is no security boundary](https://code.claude.com/docs/en/sandboxing.md), so run only cases you have read.

Codex runs with the clean home, an empty `HOME`, its `workspace-write` sandbox, and no approvals. It can write to the
project copy and a temporary folder of its own. Subagents, web search, and browser and computer use are switched off.

## Known Limits

- A Claude run can connect to a Unix socket outside the hidden folders. The folders were chosen on one Ubuntu computer,
  so another computer may keep a socket somewhere else.
- On NixOS, programs are found through `/run/current-system`, which is hidden, so Claude's Bash should be left without
  its programs there. This is untested.
- Claude's sandboxed Bash cannot read your home directory, so a tool installed there, such as through mise, does not
  run for Claude. Codex has no such limit, so compare the two with care on cases that run project tools.
- Codex can read any file that you can read, including this repository's case files and your installed skills. Its
  sandbox limits writes only, so a `none` or `base` run of Codex could find a copy of the skill. Check its commands when
  a baseline does unexpectedly well.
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
