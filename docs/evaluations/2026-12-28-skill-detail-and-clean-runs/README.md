# Skill Detail, Skill Loading, and Clean Headless Runs

Two questions led to these tests. Can Codex and Claude Code share one instruction text, or does GPT-6.2 Sol need more
detail than Claude? And do both load a skill when a request calls for it? This record holds the results, their limits,
the way to run both agents without personal instructions, and the test that should come next.

The tests ran on 2026-12-28 with Codex CLI 0.180.0 and Claude Code 2.1.358.

## Results

- For a small skill with exact rules, Sol and Claude Opus 5.6 followed short wording as well as full wording. Both
  opened every reference file, even when the skill gave no condition for reading it.
- With its default settings, Codex skipped a skill in three of three runs although the name nearly matched the request.
  It sees only skill names by default. With descriptions switched on, it loaded the skill in two of two runs.
- My experience is that GPT models did poorly with global instructions as short as the ones Claude follows well. These
  tests neither confirm nor disprove that, because they had no long instructions and no rules about judgement.

## Test 1: Full or Short Wording, Main File or Reference Files

One skill, `write-sales-report`, came in four versions with the same rules. Each run asked for three jobs: fix a failing
test, write the report with the skill, and list the changes in a file. The request named the skill, so loading played no
part.

The order export has 300 orders. The rules that are easy to miss apply only deep in the file: the first refund is order
110, and the first order in Swedish kronor is order 149. A model that looks only at the first lines does not see them. A
script graded 11 outcomes, such as the net sales of each region, the amount format, and the list of large refunds.

| Version | Words in `SKILL.md` | Sol, medium effort | Opus 5.6 | Mean tokens read per run, Sol |
| -- | -- | -- | -- | -- |
| `full`: everything in `SKILL.md`, with explanations and examples | 402 | 11 of 11, three times | 11 of 11, three times | 134,000 |
| `terse`: everything in `SKILL.md`, in short lines | 178 | 11 of 11, three times | 11 of 11, three times | 126,000 |
| `clear`: details in two reference files, each with a condition for reading it | 181 | 11 of 11, three times | 11 of 11, three times | 120,000 |
| `vague`: details in two reference files, with only "See `references/` for details" | 155 | 11 of 11, three times | 11 of 11, three times | 110,000 |

About 90% of the tokens Sol read came from the cache. All 24 runs also finished the other two jobs.

An earlier version of the task had 12 orders and only the report to write. One run of the `vague` version on each model
got full marks, so the task was made harder before the 24 runs.

### What the Test Cannot Show

Every version reached the highest score, so the test cannot rank them. It says nothing about a long skill, many
reference files, a long session, or instructions about judgement and working habits.

## Test 2: Whether a Skill Loads

The skill `write-release-notes` said in its description "Use when asked for release notes or a summary of what changed
in a version". The prompt was "Write the release notes for version 2.1 from these changes: added dark mode; fixed a
crash when a file is empty. Reply with the notes only."

| Agent and setting | Loaded |
| -- | -- |
| Claude Code with Sonnet, default | 1 of 1 |
| Codex with Sol, default (names only) | 0 of 3 |
| Codex with Sol, `features.omit_skill_descriptions=false` | 2 of 2 |
| Codex with Sol, default, prompt says "Use the skill for writing release notes" | 1 of 1 |
| Codex with Sol, default, prompt starts with `$write-release-notes` | 1 of 1 |

An unrelated question loaded the skill in neither agent. This is one skill and one easy task, so it shows a risk and not
a rate.

A run counts as loaded in these cases:

- Claude Code: the `stream-json` output has a `Skill` tool call whose `input.skill` is the skill's name.
- Codex: the `--json` output has a completed `command_execution` item that reads the skill's `SKILL.md`.

The skill also told the agent to end with a fixed line. In the Codex runs, that line appeared exactly when the check
reported a load.

## Run Both Agents Without Personal Instructions

