# Tools for Evaluating and Improving Skills

All web pages were read on 2026-12-29. Apart from the promptfoo trial, nothing was installed and no model was run, so
claims about behaviour come from documentation or source.

Commits read: [promptfoo](https://github.com/promptfoo/promptfoo) `b6605ddad940b7768fcfae9a18258ca550fbaf2a` (tag
0.128.0), [GEPA](https://github.com/gepa-ai/gepa) `787d151907eaed16c68385b7e00fefbb2b8cf937`,
[skill-up](https://github.com/alibaba/skill-up) `eef465393b7575aff0a46e21cfce162984f5dab8`,
[Harbor](https://github.com/harbor-framework/harbor) `421c5f123bf34be9ed7f2611e11c5d6d361144d1`,
[skillgrade](https://github.com/mgechev/skillgrade) `ab2afd7c13e56c4bf9db173d68752a931cc8a400`,
[anthropics/skills](https://github.com/anthropics/skills) `719bc4d770751e89b8937629f83a2f87bcdef070`,
[Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai) `1b144d43a4719a8c9da02ded0a22fb4ab4cf9846`, and
[waza](https://github.com/microsoft/waza) `df7516cb`.

## Conclusions

These are judgements from the evidence below.

- Use plain promptfoo 0.128.0, pinned, as the measuring tool.
- GEPA measures nothing. It proposes wording from scores that your own code produces. Add it later, if at all.
- `claude plugin eval` is worth a cheap trial for questions about Claude alone.
- skill-up is the second tool worth watching. Its isolation mode needs API keys, so it fails that requirement today.

## Requirements by Tool

M means meets, P partly, and N does not. "eval" is `claude plugin eval`, and "creator" is Anthropic's skill-creator.

| Requirement | promptfoo | GEPA | eval | creator | skill-up | Harbor | skillgrade |
| -- | -- | -- | -- | -- | -- | -- | -- |
| Subscriptions only | M | P | M | M | P | M | P |
| Real agent runs | M | N (own code) | M | M | M | M | M |
| Detects a skill load | M (P on Codex) | N | M | P | N | N | N |
| With and without, old and new | M | N | P | M | P | P | P |
| Comparable runs | P | N | M | P | P | M | N |
| Both product families | M | N | N | N | M | M | P |
| Script and model grading | M | N | P | P | M | P | P |
| Proposes wording | P | M | N | M | P | N | N |
| Small to keep | P | P | M | P | P | N | P |
| User settings safe | P | N | M | N | N | M | N |

The evidence per tool:

- promptfoo: see [below](#plain-promptfoo). Its wording step, `promptfoo optimize`, tunes one prompt, not a skill
  folder ([command line](https://www.promptfoo.dev/docs/usage/command-line/)).
- GEPA: `src/gepa/core/adapter.py` leaves running and scoring to your adapter, and `src/gepa/adapters/` has no adapter
  for skills or coding agents.
- eval: [plugin evals](https://code.claude.com/docs/en/plugin-evals). Temporary home, working directory, and config, 3
  runs by default, a baseline without the plugin, a `tool_used` grader, no custom code grader, Claude only. Old against
  new takes two runs (an inference).
- creator: `skills/skill-creator/scripts/run_eval.py` uses `claude -p` in the user's config and tests triggering through
  a command stub, not a real skill. The [skills documentation](https://code.claude.com/docs/en/skills.md) describes
  with and without, and blind A/B.
- skill-up: `docs/guide/writing-evals.md` under "Credentials" and `internal/agent/isolated_home.go` (personal logins are
  not copied into an isolated home), and `docs/design/routing-canary.md` (no normalized activation assertion).
- Harbor: `src/harbor/agents/installed/claude_code.py` (lines 208-218 and 2356-2425, `CLAUDE_CODE_OAUTH_TOKEN`) and
  `codex.py` (lines 2141-2274, `auth.json`). It needs Docker and its own task format. No skill-load assertion was found.
- skillgrade: the model grader in `src/graders/index.ts` calls vendor APIs with keys (an ACP grader avoids this). The
  local provider passes the whole environment and `HOME`. `src/agents/codex.ts` uses `--full-auto` and reads
  `~/.codex/auth.json`.

Ruled out: waza (runs through the Copilot SDK), Inspect AI (`docs/agent-bridge.qmd`: model calls go through Inspect's
providers and keys), DeepEval and DSPy (they call models and do not drive coding agents), GEPA's `gskill`
(`src/gepa/gskill/` needs `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, and Docker), and OpenAI's
[eval-skills post](https://developers.openai.com/blog/eval-skills) (a `codex exec --json` pattern, not a tool).

Not examined: [skillEd](https://github.com/DeadHead04/skillEd) and
[skill-eval-harness](https://github.com/adewale/skill-eval-harness), both small projects.

## Project Facts

| Tool | License | Latest release | Language and size | Sends to its maker |
| -- | -- | -- | -- | -- |
| promptfoo | MIT | 0.128.0, 2026-12-13, about every 2 weeks | TypeScript, 72 dependencies and 17 optional | telemetry on by default |
| GEPA | MIT | v0.1.4, 2026-07-15; commits 2026-12-28 | Python, no core dependencies | not examined |
| eval | Claude Code terms | ships in Claude Code 2.1.269 and later | nothing to add | as Claude Code |
| skill-up | Apache-2.0 | v1.0.0, 2026-12-22 | Go binary | OpenTelemetry optional |
| Harbor | Apache-2.0 | v0.32.0, 2026-12-28 | Python 3.12+, many dependencies, Docker | PostHog, `HARBOR_TELEMETRY` |
| skillgrade | MIT | v0.5.0; commit 2026-10-11 | TypeScript, small | not examined |

OpenAI announced on 2026-03-09 that it would buy promptfoo, and said that promptfoo "will remain open source" and keep
supporting other providers ([post](https://www.promptfoo.dev/blog/promptfoo-joining-openai/)). Its telemetry
(`site/docs/configuration/telemetry.md`) sends no prompts or outputs, and `PROMPTFOO_DISABLE_TELEMETRY=1` turns it off.
promptfoo also loads `.env` from the current directory.

## Plain promptfoo

All `src/` and `site/` paths are at tag 0.128.0. The guide
[test agent skills](https://www.promptfoo.dev/docs/guides/test-agent-skills/) documents the two-version pattern.

### Whether a Skill Loads on Its Own

Both products can be tested by leaving the skill out of the prompt and asserting `skill-used` or `not-skill-used`.

- Claude (`anthropic:claude-agent-sdk`): project skills come from `working_dir/.claude/skills` with
  `setting_sources: ['project']` and `skills:`. A load is a `Skill` tool call only (`claude-agent-sdk.ts` 314-345), so
  a plain `Read` of `SKILL.md` does not count.
- Codex: project skills come from `working_dir/.agents/skills`. A load is inferred from a successful shell command that
  names the `SKILL.md` path (`openai/codexSkillMetadata.ts`, source `heuristic`). A mere `ls` counts, and a load with
  no command would be missed (the second point is an inference). The app-server provider records it too
  (`codex-app-server.ts` 3264-3282).
- What the product listed, a name alone or with a description, is not visible to promptfoo (an inference; no such field
  was found). You set it and compare load rates. Claude: `skillOverrides` `name-only` or `on`, with a listing budget of
  1% of context ([skills](https://code.claude.com/docs/en/skills.md)). Codex: since 0.176.0, descriptions are left out
  by default, and `features.omit_skill_descriptions = false` restores them
  ([build skills](https://learn.chatgpt.com/docs/build-skills.md)). The app-server provider passes it through
  `cli_config`.

### What a Harness Needs and promptfoo 0.128.0 Gives

| Need | State in 0.128.0 | How to close it |
| -- | -- | -- |
| Environment allowlist | Claude: open (`claude-agent-sdk.ts` 1483-1500). Codex app-server: closed | Start promptfoo through `env -i`; app-server `inherit_process_env: false` (default) |
| Neutral workspace | Partly | `copy_working_dir`, with `TMPDIR` setting the place; the name stays `promptfoo-workspace-*` |
| Evidence before deletion, and errored attempts | Open: no assertions on error (`runEval.ts` 1039) | A JavaScript assertion saves files from `metadata.workingDir`; errored runs lose theirs |
| Writes outside the workspace | Partly | An assertion over `metadata.toolCalls`; Claude `sandbox`, Codex `sandbox_mode: workspace-write` |
| Spend ceiling for a whole run | Open | Claude `max_budget_usd` per call; `turn_timeout_ms`; a wrapper that caps cases times repeats |
| Human review | Partly closed | Web UI ratings and comments, kept and exported |
| Pass rule for a test | Closed | Test `threshold` with assertion weights, or `assertScoringFunction` |
| One config per fixture | Closed, from source | `test.options.working_dir` overrides the provider's (`runEval.ts` 252-261), or a variable |

### Which Codex Provider

- `openai:codex-sdk` accepts Codex SDK `>=0.156.1 <0.173.0` (`codex-sdk.ts:609`). Main at `15b41af8` allows
  `<0.179.0`, still short of 0.180.0. `codex_path_override` with `skip_codex_version_check: true` might point it at the
  installed CLI (untested). An SDK pinned below 0.173.0 would test an older Codex that still lists descriptions.
- `openai:codex-app-server` runs `codex` from `PATH` with no version pin (`codex-app-server.ts:1805`). Its protocol is
  marked experimental. It is the provider to pick.
- `exec:` with `codex exec --json` also avoids the version limit, but cannot set `skillCalls`, so it would need a
  custom provider that parses events.
- `copy_working_dir` is not in the app-server's strict config schema. Setting it in `defaultTest.options` works.

### Grading by a Model Without an API Key

- Use `agent-rubric` with `provider:` set to `anthropic:claude-agent-sdk` (`apiKeyRequired: false`) or
  `openai:codex-app-server`. Its default is `openai:codex-sdk`, which hits the version limit
  (`model-graded/agent-rubric.md` 43-55). `llm-rubric` also accepts an agent provider (`llm-rubric.md:29`).
- Do not use `anthropic:messages` with `apiKeyRequired: false`, although the documentation suggests it. It reads the
  OAuth token from `~/.claude/.credentials.json` and calls the API posing as Claude Code
  (`src/providers/anthropic/claudeCodeAuth.ts`). In my judgement, that goes against Anthropic's OAuth terms.

## The promptfoo Trial

Measured on 2026-12-29 with promptfoo 0.128.0, Claude Agent SDK 0.3.358 with Claude Code 2.1.358
(`claude-sonnet-5-5`), and Codex CLI 0.180.0 (`gpt-6.2-sol`, medium effort), on subscriptions only. The trial used 10
of the 12 agreed runs: round 1 had 5 task runs, and round 2 had 3 task runs and 2 grading runs. The skill was
`writing-changelogs` with four neighbours. The setup that followed is in
[`evaluations/`](../../../evaluations/README.md).

What worked:

- Both products logged in by subscription under `env -i`, with no API key.
- Loading was detected on both: Claude by its `Skill` tool call, Codex by a successful command that names
  `.agents/skills/<name>/SKILL.md`. Should-load passed in 5 of 5 runs and should-not-load in 3 of 3. In one, Codex
  loaded `git-commits-and-recovery` instead, which was right.
- Each run got its own project copy, removed afterwards. The originals stayed unchanged, with three runs in parallel
  too.
- `cli_config.features.omit_skill_descriptions` switched Codex between names only and descriptions.
- `agent-rubric` with Claude as the grader opened the files in the run's copy. A true statement passed and a
  deliberately false one failed, both with a correct reason.
- None of my own skills, instructions, or MCP servers reached Claude, as the saved sessions showed. For Codex,
  `codex debug prompt-input` showed only its four system skills and the test skills.

Settings that a setup needs:

- `copy_working_dir` goes in `defaultTest.options`, because the Codex provider rejects it. `working_dir: '{{variable}}'`
  in the provider works.
- Claude needs `settings: {disableBundledSkills: true, autoMemoryEnabled: false}`. Without it, 16 built-in skills were
  listed too. One, `plugin-authoring`, stays.
- Claude needs `persist_session: false`, or each run leaves a session under the Claude config folder's `projects/`. The
  two grading runs that used it left none.
- promptfoo records only the last model call of a Codex run, so tokens and cost come out too low: 23,134 recorded
  against 101,188 real in one run. The full numbers are in `response.raw`, `tokenUsage.total`.
- Text variables lose a newline at the end.
- Give each product a project with only its own skill folder. Codex listed the files in `.claude/skills` while it
  searched.
- Results hold full local paths with the user name, so raw results must not go into a public repository.
- Codex loading is read from commands. A command such as `cat .agents/skills/*/SKILL.md` would not count, and a search
  inside one named `SKILL.md` would (read in the source, not tried). Read the log of a surprising result.

A run took 12,000 to 46,000 tokens and 6 to 14 seconds on Claude, and 70,000 to 103,000 tokens (about 88% cached) and
12 to 24 seconds on Codex.

## GEPA

- An adapter supplies `evaluate()` and `make_reflective_dataset()`, and a candidate is `dict[str, str]`
  (`src/gepa/core/adapter.py`).
- The proposer can be any `(str) -> str`. The guide `docs/docs/guides/claude-cli-as-proposer.md` wraps `claude -p`
  "with no API key required". `codex exec` is not mentioned; a wrapper should work (an inference).
- The default reflection model is a LiteLLM model that needs an API key.
- Budget: `README.md:371` says 100 to 500 evaluations. The skill `gepa-optimize-anything` asks for `max_evals` of at
  least 15 to 20 times the validation set size. The paper ([arXiv 2507.19457v2](https://arxiv.org/abs/2507.19457),
  Table 1) used 1,839 to 7,051 rollouts.
- Against overfitting, a separate validation set picks candidates and a test set only reports. The documentation warns
  about selection bias and reward hacking, and stochastic evaluations default to one sample.

At 20 behaviour cases, one product, and one run each, a search costs about 300 to 400 agent runs. That is affordable
only for one important skill at a time, after the measurement is trusted.

Nothing connects GEPA to promptfoo out of the box. A Python adapter would write the candidate `SKILL.md` into the
fixture, run `promptfoo eval --no-cache -o results.json`, and return each case's score, with the grader's reasons and
`skillCalls` as side information, and `reflection_lm` would wrap `claude -p`. My guess is 100 to 150 lines. Keep a set
of cases that GEPA never sees, and read every proposed change before taking it.

## Subscription Terms

Anthropic:

- [Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance): limits "assume ordinary, individual
  usage of Claude Code and the Agent SDK". OAuth is "designed to support ordinary use of Claude Code and other native
  Anthropic applications". "Developers building products or services ... including those using the Agent SDK, should
  use API key authentication". Third parties may not "route requests through Free, Pro, Max, or Ultra plan credentials
  on behalf of their users". The page does not stop "an end user from signing in to the unmodified Claude Code binary
  with their own Claude subscription".
- [Help article 15036540](https://support.claude.com/en/articles/15036540), update of 2026-10-07: "the Claude Agent SDK
  and `claude -p` still draw from your subscription limits."
- [Consumer terms](https://www.anthropic.com/legal/consumer-terms) section 3 bans automated access "except ... where we
  otherwise explicitly permit it". I read the two pages above as that permission for local scripted use.
- [Headless](https://code.claude.com/docs/en/headless): `--bare` "doesn't use your subscription login" and "will become
  the default for `-p` in a future release". This is a risk for any scripted setup.

OpenAI:

- [Non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode): "`codex exec` reuses saved CLI
  authentication by default." "API keys are the right default for automation". The page warns against using a saved
  login in CI for public or open-source repositories, which concerns CI and not local runs.
- [EU terms of use](https://openai.com/policies/eu-terms-of-use/) (2026-01-16) ban "Automatically or programmatically
  extracting data or Output", account sharing, and getting around rate limits.
- No official OpenAI statement was found about third-party tools that use a ChatGPT plan through the Codex SDK or app
  server.
