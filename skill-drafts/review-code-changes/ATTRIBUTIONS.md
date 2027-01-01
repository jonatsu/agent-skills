# Attributions

- Author: Joonas Onatsu
- License: `MIT`

The package adapts upstream material whose MIT license requires its notice to travel with the material; keep
`LICENSE.upstream` with the skill.

## Third-party Sources

### Addy Osmani: agent-skills `code-reviewer` agent

- Source: <https://github.com/addyosmani/agent-skills>, `agents/code-reviewer.md`
- License: `MIT`
- Version: `2686b620fc1fed2e8f60c704839c766b8594c6b6`

The agent supplied the correctness checks, reading the task and then the tests before the code, the Critical,
Required, and Optional tiers, the verdict, and the verification part of the report. Its structure and some
phrases were adapted; the prose was rewritten.

### Addy Osmani: agent-skills `code-review-and-quality` skill

- Source: <https://github.com/addyosmani/agent-skills>, the skill `code-review-and-quality`
- License: `MIT`
- Version: `abeb209c43eb9fff62ab078d48c16d8d11d6257c`

The skill supplied ideas: marking defects that were there before, checking that the files are the version under review,
reviewing a dependency upgrade with its changelog and lock file, suggesting a split, the questions that keep a change
lean, and naming the move that solves a structural problem. The text was written independently, and none was copied.

### Anthropic: claude-plugins-official `pr-review-toolkit` `code-reviewer` agent

- Source: <https://github.com/anthropics/claude-plugins-official>,
  `plugins/pr-review-toolkit/agents/code-reviewer.md`
- License: `Apache-2.0`
- Version: `fa59bc9037741ecfa131aa27938272605710d7b2`

The agent supplied instruction-file compliance as a review check, and the working-tree diff as a part of the default
scope. It formerly supplied a 0 to 100 confidence rating with a report threshold; the current skill carries none of it.
No text was copied.

### FerroxLabs: wayland `code-reviewer` skill and agent

- Source: <https://github.com/FerroxLabs/wayland>,
  `src/process/resources/skills-library/bodies/skills/software-engineering/code-reviewer/SKILL.md` and
  `src/process/resources/skills-library/bodies/agents/engineering/code-reviewer/SKILL.md`
- License: `AGPL-3.0-or-later`
- Version: `4c030c7b01c241df7b6e3535635a970f10d781af`

The repository's `package.json` declares the licence, and each file's frontmatter claims Apache-2.0. The two files
supplied four ideas: checking that the APIs model-written code calls exist, checking what a change leaves out or
deletes, checking a generated file against its source, and naming each missing test. Every rule was written
independently, and no text or code was copied.

### luongnv89: claude-howto `clean-code-reviewer` agent

- Source: <https://github.com/luongnv89/claude-howto>, `04-subagents/clean-code-reviewer.md`
- License: `MIT`
- Version: `b9a973bf32bc28bdccb106012397e10235779bc3`

The agent supplied the categories that the maintainability pass checks. No text was copied.

### Affaan Mustafa: ECC

- Source: <https://github.com/affaan-m/ECC>, `skills/coding-standards/SKILL.md`
- License: `MIT`
- Version: `d29cf651c795869f733669c33e3d33dfd8307d10`

The skill supplied the idea that each escape from the type system needs a justification. Nothing was copied.

### Sam McDavid: dotfiles

- Source: <https://github.com/samcdavid/dotfiles>, `claude/rules/comment-style.md`
- License: `LicenseRef-No-License`
- Version: `d5474888639bfcabd45cf2362b2e91fc1890cad7`

The repository declares no license, so all rights remain with its author. The rule file supplied the idea that a comment
says why and not what. Nothing was copied.
