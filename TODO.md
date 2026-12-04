# Skills Future Work

The backlog for the skills in this repository, including candidate sources not yet evaluated. Roughly high
priority first; settled and low-priority entries sit at the bottom. An entry leaves this file once it is done,
handled elsewhere, or stale; Git history keeps it, and anything a later reader needs moves to its durable home
first.

Reviews are recorded in the author's private configuration repository, which also deploys the skills: the
completed 2026-09 review in its `docs/evaluations/skills/2026-09-shared-skill-review.md`, and the restored
embedded skills' campaign in `docs/evaluations/skills/2026-09-16-embedded-skill-review-ledger.md`. References
below to "agent-setup" name that repository. Archived reviews still deferred are the rows marked "Review is
deferred" in `archived/README.md` on the `archived` branch.

## Description and Prose Pass Ledger

Every skill gets two passes: `writing-skill-descriptions` on its description, and `writing-for-agents` over the
whole package. These skills have no recorded pass. Give each one both passes at its next change, as `AGENTS.md`
requires, and remove it from this list in the same commit. A mechanical sweep that only renames another skill
does not count as a skill's next change.

- development: `c-cpp-style`, `c-cpp-testing`, `rust-async`, `rust-error-handling`, `rust-style`, `rust-testing`,
  `rust-unix-processes`;
- embedded Linux: `linux-kernel-development`, `linux-userspace-device-access`;
- engineering: `architecture-styles`, `system-design`;
- reverse engineering: every skill in `reverse-engineering/`;
- review: `architecture-review`, `change-review`, `plan-review`;
- UI and UX: `accessibility-engineering`, `cli-ui-ux`, `usability-engineering`;
- writing: `markdown-rewrap-and-checks`, `mermaid-diagrams`, `writing-for-agents`;
- other: `age-encryption`, `autopilot-run`, `deep-research`, `sops-secrets`.

The recorded passes are in this entry's table, as it stood at `e833a81`.

A skill that produces documents also gets judged against the intent of the 2026-09-28 writing refresh: noise is
judged in context, the reader does not share the writer's knowledge, and every document the skill produces goes
through `writing-documentation` and the `plain-language-writing` reader-ready pass. An instruction to annotate
sources or status "throughout" turns into per-sentence noise; carry status in the document's structure instead,
as `writing-specs` and `technical-design` do.

## CI/CD Skill

Build a general CI/CD skill covering GitHub Actions and GitLab CI; the user needs it soon (decided 2026-11-18).
Intended scope on both platforms: pipeline structure, matrix and cache design, self-hosted runners, reusable
workflows and templates, environments and deployment gates, secrets, artifact retention, and each platform's
expression or rules language. `code-hosting/github-ops/references/actions-basics.md` stays a short orientation and
points to the new skill rather than growing into a reference manual.

Write independently from primary sources: `netresearch/github-project-skill` uses CC-BY-SA-4.0 for prose
despite MIT for scripts and assets, so its prose cannot be lifted into this MIT repository.

