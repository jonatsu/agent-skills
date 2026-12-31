# Attributions

- Author: Joonas Onatsu
- License: `MIT`

This skill contains changed material under other licenses, which the entries below name. Keep `LICENSE.upstream`,
`LICENSE.upstream-superpowers`, `LICENSE.upstream-pocock`, and this file with every copy of the skill.

**Contents:** First-party Sources, Third-party Sources.

## First-party Sources

### Agent Skills project: Agent Skills documentation

- Source: <https://agentskills.io>, pages `specification`, `skill-creation/best-practices`,
  `skill-creation/optimizing-descriptions`, `skill-creation/evaluating-skills`, and `skill-creation/using-scripts`
- License: `CC-BY-4.0`
- Version: read on 2026-12-28

`LICENSE.upstream` holds the license text. Much of the guidance on writing, describing, testing, and scripting skills
is built on these pages. Prose and examples
are adapted: condensed, reworded, and moved to other subjects. The formats of `assets/evals.json`,
`assets/grading.json`, and the list of loading cases in `references/writing-test-cases.md`, and some rules in
`assets/grading-prompt.md`, are adapted from them too.

### Anthropic: Agent Skills documentation

- Source: <https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices>, the pages `overview` and
  `enterprise` beside it, the [guide to building skills][anthropic-guide], and the [article on Agent Skills][article]
- License: `LicenseRef-Proprietary`
- Version: read on 2026-12-29

These pages supplied advice on descriptions, the levels of a skill, reference files, examples, separate cases, and
merging. They state no open license. The advice is in our own words, apart from a few short statements that stay close
to their pages.

### Anthropic: Claude Code documentation

- Source: <https://code.claude.com/docs/en/skills>, and the other pages of this site that the reference files link to
- License: `LicenseRef-Proprietary`
- Version: read on 2026-12-29

The facts on Claude Code are built on these pages. They state no open license, and no text was copied.

### Anthropic: prompting guides for Claude models

- Source: <https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices>,
  and the other Anthropic pages that `references/model-behavior.md` links to
- License: `LicenseRef-Proprietary`
- Version: read on 2026-12-29

These pages supplied the reports on how Claude models behave. They state no open license. The advice is reworded, apart
from exact names, short quoted phrases, and a few single statements that stay close to the wording of their pages.

### Anthropic: `skill-creator`

- Source: <https://github.com/anthropics/skills>, `skills/skill-creator`
- License: `Apache-2.0`
- Version: commit `719bc4d770751e89b8937629f83a2f87bcdef070`

It supplied ideas for tests: the clean brief, the mistakes that no check covers, and the comparison of two outputs. No
text or code was copied.

### OpenAI: Codex documentation

- Source: <https://learn.chatgpt.com/docs/build-skills>, and the other pages of this site that the reference files link
  to
- License: `LicenseRef-Proprietary`
- Version: read on 2026-12-29

The facts on Codex are built on these pages. They state no open license, and no text was copied.

### OpenAI: Codex source code

- Source: <https://github.com/openai/codex>, `codex-rs`, with the sample skill `skill-creator`
- License: `Apache-2.0`
- Version: `rust-v0.180.0`

The code supplied facts on how Codex finds and lists skills. The sample skill supplied rules for `agents/openai.yaml`,
ideas for its example, and ideas for tests. No text or code was copied.

### OpenAI: guides for GPT models

- Source: <https://developers.openai.com/api/docs/guides/latest-model.md>, the post
  [Rethinking skills and prompts][astra-post], and the other OpenAI pages that `references/model-behavior.md` links to
- License: `LicenseRef-Proprietary`
- Version: read on 2026-12-29

These pages supplied the reports on how GPT models behave, and the advice against descriptions that push too hard. They
state no open license, and no text was copied.

## Third-party Sources

### Jesse Vincent: `writing-skills` in Superpowers

- Source: <https://github.com/obra/superpowers>, `skills/writing-skills/SKILL.md`
- License: `MIT`
- Version: commit `522986dabe61efd8bee711a6ffe30df679cf6195`

`LICENSE.upstream-superpowers` holds the license text. The section "Match the wording to the mistake" in
`references/fixing-results.md` is adapted from its section "Match the Form to the Failure". It also supplied the report
on lists of "don'ts".

### Matt Pocock: `writing-for-agents`

- Source: <https://github.com/mattpocock/skills>, `skills/productivity/writing-for-agents`
- License: `MIT`
- Version: commit `321658273cb1d20b76026717d027d505790106d4`, the last one that changed the skill, read on 2026-12-29

`LICENSE.upstream-pocock` holds the license text. Four points in `references/writing-descriptions.md` are adapted from
it in other words: the cost in every session, the telling words first, one phrase for each case, and nothing that only
the body needs.

### Addy Osmani: notes on tests in `agent-skills`

- Source: <https://github.com/addyosmani/agent-skills>, `evals/README.md`
- License: `MIT`
- Version: commit `702dac3bb2282d8c88c003acb15070e21331cd08`

It supplied two ideas: to grade the step that a skill adds, and to name an easy task in a clause of the description. The
text is our own.

### Yudhi Armyndharis: `antigravity-skills`

- Source: <https://github.com/rmyndharis/antigravity-skills>, `skills/bash-pro` and `skills/bash-defensive-patterns`
- License: `MIT`
- Version: commit `3eff4af253b3a15e2ba6edf2c2b743b53fd81211`

These skills supplied some of the topics that `references/shell-scripts.md` covers. No text was copied. The repository
says that its collection was ported from <https://github.com/wshobson/agents>, which is MIT-licensed too.

### sickn33: `posix-shell-pro`

- Source: <https://github.com/sickn33/antigravity-awesome-skills>, `skills/posix-shell-pro`
- License: `MIT AND CC-BY-4.0`
- Version: commit `d0cfdce27c34e56eb1d0976aca1a397716f0a739`

This skill supplied topics on portable shell scripts for the same file. No text was copied.

[anthropic-guide]: https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf
[article]: https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
[astra-post]: https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra
