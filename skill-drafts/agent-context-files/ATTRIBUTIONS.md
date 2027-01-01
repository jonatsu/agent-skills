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

Adapted: the evidence discipline, audit workflow, content-quality guidance, and template ideas derive from the
upstream skill, modified into a framework-neutral, unscored workflow.

### Matt Pocock: `writing-for-agents` skill

- Source: <https://github.com/mattpocock/skills>, `skills/productivity/writing-for-agents/`
- License: `MIT`
- Version: read 2026-08-26

The cache and behavior tests adopt ideas from this source and express them independently. No prose was copied.

### Netresearch DTT GmbH: `agent-rules-skill`

- Source: <https://github.com/netresearch/agent-rules-skill>
- License: `MIT AND CC-BY-SA-4.0`
- Version: read 2026-08-26

No prose was copied due to the content license. Independently expressed ideas cover per-directory adapters,
imperative pointers, generated-content boundaries, and removed-line preservation.

### Denis Shiryaev: `agents-best-practices`

- Source: <https://github.com/DenisSergeevitch/agents-best-practices>, `references/system-prompts-instructions.md` and
  `references/architecture.md`
- License: `MIT`
- Version: read 2026-08-27

No prose was copied. Independently expressed ideas distinguish prompt guidance from code enforcement and identify
prompt patterns that claim authority they do not hold.

### agentydragon: `ducktape` skills `knowledge_hygiene` and `verify_docs`

- Source: <https://github.com/agentydragon/ducktape>, `skills/knowledge_hygiene/` and `skills/verify_docs/`
- License: `AGPL-3.0-only`
- Version: `4ad338af25ea537dc7f817390b2e25c2a7a903f0`

No prose was copied or adapted due to the license. Independently expressed ideas: cost as size times load
frequency, the "true in any repository using the tool" test, self-duplication through file inclusion, tool and field
descriptions as always-loaded text, and a rule repeated for emphasis counting as one rule.

### GitHub: Adding Repository Custom Instructions for GitHub Copilot

- Source: <https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions>
- License: `CC-BY-4.0`
- Version: read 2026-12-03

Independently expressed idea: an instruction file names the tech stack, the main folders, and the exact steps for each
build and test task, which shaped the orientation's Stack, Layout, and Commands sections. No text was copied.

### Gloaguen et al.: "Evaluating AGENTS.md" (ETH Zurich)

- Source: <https://arxiv.org/abs/2602.11988>
- License: `LicenseRef-Proprietary`
- Version: v3, 2026-09-29

The study found that repository overviews in context files did not help agents reach the relevant files sooner and
that context files raised inference cost. It kept Layout to one purpose line per area instead of an overview or a
file tree. No text was copied.

### Chad Stamm (RUMO): "How to Create Context Documents for AI Agents"

- Source: <https://www.withrumo.com/blog/how-to-create-context-documents-for-ai-agents>
- License: `LicenseRef-Proprietary`
- Version: read 2026-11-18

Nothing was copied due to the license. Independently expressed ideas: a written instruction for what to do when
unsure, and hard limits backed by the tool's permission settings, both behind the template's `Boundaries`
section.

### ISO: ISO 24495-1:2023, Plain language, Part 1: Governing principles and guidelines

- Source: <https://www.iso.org/standard/78907.html>, preview of clauses 1 to 5.2.3 at
  <https://cdn.standards.iteh.ai/samples/78907/d194fac21d6a45f38bfcfec9657f7498/ISO-24495-1-2023.pdf>
- License: `LicenseRef-Proprietary`
- Version: first edition, 2023-06

ISO holds the copyright, and the standard is not free to redistribute. The plain-language rule and the
instruction-file template's `Writing` section restate its definition of plain language, which the International
Plain Language Federation also publishes. No other text was copied.

### ASD: ASD-STE100 Simplified Technical English

- Source: <https://www.asd-ste100.org/>
- License: `LicenseRef-Proprietary`
- Version: Issue 9, 2025-01-15

ASD holds the copyright, and the standard is free to obtain but not free to redistribute. It informed the
sentence limits and the condition before its command. The skill does not implement the standard, and no rule
text was copied.

## Upstream License Notice

Copyright Anthropic, PBC.

Licensed under the Apache License, Version 2.0. You may obtain a copy at
<http://www.apache.org/licenses/LICENSE-2.0>. Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF
ANY KIND, either express or implied. See `LICENSE.upstream` for the complete terms.
