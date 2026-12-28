# Skill Renames

This file is temporary, and every name in it is a proposal. Nothing is renamed until I approve it. The file goes away
once the renames are done and the rules have moved to `AGENTS.md`.

I fill in the "My name" column where I disagree with a proposal. An empty cell means that I accept the proposed
name, or the current one under Keep.

## Rules

1. **Pass the stranger test.** Someone who has never seen this repository can tell from the name alone what the skill
   works on and what it does. An agent is in the same position, because Codex lists only names by default.
2. **Put the subject first and the job last,** as in `readme-writing`, `code-change-review`, and `python-testing`.
3. **Start with a verb only when subject first sounds wrong,** as in `clarify-user-intent`. Use the plain verb, not the
   "-ing" form.
4. **Name the concrete thing.** Words such as "change", "common", "quality", and "engineering" say little on their own.
5. **Use one word for one kind of job:** `-writing`, `-review`, `-audit`, `-debugging`, `-testing`, `-setup`, and
   `-style`. A tool whose skill covers all work with it can go by its subject alone, such as `systemd-units`.
6. **Use two or three words,** and a fourth only when the name is unclear without it.
7. **Avoid the names of skills built into Claude Code or Codex,** such as `code-review` and `deep-research`.

## Proposed Renames

### Agents

| Now | Proposed | My name | Why |
| -- | -- | -- | -- |
| `skill-forge` | `skill-writing` and `skill-review` |  | Replaced by two new skills |
| `writing-skill-descriptions` | part of `skill-writing` |  | Merged |
| `agents-context-docs` | `agents-md-files` |  | Names the files: AGENTS.md, CLAUDE.md |
| `writing-for-agents` | `agent-instruction-writing` |  | Says what is written |
| `writing-prompts` | `prompt-writing` |  | Subject first |
| `autopilot-run` | `unattended-agent-run` |  | "Autopilot" does not say what runs |
| `dispatching-subagents` | `subagent-delegation` |  | Subject first |
| `session-reflect` | `session-retrospective` |  | A word people use for it |

### Development, Tools, and Languages

| Now | Proposed | My name | Why |
| -- | -- | -- | -- |
| `systematic-debugging` | `root-cause-debugging` |  | Says what it finds |
| `test-engineering` | `test-design` |  | Easier to tell from `test-driven-development` |
| `gnu-make-builds` | `gnu-makefiles` |  | Names the file you work on |
| `mise-tools-envs-tasks` | `mise-dev-environment` |  | The name was a list |
| `bash-shell` | `bash-scripting` |  | Adds the job |
| `posix-shell` | `posix-shell-scripting` |  | Adds the job |
| `python-architecture` | `python-code-organization` |  | It decides where code lives |
| `python-async-patterns` | `python-async` |  | Matches `rust-async` |
| `python-project-management` | `python-project-setup` |  | It covers tooling, not managing a project |
| `rust-unix-processes` | `rust-child-processes` |  | It covers starting and supervising other programs |

### Documentation, Diagrams, and Research

| Now | Proposed | My name | Why |
| -- | -- | -- | -- |
| `writing-documentation` | `documentation-writing` |  | Subject first |
| `writing-readmes` | `readme-writing` |  | Subject first |
| `writing-changelogs` | `changelog-writing` |  | Subject first |
| `writing-developer-quickstarts` | `quickstart-writing` |  | Subject first, shorter |
| `documentation-architecture` | `docs-organization` |  | Easier to tell from `docs-structure-audit` |
| `docs-code-sample-standards` | `docs-code-samples` |  | Shorter |
| `document-conversion` | `document-to-markdown` |  | Says what it converts to |
| `markdown-rewrap-and-checks` | `markdown-format-and-check` |  | Plainer words |
| `diagram-design` | `diagram-planning` |  | It decides which diagram to draw, and in what tool |
| `deep-research` | `in-depth-research` |  | Claude Code has a built-in `deep-research` |

### Planning, Design, and Review

| Now | Proposed | My name | Why |
| -- | -- | -- | -- |
| `writing-specs` | `spec-writing` |  | Subject first |
| `technical-design` | `design-doc-writing` |  | Says what you get, and is easier to tell from `system-design` |
| `system-design` | `system-capacity-design` |  | It covers load, latency, and availability |
| `defining-goals` | `define-goals-and-targets` |  | Verb first. The scope grows to cover targets, see `TODO.md` |
| `clarifying-interview` | `clarify-user-intent` |  | Verb first, because subject first sounds wrong |
| `incremental-implementation` | `implement-in-small-steps` |  | Verb first, and easier to tell from `implementation-planning` |
| `discovery-questionnaire` | `stakeholder-questionnaire` |  | Says who answers it |
| `project-quality` | `project-quality-review` |  | Adds the job |
| `change-review` | `code-change-review` |  | Says what kind of change |
| `conformance-review` | `spec-conformance-review` |  | Says what the work is compared with |
| `plan-review` | `implementation-plan-review` |  | Says what kind of plan |

### Repositories, Git, and Interfaces