[wshobson/agents `plugins/cicd-automation`](https://github.com/wshobson/agents/tree/c96b5f6552dba32e4492307493ee613581430715/plugins/cicd-automation)
(MIT, read 2026-11-26) is usable only as a topic checklist, because its examples fail against the GitHub and
GitLab docs. They pin actions to mutable tags, deploy with long-lived cloud keys, and gate GitLab jobs with the
deprecated `only`/`except`. They treat a `when: manual` job as a blocking gate, though it defaults to
`allow_failure: true`, and read `needs.<job>.outputs` without listing that job in `needs`. Its five agents are
personas with no checkable content. Facts the skill needs that the source lacks:

- GitHub gives runs from untrusted triggers, such as `pull_request_target`, read-only access to default-branch
  caches unless a job declares a write-capable `cache-mode`.
- Required reviewers on environments work only in public repositories on the Free, Pro, and Team plans.
- New GitLab CI/CD variables default to Masked visibility since GitLab 18.3.
- GitLab can key a cache on lockfiles with `cache:key:files` and fall back with `fallback_keys`.

## Skills That Do Not Load When Needed

Some skills stay unloaded on work they cover. Each part below has its own measurement or fix.

### `writing-skill-descriptions` Misses Descriptions Inside a Larger Change

The user reports that `writing-skill-descriptions` usually loads on its own, but not always. A datapoint from
2026-11-16: while proposing a change to `cli-ui-ux` that included a broader description, the agent drafted the
new description in its proposal without loading the skill, and loaded it only after the user asked. The miss
happened before `skill-forge` was loaded, so `skill-forge`'s own pointer to this skill could not help. The
description names drafting and revising a description, but not a description changed as one part of a wider
skill edit or proposal. Tune the wording for that branch, then measure it with the skill's own trigger method:
realistic skill-change requests that include a description, against near misses such as editing a skill body.

### Skills for Work Users Rarely Name

Three skills describe work a user rarely names: `systematic-debugging`, `repo-setup` (then `repo-management`), and
`test-engineering`. The first two were among the 13 descriptions the 2026-09 audit rewrote to carry activation clauses
(agent-setup's `docs/evaluations/skills/2026-09-07-skill-description-audit.md`). `test-engineering` and `python-testing`
got `Use when` clauses on 2026-09-06. That came after a session wrote pytest tests without loading either skill and
committed four defects that their rules name (agent-setup's `docs/findings/skill-discovery-limits.md`).

Usage from 2026-10-08 to 2026-11-16 (`docs/evaluations/2026-11-16-skill-usage.md`): agents loaded
`systematic-debugging` three times, `repo-setup` five times and `python-testing` 21 times on their own. No agent
loaded `test-engineering`; the user typed all six of its loads. Five direct-tier skills never loaded at all:
`context-compression`, `domain-modeling`, `git-history-investigation`, `github-ops`, and `writing-specs`.

Record the next session that writes or fixes tests without being told to load a skill: whether the test skills were
listed and whether they loaded unprompted. A skill that appears only after a deploy does not count. If one of the
three still does not activate on work it covers, move its behavior into the agents' always-loaded rules in
agent-setup instead of editing its description again. `AGENTS.md` states the reason: no wording repairs a skill for
a moment nobody verbalizes.

The user moved `context-compression`, `domain-modeling`, `writing-specs` (agent-setup `aab1bb2a`), and
`git-history-investigation` (agent-setup `2038566c`) to the lazy tier. `github-ops` stays direct with its
description unchanged: in headless main sessions it loads on every substantive GitHub request, and a revised
description scored no better (`docs/evaluations/2026-11-16-github-and-history-triggers.md`). Short questions such
as "did the latest run pass?" still rarely load it.

## Pre-commit Stash Wipes Parallel Subagents' Edits

Find a fix, in any repository, for commits that lose edits other agents are making in the same working tree.
On 2026-11-16 the main session committed one batch of a dash pass while three subagents were still editing.
pre-commit stashes every unstaged change before its hooks run and restores the stash afterwards. One
subagent's edits made inside that window vanished twice, and a hook reported "files were modified by this hook"
for changes it never made.

The configuration cannot turn this off. In pre-commit 4.6.2, `pre_commit/commands/run.py` sets
`stash = not args.all_files and not args.files`, so a hook run from `git commit` always stashes, and no
`.pre-commit-config.yaml` key reaches that flag. Whether prek, the Rust reimplementation, offers a no-stash mode
is unknown; it is installed through mise but has no version set. Candidate fixes, none tried yet:

- give each editing subagent its own worktree, as guidance in `dispatching-subagents` and the agents' rules;
- a git hook wrapper that runs `pre-commit run --files <staged paths>`, which skips the stash but checks the
  working-tree content rather than the staged content, so it can pass a commit whose staged version would fail;
- a no-stash mode in prek, if one exists.

Until then, the session memory rule is to make no commit while subagents edit the same tree.

## `repo-setup` editorconfig-checker 4 Not Yet Taken

The template pins the wrapper `editorconfig-checker.python` at 3.11.1, its latest release, which runs checker 3.
Upstream 4.0.0 renames the binary from `ec` to `editorconfig-checker`, stops finding `.ecrc` by default, and fails
Latin-1 files under `charset=utf-8`. The wrapper's `main` branch already changes the hook's entry. Bump when the
wrapper tags a 4.x release, and check the template's `.editorconfig` against it.

## Risk Scan for Third-Party Skills

Vet an upstream skill for risky code before adopting, adapting or re-pinning it. Raised 2026-10-10 by a
session that evaluated [Skills-Manager](https://github.com/jiweiyeah/Skills-Manager) (v2.2.0, commit
`bc3c8bd`, MIT) and rejected it as a tool: it has no lockfile, deploys symlinks and hard-codes Claude Code's
skills path. Its pre-install risk scan, in `crates/core/src/services/risk/`, is the pattern worth keeping:

- It parses the code blocks out of a skill's Markdown and its scripts.
- It matches them against rules such as `curl | sh`, remote fetches and credential reads.
- When the rules find nothing but the skill does contain code, it sends the skill to an LLM for a second
  review.
- It caches each result per skill revision.

Here it would run on an upstream skill before its material is adapted into this repository. The same scan
would also serve the pin-time gate in agent-setup, which deploys third-party skills pinned by commit.

Write an independent implementation with rules that fit our own sources. MIT would allow copying the upstream
rules, but the set is small, and borrowing the pattern avoids the dependency. Keep the LLM step out of
`just check`, because each run costs a model call.

## Model Evaluations

agent-setup builds the evaluation harness, `agent-eval-tool` in `src/tools/agent-eval-tool/`, that will run this
repository's eval cases. Check its progress whenever
evaluation work starts here, and at least monthly, in the status line of
`docs/plans/evaluation/skill-evaluation-redesign.md` there. Once the harness runs, move this repository's
evaluations onto it and stop running them by hand.

Each evaluation below waits for allowance and a decision, and moves onto that harness once it runs.

### `prompt-debugging`

`prompt-debugging` (renamed from `prompt-optimizer` on 2026-09-28) is `Ready` on static review, with its model
behavior unmeasured; its workflow and fixtures derive from observed failures, but it has not been exercised as a
skill (deferred to protect the weekly Codex allowance). When allowance and a decision justify it:

- Run the seven package cases in Claude Code and Codex with the skill supplied explicitly; require correct
  layer classification before judging the proposed repair.
- Compare with no skill on denied candidate reads, future-turn leakage, and over-compliance — the cases that
  establish whether it prevents prompt edits the base model would otherwise make.
- Test discovery without naming the skill: observed prompt failure, prompt-revision comparison, new-prompt
  authoring, static prompt review, repository instruction maintenance, and Agent Skill authoring.
- Inspect traces for preflight, fixture-before-prompt ordering, one-hypothesis repair, and budget stops; a
  correct final diff fails if the trace edited before preserving the failure.
- Report token and allowance use from a first run before expanding to a full matrix or repetitions.

### `context-compression`

The independently written `context-compression` replacement has durable fixtures and static validation; its
model evaluation is deferred to protect the weekly allowance. When allowance and a decision justify it:

- Run the six package cases on one client first, comparing with no skill and, where useful, the
  [original semantic-compression skill](https://github.com/can1357/oh-my-pi/blob/a1a07fa9e13073e1f48c5422e76e2aac5b524b49/.omp/skills/semantic-compression/SKILL.md)
  at the pinned upstream commit.
- Treat any changed negation, authority, alternative, condition, quantity, chronology, attribution, uncertainty,
  or exact identifier as a fatal failure regardless of aggregate quality.
- Require visible deletion of safe scaffolding in `safe-grammar-deletion`; check `superseded-state` for
  additive-summary failure (only one decision current, the rejected alternative and its rationale still
  legible).
- Measure the target model's actual input tokens when exposed; otherwise label word/character counts as
  proxies.
- Add a second client only if the first run supports deployment confidence or exposes a model-specific
  uncertainty; report live allowance before repetitions.

### `skill-forge`

`skill-forge`, including its review mode, which absorbed `skill-review` on 2026-09-28, shipped with static review
only, and its plan closed with the model runs still deferred. The 2026-09-04 refresh left it `Ready` on static
review, with its model behavior unmeasured: no baseline or candidate run.

Also check `skill-forge` against Anthropic's official `skill-creator` plugin, including the assets that ship beside
the skill: its agents and its evaluation pipeline, which could improve this repository's authoring and evaluation
setup. Source: <https://github.com/anthropics/claude-plugins-official/tree/main/plugins/skill-creator/skills/skill-creator>.
`skill-forge`'s `ATTRIBUTIONS.md` already credits the plugin's skill at `fa59bc9037741ecfa131aa27938272605710d7b2`
for ideas only; the agents and the pipeline have not been evaluated. Weigh the pipeline against agent-setup's
evaluation harness (above). The plugin is `Apache-2.0`, so adapting material brings that license's obligations.
Raised 2026-10-11.

### `usability-engineering` Eval Gaps

The `ui-ux-design/usability-engineering` evaluation (`docs/evaluations/2026-11-16-usability-skill.md`) has no case for
review mode, the holistic review, or a voice interface, and ran once per model on one client. Add
a case for each, built on fixtures unlike the existing five, and rerun with at least two repetitions. While
there, make `evals/grade.py` ignore a report that says it gives no score.

### `accessibility-engineering` Eval Gaps

The `ui-ux-design/accessibility-engineering` evaluation (`docs/evaluations/2026-11-16-accessibility-skill.md`) has no
case for review mode, the quick check and its 300-word cap, a target the user sets at AAA, a document or
native app under EN 301 549 clauses 10 and 11, or a clean page where the agent finds no failure and must still
refuse to write "conforms". It ran once per model on one client. Add a case for each, such as a review of a diff
that adds a sticky header and a 20-pixel icon button, and rerun with at least two repetitions. The description
has no trigger for contrast, alt text, ARIA, or a procurement conformance report (VPAT); add one only if a
trigger evaluation shows misses.

## Re-review the Retired Brooks Skills

The six `brooks-*` skills under `code-health/` are vendored from brooks-lint and no longer deployed, while the
pipeline's own skills are defined first; `project-quality` now owns whole-project quality. Decide for each whether to
keep, rewrite, or archive it. Their overlaps: `brooks-health` and `project-quality` answer the same requests;
`brooks-sweep` fixes autonomously after one consent, against `project-quality`'s approved-findings fix; and
`brooks-audit`'s onboarding tour overlaps the newcomer walkthrough. Their reports compute 100-point health scores in
prose, which the repository's report shape rules out. If a skill is kept, move that arithmetic into a script per
package with the tables as its data, and move `brooks-debt`'s pain-times-spread bands and `brooks-health`'s finding
caps into the same script.

## Repair the Context Documents Skills

`docs/evaluations/2026-11-18-context-docs-skills-review.md` rates `agents-context-docs` and
`context-architecture` `not ready`. Both skills are repaired from its findings: search findability beside
routes, must-follow rules in files the client loads by itself, a current loading reference with Codex, and
boundary and goals slots in the template for the always-loaded instruction file (the `AGENTS.md` or `CLAUDE.md` an
agent loads in every session). Whether the search-findability rules raise how often agents reach the right document is
unmeasured. Open work:

- Re-review both skills against the record's controlled comparison, which hit its ceiling: in a small repository every
  route and search condition reached the document. Aim for `Ready` with its unmeasured behavior named, at most. A harder
  follow-up, with a task the always-loaded file has no route for or a larger document set, is optional and needs the
  user's go-ahead for its runs.
- Compare both agents' rate of reads routed from the always-loaded file before and after agent-setup's routing rule
  ("Instruction Routes" in the global rules; agent-setup `84964278` and `4ab748c5`, live from 2026-11-18 16:20
  +02:00). Run it once at least 100 discovered first reads per agent follow that time, with the same mining
  method as the record.

## Gaps in Existing Skills

Each part is missing material in a skill that exists, with the sources to fill it from.

### Crypto and FIPS Depth for the Yocto Security Set

`yocto-security-hardening` routes to `meta-wolfssl` as the FIPS-capable option and states its GPL-2.0/commercial
split, but **it cannot answer "how do I ship FIPS-validated crypto"** beyond that pointer. A real treatment
needs the certificate scope, the validated module versions the layer targets, and the module boundary a
compliance-evidence package must reflect — all unverified. This is the only substantive gap left in the
three-skill set (otherwise complete as of 2026-09-08).

Placement leans toward `yocto-vulnerability-management`, which now carries the CRA provisions (Annex I SBOM,
support period), so a validated module's certificate and boundary sit closer to its compliance-evidence
material than to hardening's configure-and-verify lane. Decide placement as part of the research pass.

Related and unfinished: post-quantum crypto has no upstream answer either; the two Yocto-native candidates
(`meta-oqs`, `meta-quantum-safe`) are both self-described as experimental and never compared.

### Better Sources for Testing Timing and Interrupts in MCU Firmware

The C and C++ testing skill's advice on testing MCU timing, interrupt handlers, and concurrency rests on thin
evidence. Section 6.4 of `docs/evaluations/2026-11-23-c-cpp-embedded-sources/c-cpp-testing.md` holds what exists. Only
the fake clock and the directly called time callback have an expert source, Grenning's free conference paper (PDF page
17). Calling an interrupt service routine from a test, register-level fakes for interrupt state, and the limits of host
tests are inference or come from one low-authority article. Find primary or expert sources: Grenning's and Feathers'
books, vendor application notes from ST, NXP, Nordic, TI, or Microchip, RTOS test documentation, and published talks.
Then mark each piece of the skill's advice with its source, or drop the piece that no source supports.

### Worked Example for `test-engineering`

`test-engineering` has no worked example: its strategy reference teaches by rule alone, and its deliverable template
is an empty skeleton. Take the example from a real testing engagement, never an invented one, because an invented
example shows the format without showing the method works on a real system. When such an engagement happens, carry
one behavior through risk, level, size, oracle, taxonomy sweep, and non-goal, in about 25 lines in
`references/test-strategy.md`. Public `test-engineer` skills have no worked example to borrow either.

### Testing Bar: Remaining Review Findings

A read-only Codex review of the testing bar on 2026-12-04 (`codex exec`, Codex CLI 0.172.0) raised nine findings. Its
first four landed in `685fbb7`; these five remain. Each closes when the named skill carries the fix.

- "Costs something" still admits a cheap failure with an expensive test, such as a snapshot of cosmetic help text,
  and "drive the whole path end to end for anything a user runs or calls" in `coding-standards`'
  `references/testing-standards.md` can demand an end-to-end test an existing check already covers. Proposed rule:
  name the plausible defect, its consequence, and the evidence the test adds; use the cheapest reliable check; add a
  higher-level test only for a distinct wiring, deployment, or consumer failure. Cosmetic output is a target only when
  a consumer relies on it or the project requires it.
- A property-based test or fuzz target does not replace every example: a round-trip property passes when encoder and
  decoder share the same wrong format, and a crash-only fuzz target misses wrong decoding. Keep known regressions,
  compatibility fixtures, and consequential boundaries as explicit cases unless the generated check reaches them with
  the right expected result (`testing-standards.md`, `test-strategy.md`, `rust-testing`'s round-trip example).
- The language skills: `rust-testing` sets a CI line-coverage floor regardless of project policy; make it conditional.
  `c-cpp-testing` requires a test for every new seam and a regression test for every fuzz crash; require a behavior
  that depends on the seam, and one reproducible check per distinct defect. `python-testing` could add "keep a
  parametrized case only when it exercises a distinct failure or preserves a known regression".
- `project-quality`'s `references/quality-checks.md` asks whether a regression "would fail a test or check", which a
  general test command answers without exercising the failure. Ask instead for one consequential mistake in the
  typical change and the existing pre-release check that would catch it.
- The `ATTRIBUTIONS.md` entries of `coding-standards`, `test-engineering` and `test-driven-development` credit Shore,
  QuickCheck, and Beck with stronger prescriptions than those sources make. Credit Shore for failing early,
  QuickCheck for generated property checks, and Beck for listing and sequencing test scenarios, and label the
  test-omission rule and the scenario gate as this repository's decisions.

### `skill-forge`: Review Findings

A read-only Codex review of `skill-forge` on 2026-12-04 (`codex exec`, Codex CLI 0.172.0) raised these. Each closes
when the package carries the fix, with a test for each script change.

- The rubric gives `Ready` when no Must fix finding is open, while an unperformed validator is only reported, so an
  unchecked package can earn the same verdict as a checked one. Record each applicable hard gate as passed, failed, or
  unverified, and allow `Ready` only when every one passed. Use the target repository's validation recipe when it has
  one.
- In a self-evaluation the evaluated arm receives the candidate's package path, and the package's `evals/*.json` hold
  the prompts and expected outcomes. `references/full-evaluation.md` should require the harness to deny every arm
  grader-only material, including copies inside the candidate, and to prove it with a read probe before the first run.
- `scripts/quick-validate.py` rejects only a literal `..`, so a symlink that resolves outside the package passes. It
  also ignores angle-bracket link destinations, scans only `SKILL.md`, reads YAML `null` as the string `"None"` for
  author and license, and misses the `<current-author>` placeholder from `assets/ATTRIBUTIONS.template.md`.
- `scripts/init-skill.py` writes the author unquoted, so a value such as `Docs: Platform` breaks the frontmatter. It
  creates the directory before writing, so a failed write leaves a partial scaffold that blocks a retry.
- No step covers renaming, splitting, merging, or retiring a skill: inventory callers, sibling dependencies, routing
  cases, and provenance, map every supported request to an owner, and account for every old-name reference.
- The pre-write sweep in `references/authoring.md` makes a focused edit read every reference and apply every finding;
  narrow it to the affected instructions and their callers, and report unrelated defects separately.
- The handoffs to `writing-for-agents` and `writing-skill-descriptions` are conditional or implicit, and
  `writing-for-agents`' `SKILL-MECHANICS.md` prescribes `disable-model-invocation`, which this repository's
  `AGENTS.md` forbids. Name the step that loads each sibling and mark a blocked sibling check as unverified.
- The `structural-preflight` case in `evals/behavior.json` has no fixture, the review baseline commit in
  `evals/review-quality.json` does not resolve, and activation cases score only `should_trigger`, not the mode chosen.
- `references/full-evaluation.md` conflates a missing observation with a failed assertion; mark it inconclusive.
- `ATTRIBUTIONS.md`: the official skill-creation guidance is marked adapted under CC BY 4.0 without bundled licence
  text, and the `skill-judge` entry gives "read on or before" instead of a pin or read date.
- `SKILL.md` calls the vendored `skills-ref` an implementation of the specification; it is a pinned reference check
  whose parser accepts a lowercase `skill.md`.

## New Skill Candidates

Skills nobody needs yet, each with what is known. CI/CD, which is needed soon, has its own entry above.

### MCP Server

No skill covers writing an MCP server; the collection only configures and reviews them. Write one from the MCP
specification and an official SDK. Cover at least these: a stdio server writes only protocol messages to stdout and
logs to stderr, a failing backend comes back as a tool result marked as an error while the server keeps running,
and a tool bounds its input, its run time, and the size of what it returns.

### GNU Make

No skill teaches GNU Make, though the kernel, U-Boot, and Buildroot skills all drive it. Write one from the GNU
Make manual. Cover layout, pattern rules, header dependencies with `-MMD -MP`, and order-only prerequisites for
directories. Also cover special targets such as `.DELETE_ON_ERROR`, and debugging with `-n`, `-p`, and
`--debug`.
[github/awesome-copilot `instructions/makefile.instructions.md`](https://github.com/github/awesome-copilot/blob/93fc8b9ee3ef56b9b5e7261e6ce92d314cb2c1cf/instructions/makefile.instructions.md)
(MIT, read 2026-11-26) is a mostly sound outline. Its advice to order prerequisites by how often they change
has no basis in the manual.

### Embedded Firmware

The collection has MCU debugging (`mcu-firmware-debugging`) and firmware C style (`c-cpp-style`'s
`references/firmware.md`), but nothing for writing firmware: registers and GPIO, timers, ADC with DMA, UART, I2C,
SPI and CAN, RTOS patterns, low-power modes, and linker scripts. Write it from primary sources: the chosen
family's reference manual and CMSIS/HAL headers, the FreeRTOS docs and kernel source, and the ARM architecture
manuals.

[Jeffallan/claude-skills `plugin/skills/embedded-systems`](https://github.com/Jeffallan/claude-skills/tree/bdbd3bb9179a3512b92d2b0ce593b42e4b8fd819/plugin/skills/embedded-systems)
(MIT, read 2026-11-26) gives a topic outline for STM32F4 and FreeRTOS. About half its register code is wrong
against ST's CMSIS headers and HAL, so take the outline only. Its errors double as the traps the skill must cover:

- timing maths against the wrong bus clock;
- assumed LSI frequencies;
- `SLEEPDEEP` left set after Stop mode;
- DMA stream flags left uncleared before re-enabling;
- ST flag-clear sequences done out of order;
- `FromISR` calls without regard to `configMAX_SYSCALL_INTERRUPT_PRIORITY`;
- a vector table without `KEEP`, which `--gc-sections` discards.

Ideas worth keeping: work deferred from an ISR to a task, task notifications instead of a semaphore when one task
waits, BASEPRI-aware critical sections, stack painting below the stack pointer, unused pins set to analog mode,
and clock gating per peripheral.

### Assembly Skills for Non-Arm Cores

The reverse-engineering group reads only Arm assembly, and firmware increasingly runs on RISC-V (ESP32-C, GD32V,
SiFive and many SoC management cores) and Xtensa (ESP32, ESP8266). Each needs its own skill, shaped like
`arm-assembly`: the instruction set and its calling convention, Linux system calls where they apply, and bare-metal
exception entry, startup code and RTOS ports. Source RISC-V from the ratified ISA manuals and the psABI, and Xtensa
from Cadence's ISA reference and Espressif's ESP-IDF. Write one when a firmware task needs it.

### `tui-ui-ux`, Beside `cli-ui-ux`

Build `tui-ui-ux` beside `ui-ux-design/cli-ui-ux` for full-screen terminal interfaces: layout, keybindings,
focus, resizing, redraw, screen-reader behaviour, and a TUI review order. `cli-ui-ux` covers one-shot commands
and inline prompts and states full-screen interfaces as out of scope, because they need a different checklist.
Decided by the user on 2026-11-07 while designing `cli-ui-ux`.

Sources are surveyed and recorded in `docs/evaluations/2026-11-23-tui-ui-ux-sources/`. The strongest existing skill is
`gfargo/tui-design-skill` (MIT, about 300 KB); `hyperb1iss/hyperskills` `tui-design` is MIT, and
`wimpysworld/nix-config` `tui-design` is an older MIT copy of gfargo's, despite its repository's BlueOak licence.

Next comes a control round without the skill: five cases, one Sonnet run each.

1. Build a small log-viewer TUI.
2. Review a fixture TUI with planted defects: Esc quits, colour-only status, no terminal restore after a crash, a
   hard-coded width, and a Ctrl+S binding.
3. Add background loading to a list whose selection is tracked by position.
4. Answer a screen-reader user's report that the app is unusable.
5. Add tests that the layout survives a resize.

Two questions for the user come first:

- Framework scope: framework-neutral with Ratatui, Textual, and Bubble Tea as examples (recommended), or deeper on
  the frameworks the user builds with. The answer also picks the fixture language, Python with Textual by default.
- Wording: a compact skill in our own words crediting gfargo and hyperskills (recommended), or an adaptation of
  gfargo's MIT references.

### AI-Output Verification

I have used awesome-copilot's `doublecheck`, and it worked well. It checks AI-generated output in
three layers (a self-audit, verification against sources, and an adversarial review) and reports each claim with
its source links. Read
[`skills/doublecheck/SKILL.md`](https://github.com/github/awesome-copilot/blob/93fc8b9ee3ef56b9b5e7261e6ce92d314cb2c1cf/skills/doublecheck/SKILL.md)
(MIT; not yet read) and its wrapper `agents/doublecheck.agent.md`. Compare them with `deep-research`,
`librarian`, and the reviewer subagents of the installing setup, then decide whether to adapt the skill or write
one independently.

### Session Backtrace

Build `session-backtrace` in `agents/`: on request ("where are we", "bt"), rebuild the session's task
stack from its full transcript rather than from the compaction summary, and draw it as a stack with done,
current, and remaining steps. Feasibility was assessed on 2026-09-30 and deferred by the user. It is a check on
the task-list, checkpoint, and working-notes rules, and the recovery when a session did not keep them.

Source: ducktape's `skills/backtrace/SKILL.md` at `4ad338af25ea537dc7f817390b2e25c2a7a903f0`
(<https://github.com/agentydragon/ducktape>), AGPL-3.0, so take ideas only and write the text independently. Its
history recovery leans on a `session_logs` skill that was never fetched.

What the assessment established:

- **Size is feasible when tool output is skipped.** This session's transcript was 26 MB across five
  compactions, and every real user message together came to about 53 KB (about 13,000 tokens). A bundled script
  prints the spine (user messages, compaction summaries, assistant prose) and the agent reads that in full.
- **Finding the current transcript is the hard part.** After a compaction, the session ID the agent sees is
  not the transcript's file name: the working ID `e0d6a72d` belonged to `c7c88a93-….jsonl`. Newest-by-mtime is
  wrong when sibling sessions share a repository. For Claude, the PreCompact breadcrumb in
  `~/.config/claude/hooks/capture-pending.jsonl` records each session's ID and `transcript_path`; use it as the
  anchor. When the transcript stays ambiguous, report a partial backtrace labelled as such.
- **Harness coverage:** Claude and Codex first. Codex keeps transcripts under `~/.codex/sessions/`.
  `src/tools/session-scoring/` already parses both formats, but a global skill cannot import a repository
  tool, so the skill bundles its own stdlib script. Copilot CLI 1.0.91 (checked 2026-10-04) keeps one
  directory per session, `~/.copilot/session-state/<session-id>/`, or under `$COPILOT_HOME`. Its `events.jsonl`
  holds one event per line with `type`, `data`, `id`, `parentId` and `timestamp`, with types such as
  `user.message`, `assistant.message`, `tool.execution_start` and `skill.invoked`. Beside it, `workspace.yaml`
  records the session's `cwd`, `client_name`, timestamps and `summary_count`, which anchors a session to its
  repository without trusting the newest mtime. `~/.copilot/session-store.db` is a SQLite index with `sessions`,
  `turns` and a full-text search index. No stored session had been compacted, so the compaction event's form is
  still unseen.
- **Risks:** Claude's transcript fields (`isCompactSummary`, `isMeta`, the `compact_boundary` system subtype)
  are undocumented and can change, so test the script against a real transcript. Transcripts can hold
  secrets; the output stays local.
- **Keep it separate from `session-handoff`,** which briefs a different recipient; this answers the user now.

### Pi Extension Porting

A skill for making a Pi extension run on oh-my-pi (OMP), and for keeping one extension working on both hosts. Write
it from OMP's own source for its Pi compatibility layer, verified against the OMP version current at the time.
The skill is coupled to Pi and OMP, so it goes in an agent-named directory, the first in this repository: decide
the directory name.

## Unevaluated Candidate Sources

Recorded and never fetched, read, or license-checked. The descriptions are path-based inferences, not evidence.
Before using any material, read the repository license and any separate prose/content license from primary
sources, record provenance, and decide whether the source overlaps an existing skill.

- [wshobson/conductor](https://github.com/wshobson/agents/tree/main/plugins/conductor): inspect as a plugin,
  including agent definitions and commands Kasetto would not deploy as skills.
- [mkobit/chezmoi-skills](https://github.com/mkobit/chezmoi-skills): compare against our
  `developer-environment/chezmoi-dotfiles` skill for coverage gaps and better patterns worth writing independently.
- [a5c-ai/babysitter](https://github.com/a5c-ai/babysitter): research the `graph` fields in its skills'
  frontmatter and whether our skills should adopt something like them. The user flagged them on 2026-09-30,
  handing over [`jtag-swd-debug`](https://github.com/a5c-ai/babysitter/tree/main/library/specializations/embedded-systems/skills/jtag-swd-debug)
  as reference material for the embedded debugging skills; that skill is the example to start from. At commit
  `feb68abe397acc14f32b34984975c48fedba2b33` (MIT), the fields are typed edges into babysitter's "atlas"
  knowledge graph: `graph:` lists `domains`, `specializations`, `skillAreas`, and `roles` as prefixed ids such
  as `skill-area:rtos-programming`. `packages/atlas/scripts/generate-library-nodes.mjs` turns each into an edge
  such as `lib_requires_skill_area`, `graph-quality.mjs` scores the result, and the target ids live under
  `packages/atlas/graph/`. Whether anything reads the generated graph at run time is unverified; that, and
  whether such edges could drive on-demand skill discovery in the installing setup, are the open questions.
- [mohitmishra786/low-level-dev-skills](https://github.com/mohitmishra786/low-level-dev-skills): mine for
  inspiration on further low-level and embedded skills, noted on 2026-10-24. It is MIT-licensed and already a
  source for `gdb-debugging`, `debug-server-setup`, `arm-assembly`, `qemu-emulation`, and
  `reverse-engineering-methodology`, each pinned at commit `bdc58472fa9f309ed1b3f7d985a0d8e9bd8f4608`, which
  was also upstream `HEAD` on 2026-10-24. Only the paths those packages name were read
  (`skills/debuggers/`, `skills/embedded/openocd-jtag/`, `skills/low-level-programming/assembly-arm/`,
  `skills/qemu/`, `skills/security/reverse-engineering`). The rest of the repository is unread: list its
  skill directories, check each against our skills for coverage gaps, and write any adopted material
  independently or carry the MIT notice per `skill-forge`'s `references/provenance.md`.
- [washabii14/agent-skills](https://github.com/washabii14/agent-skills): its only skill folder,
  `skills/automotive-embedded-skills`, suggests automotive embedded material; compare it with the embedded
  skills for coverage gaps. The GitHub API reported an MIT licence and a last push on 2026-02-27 when this
  entry was written; the LICENSE file itself is unread.
- [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills): a single `CLAUDE.md`
  of coding guidelines drawn from Andrej Karpathy's observations on LLM coding pitfalls, which I once installed
  as the `karpathy-guidelines` skill. Compare it with `coding-standards`. The GitHub API reported no licence on
  2026-11-27.

## Decide Which Skills Support Windows

Decide which skills should also work on Windows. Most skills here target Linux only, and the user needs Windows support
for some of them later (stated 2026-11-23); macOS is out of scope, because the user does not use it. No skill has been
assessed yet, and which ones need Windows is unknown. `secrets-and-encryption/hardware-security-keys` is laid out for
the addition: each reference keeps its operating-system facts under a `## Linux` heading, so a `## Windows` section can
sit beside it, while the vendor CLIs that run on both stay in the shared sections. Its `compatibility` field says Linux
and would change with that section.

## Deferred Engineering Pipeline Designs

The planning and design skills refactor deferred two companions until the pipeline's artifacts stabilized:

- **A visual-plan companion** that renders a canonical Markdown plan for human review, portable across agents.
- **Document governance**: a lifecycle and maintenance workflow for design records, with the useful parts of the
  archived `design-forge` corpus contract. Start it only with evidence that the job is needed.
