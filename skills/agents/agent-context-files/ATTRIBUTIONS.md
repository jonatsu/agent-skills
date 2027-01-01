# Attributions

- Author: Joonas Onatsu
- License: `Apache-2.0`

This package is a modified version of an Apache-2.0 work under section 4 of that license. Keep `LICENSE.upstream` with
the skill when redistributing it.

## Third-party Sources

### Anthropic: `claude-md-improver` skill

- Source: <https://github.com/anthropics/claude-plugins-official>, `plugins/claude-md-management/skills/claude-md-improver/`
- License: `Apache-2.0`
- Version: `claude-md-management` plugin 1.0.0

Adapted: checking each line against the project and the audit without scores derive from the upstream skill. Earlier
versions of this skill also adapted its content guidance and templates.

### Matt Pocock: `writing-for-agents` skill

- Source: <https://github.com/mattpocock/skills>, `skills/productivity/writing-for-agents/`
- License: `MIT`
- Version: read 2026-08-26

Earlier versions had two tests for a line, based on ideas from this source. The question whether agents would do worse
without a line continues one of them. No prose was copied.

### Netresearch DTT GmbH: `agent-rules-skill`

- Source: <https://github.com/netresearch/agent-rules-skill>
- License: `MIT AND CC-BY-SA-4.0`
- Version: read 2026-08-26

No prose was copied due to the content license. Independently expressed ideas: a link beside each nested file, the source
of generated text, and naming each removed line.

### Denis Shiryaev: `agents-best-practices`

- Source: <https://github.com/DenisSergeevitch/agents-best-practices>, `references/system-prompts-instructions.md` and
  `references/architecture.md`
- License: `MIT`
- Version: read 2026-08-27

No prose was copied. Independently expressed idea: what a tool can enforce does not depend on an instruction.

### agentydragon: `ducktape` skills `knowledge_hygiene` and `verify_docs`

- Source: <https://github.com/agentydragon/ducktape>, `skills/knowledge_hygiene/` and `skills/verify_docs/`
- License: `AGPL-3.0-only`
- Version: `4ad338af25ea537dc7f817390b2e25c2a7a903f0`

No prose was copied or adapted due to the license. Independently expressed ideas: advice that fits any project is left
out, and the same line is kept once. Earlier versions used more ideas from it.

### GitHub: Adding Repository Custom Instructions for GitHub Copilot

- Source: <https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions>
- License: `CC-BY-4.0`
- Version: read 2026-12-03

It shaped the sections on the stack, the layout, and the commands in earlier versions. No text was copied.

### Gloaguen et al.: "Evaluating AGENTS.md" (ETH Zurich)

- Source: <https://arxiv.org/abs/2602.11988>
- License: `LicenseRef-Proprietary`
- Version: v3, 2026-09-29

The skill uses its findings on cost, solved tasks, and overviews of the repository. No text was copied.

### Chad Stamm (RUMO): "How to Create Context Documents for AI Agents"

- Source: <https://www.withrumo.com/blog/how-to-create-context-documents-for-ai-agents>
- License: `LicenseRef-Proprietary`
- Version: read 2026-11-18

Nothing was copied due to the license. Its ideas were behind a section of the template in earlier versions.

### Xu and Wu: "Stale Instruction Files Override the Code in Coding Agents"

- Source: <https://arxiv.org/abs/2610.30571>
- License: `LicenseRef-Proprietary`
- Version: v1, 2026-10-22

The skill uses its finding that agents follow an outdated line even when they notice that the code disagrees. No text was
copied.

### Addy Osmani: `context-engineering` skill

- Source: <https://github.com/addyosmani/agent-skills>, `skills/context-engineering/`
- License: `MIT`
- Version: `abeb209c43eb9fff62ab078d48c16d8d11d6257c`

Independently expressed idea: one short code example shows a style better than a description of it. No text was copied.

### Jake Van Clief and David McDermott: Interpretable Context Methodology

- Source: <https://github.com/RinDig/Interpretable-Context-Methodology> and <https://arxiv.org/abs/2603.16021>
- License: `MIT`
- Version: `02ba5d85c7871b75c7c702a2d8da6524723d53d4`

Independently expressed idea: a table that says what to read for which task, and why. No text was copied.

### ISO: ISO 24495-1:2023, Plain language, Part 1: Governing principles and guidelines

- Source: <https://www.iso.org/standard/78907.html>, preview of clauses 1 to 5.2.3 at
  <https://cdn.standards.iteh.ai/samples/78907/d194fac21d6a45f38bfcfec9657f7498/ISO-24495-1-2023.pdf>
- License: `LicenseRef-Proprietary`
- Version: first edition, 2023-06

ISO holds the copyright, and the standard is not free to redistribute. Earlier versions
restated its definition of plain language, which the International Plain Language Federation also publishes. No other text
was copied.

### ASD: ASD-STE100 Simplified Technical English

- Source: <https://www.asd-ste100.org/>
- License: `LicenseRef-Proprietary`
- Version: Issue 9, 2025-01-15

ASD holds the copyright, and the standard is free to obtain but not free to redistribute. It informed the
sentence limits of earlier versions. No rule text was copied.

## Upstream License Notice

Copyright Anthropic, PBC.

Licensed under the Apache License, Version 2.0. You may obtain a copy at
<http://www.apache.org/licenses/LICENSE-2.0>. Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF
ANY KIND, either express or implied. See `LICENSE.upstream` for the complete terms.