| Now | Proposed | My name | Why |
| -- | -- | -- | -- |
| `common-repo-documents` | `repo-community-files` |  | GitHub's term for CONTRIBUTING, SECURITY, and similar files |
| `work-tracking-docs` | `todo-and-backlog-tracking` |  | Names what is tracked |
| `using-git-worktrees` | `git-worktrees` |  | Subject alone is enough |
| `cli-ui-ux` | `cli-design` |  | Plainer |
| `accessibility-engineering` | `ui-accessibility` |  | Says what it applies to |
| `usability-engineering` | `ui-usability` |  | Pairs with `ui-accessibility` |

### Embedded Development

| Now | Proposed | My name | Why |
| -- | -- | -- | -- |
| `debug-hardware-setup` | `debug-probe-wiring` |  | It covers connecting probes and serial adapters |
| `kas-build-orchestration` | `kas-yocto-builds` |  | Says what kas builds |
| `yocto-openembedded-development` | `yocto-development` |  | Shorter |
| `yocto-vulnerability-management` | `yocto-cve-scanning` |  | Names what it finds |

### Reverse Engineering

| Now | Proposed | My name | Why |
| -- | -- | -- | -- |
| `aarch64-assembly` | `arm64-assembly-reading` |  | Adds the job, and shows the difference from 32-bit |
| `arm-assembly` | `arm32-assembly-reading` |  | The same |
| `anti-reversing-techniques` | `binary-protection-bypass` |  | The old name sounds like the opposite job |
| `binary-analysis-patterns` | `disassembly-analysis` |  | Names what is read |
| `bytecode-vm-reverse-engineering` | `custom-bytecode-analysis` |  | Shorter |
| `crypto-analysis` | `binary-crypto-analysis` |  | Alone, it could mean cryptocurrency |
| `reverse-engineering-methodology` | `reverse-engineering-planning` |  | Plainer |
| `symbolic-execution-tools` | `symbolic-execution` |  | Shorter |

## Names I Am Least Sure About

- `repo-community-files`: a reader who does not know GitHub's term may still wonder. `contributing-and-policy-files` is
  clearer and longer.
- `system-capacity-design`: it leaves out failure handling, which the skill also covers.
- `test-design`: the skill also writes and runs the tests.
- `docs-organization` and `docs-structure-audit`: the new name helps, but the two skills cover close subjects. They may
  be better as one skill.

## Keep

### Keep: Agents

| Now | My name |
| -- | -- |
| `context-compression` |  |
| `prompt-debugging` |  |
| `kasetto-skill-sync` |  |
| `cc-safety-net` |  |
| `session-handoff` |  |

### Keep: Development, tools, and languages

| Now | My name |
| -- | -- |
| `coding-standards` |  |
| `test-driven-development` |  |
| `ci-cd-pipelines` |  |
| `docker-podman-containers` |  |
| `chezmoi-dotfiles` |  |
| `just-task-runner` |  |
| `c-cpp-style` |  |
| `c-cpp-testing` |  |
| `python-error-handling` |  |
| `python-parallelism` |  |
| `python-style` |  |
| `python-testing` |  |
| `python-typing` |  |
| `rust-async` |  |
| `rust-error-handling` |  |
| `rust-style` |  |
| `rust-testing` |  |

### Keep: Documentation and diagrams

| Now | My name |
| -- | -- |
| `docs-structure-audit` |  |
| `plain-language-writing` |  |
| `drawio-diagrams` |  |
| `mermaid-diagrams` |  |
| `plantuml-diagrams` |  |
| `svg-diagrams` |  |

### Keep: Planning and review

| Now | My name |
| -- | -- |
| `architecture-styles` |  |
| `domain-modeling` |  |
| `idea-brainstorming` |  |
| `implementation-planning` |  |
| `architecture-review` |  |
| `security-review` |  |

### Keep: Repositories and Git

| Now | My name |
| -- | -- |
| `repo-audit` |  |
| `repo-setup` |  |
| `git-commits-and-recovery` |  |
| `git-history-investigation` |  |
| `github-ops` |  |

### Keep: Linux, Nix, and secrets

| Now | My name |
| -- | -- |
| `apt-package-download` |  |
| `systemd-networking` |  |
| `systemd-units` |  |
| `direnv-nix-shells` |  |
| `home-manager-config` |  |
| `nix-flakes` |  |
| `nix-packaging` |  |
| `nix-secrets` |  |
| `nixos-config` |  |
| `age-encryption` |  |
| `hardware-security-keys` |  |
| `sops-secrets` |  |

### Keep: Embedded development

| Now | My name |
| -- | -- |
| `debug-server-setup` |  |
| `embedded-linux-debugging` |  |
| `gdb-debugging` |  |
| `mcu-firmware-debugging` |  |
| `serial-console-debugging` |  |
| `buildroot-development` |  |
| `embedded-linux-bringup` |  |
| `linux-kernel-development` |  |
| `linux-userspace-device-access` |  |
| `u-boot-development` |  |
| `yocto-security-audit` |  |
| `yocto-security-hardening` |  |

### Keep: Reverse engineering

| Now | My name |
| -- | -- |
| `binary-file-identification` |  |
| `firmware-security-testing` |  |
| `ghidra-firmware-analysis` |  |
| `memory-forensics` |  |
| `protocol-reverse-engineering` |  |
| `qemu-emulation` |  |
| `radare2-firmware-analysis` |  |