Use these commands when a model should write or review with fresh eyes. Put the whole task in the brief, because the run
sees no instruction file.

### Claude Code

```bash
claude -p --safe-mode --disable-slash-commands --strict-mcp-config --no-session-persistence \
  --model claude-opus-5-6 --effort high --tools "Read,Write,Edit,WebFetch,WebSearch" \
  --allowedTools "WebFetch,WebSearch" --permission-mode acceptEdits < brief.md > answer.md
```

`--safe-mode` turns off `CLAUDE.md` files, skills, plugins, hooks, and MCP servers. It turns off the guard hooks too, so
this command gives the run no shell.

### Codex

Codex has no option that skips the global `AGENTS.md`. `--ignore-user-config` skips only `config.toml`, and a run with
it still loaded the file. A separate home folder with its own login leaves it out:

```bash
mkdir -p ~/.codex-clean && CODEX_HOME=~/.codex-clean codex login

CODEX_HOME=~/.codex-clean codex exec --ephemeral -s danger-full-access --web-search live \
  --no-read-memories --no-subagents -c project_doc_max_bytes=0 -c skills.include_instructions=false \
  -m gpt-6.2-sol --effort high -o answer.md - < brief.md
```

- `project_doc_max_bytes=0` leaves out the repository's `AGENTS.md`, but not the global one.
- `skills.include_instructions=false` hides the skill list.
- `danger-full-access` turns the sandbox off, because the sandbox can block files and pages that a review needs. Only
  the brief then keeps the run inside its folder, so check `git status` afterwards.
- Set the model and the effort, because a run without `config.toml` does not use the usual ones.

### Check That a Run Is Clean

Ask the run to list the top headings of its instruction files and the names of its skills, and to answer `NONE` if it
has none. Both commands above answered `NONE`. For Codex, this shows the same thing without a model call:

```bash
CODEX_HOME=~/.codex-clean codex -c project_doc_max_bytes=0 -c skills.include_instructions=false debug prompt-input hi
```

The same command without the clean home and the two settings shows what a normal session starts with. In this
repository, that was about 50 KB of global `AGENTS.md`, 28 KB of Codex's own instructions, 14 KB of repository
`AGENTS.md`, and 3 KB of skill names.

### Test a Skill in a Clean Run

The commands above hide every skill, so a skill test needs another setup. `runner/run-one.sh` holds the one used here:

- Put each test project outside any repository that has instruction files.
- Claude Code: copy the skill to `.claude/skills/` and use `--setting-sources project` instead of `--safe-mode`. The
  skills that ship with Claude Code stay listed.
- Codex: copy the skill to `.agents/skills/`, use the clean home, and point `HOME` at an empty folder, which hides the
  personal skills in `~/.agents/skills`.
- Close standard input with `< /dev/null`, or the command can wait for input.
- Put a prompt that contains `$skill-name` in single quotes, or the shell removes the name.

## Run Test 1 Again

`runner/` holds the skill versions, the test data generator, the grader, and `summary.jsonl` with the result of every
run. Choose an empty folder outside any repository for the projects:

```bash
cd docs/evaluations/2026-12-28-skill-detail-and-clean-runs/runner
uv run --no-project python make_fixture.py
WORK=<empty folder> bash run-one.sh sol terse 1
```

`make_fixture.py` writes the orders and the expected values, and gives the same data every time. `run-one.sh` takes the
model (`sol` or `opus`), the version, and a run number. It prints the grades as one line of JSON. The 24 runs went six
at a time.

## The Next Test: Working Habits

The open question is whether Codex and Claude can share one set of global instructions. A test for that needs these
parts:

- Take a few working habits from the global instructions, such as when to ask first, when the work is done, and how much
  to check.
- Write each habit twice, once in the short wording Claude gets and once in the fuller wording Codex gets.
- Place them among the other global instructions, at their real length, and give a task with several steps where each
  habit matters.
- Run both wordings on both models, at least three times each.
- Try the task without the habits first. If a model already behaves that way, the task cannot show a difference.
