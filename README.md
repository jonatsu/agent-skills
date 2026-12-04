# Agent Skills

My set of [Agent Skills](https://agentskills.io/specification) for various aspects of software engineering and
development: planning, design, specs, reviews and testing. A second focus is embedded Linux, with firmware
debugging and reverse engineering alongside it.

This repository holds the skills and the checks that keep them valid; it installs nothing. If you want a
managed, versioned skill catalog with an installer, this is the wrong place; if you want working skills to copy
or adapt, it is the right one.

## What's here

| Group | Skills for |
| -- | -- |
| `engineering-pipeline/` | Taking work from an idea through goals, specs, design, and planning to verified implementation |
| `review/` | Reviewing changes, plans, designs, security, and conformance to a spec |
| `testing-and-debugging/` | Test strategy, test-first development, and finding a failure's root cause |
| `development/` | Coding standards and structural code search with ast-grep |
| `python/` | Python style, typing, errors, architecture, async, parallelism, testing, and project tooling |
| `rust/` | Rust style, errors, async, testing, and Unix processes |
| `c-and-cpp/` | C and C++ style and testing |
| `shell-scripting/` | Bash and portable POSIX sh scripts |
| `ui-ux-design/` | Command-line interface design, usability, and accessibility |
| `documentation/` | Documentation, Markdown rewrapping, diagrams in Mermaid and draw.io, and document conversion |
| `writing/` | Plain-language prose |
| `research/` | Exhaustive research from external sources |
| `version-control/` | Git commits and recovery, history investigation, worktrees, and GitHub operations |
| `repository-maintenance/` | Repository setup, audits, landing documents, and TODO and backlog ledgers |
| `developer-environment/` | mise, Just, and chezmoi |
| `containers/` | Docker and Podman images and containers |
| `nix/` | Nix flakes, packaging, NixOS, Home Manager, direnv shells, and Nix secrets |
| `linux-administration/` | systemd units and networking, and offline apt package downloads |
| `secrets-and-encryption/` | SOPS, age, and hardware security keys |
| `embedded-linux/` | Yocto, Buildroot, kas, U-Boot, the Linux kernel, board bring-up, and device security |
| `embedded-debugging/` | GDB, debug probes and servers, serial consoles, and MCU and embedded Linux debugging |
| `reverse-engineering/` | Binary and firmware analysis, disassembly, emulation, and protocol reverse engineering |
| `agent-context/` | Agent instruction files, documentation layout for agents, prompts, and context compression |
| `agent-skills/` | Writing, reviewing, and syncing Agent Skills |
| `agent-workflows/` | Subagent dispatch, unattended runs, session handoffs and reflection, and command guards |

## How the skills are checked

Every skill passes the Agent Skills specification validator and a stricter local policy before it is committed.
Behaviour evaluations go further for the skills with an `evals/` folder: they run an agent on a real task with and
without the skill and grade the difference. [docs/evaluations/](docs/evaluations/README.md) holds the dated records.

## Using a skill

Copy a skill's folder, such as `engineering-pipeline/technical-design/`, into your agent's skills directory, for example
`~/.claude/skills/` for Claude Code. The folder needs nothing outside itself. Check the skill's `license` field
before reusing it; see [Licensing](#licensing).

## Working on the skills

You need [mise](https://mise.jdx.dev/). `mise install` provides every other tool `mise.toml` lists, at the
version `mise.lock` pins.

```sh
mise install
uv sync
uv run pre-commit install
just check
```

`just check` scans the whole history for secrets, then runs every pre-commit hook over the tree and both test
suites. `pre-commit install` also adds an identity check at commit and at push, which fails on any address other
than the author's GitHub noreply address, and runs the secret and address scan over each commit message. In a
fork, change that address in `checks/skill_checks/identity.py`.
[AGENTS.md](AGENTS.md) holds the authoring rules: where a new skill goes, how it is reviewed, and how it is
licensed.

## Layout

| Path | Holds |
| -- | -- |
| `<subject>/<skill>/` | Skills grouped by subject, such as `engineering-pipeline`, `python` or `embedded-linux` |
| `checks/` | The checks behind `just check` and their tests |
| `tests/` | Tests for scripts bundled inside skills |
| `docs/` | Dated evaluations, reviews, and research, the findings, and the skill conventions |

## Licensing

The original work is MIT-licensed ([LICENSE](LICENSE)). A skill adapted from elsewhere keeps its upstream
licence, such as `Apache-2.0` or `CC-BY-SA-4.0`, in its frontmatter `license` field. It records its sources in
its `ATTRIBUTIONS.md` and ships the upstream licence text as `LICENSE.upstream`.

## Where to go next

- [Engineering pipeline](engineering-pipeline/README.md): how the core engineering skills fit together, from an idea to
  verified work
- [Reverse engineering](reverse-engineering/README.md): binary and firmware investigation, analysis tools, and
  specialist techniques
- [Evaluations](docs/evaluations/README.md): dated model-run records, and how to run a behaviour evaluation
- [AGENTS.md](AGENTS.md): the authoring and review rules, for people and agents working here
- [TODO.md](TODO.md): the skill backlog and unevaluated candidate sources
- [SECURITY.md](SECURITY.md): how to report a vulnerability privately
- The `archived` branch: retired skills kept for reference, with why each was archived

## Writing your own skills

- [Agent Skills specification](https://agentskills.io/specification): the format every skill here follows
- [Anthropic, *Skill authoring best practices*](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices):
  how to structure, word, and test a skill
- [Anthropic, *Claude Code skills reference*](https://code.claude.com/docs/en/skills): the frontmatter fields
  Claude Code adds and how it uses them
- [mgechev/skills-best-practices](https://github.com/mgechev/skills-best-practices): a short, opinionated
  distillation that defers to Anthropic's guide
