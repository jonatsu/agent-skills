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
| [`engineering-pipeline/`](skills/engineering-pipeline/) | Taking work from an idea through goals, specs, design, and planning to verified implementation, and `project-quality` for a whole-project review |
| [`review/`](skills/review/) | Reviewing changes, plans, designs, security, and conformance to a spec |
| [`development/`](skills/development/) | Coding standards, test strategy, test-first development, and finding a failure's root cause |
| [`programming-languages/python/`](skills/programming-languages/python/) | Python style, typing, errors, architecture, async, parallelism, testing, and project tooling |
| [`programming-languages/rust/`](skills/programming-languages/rust/) | Rust style, errors, async, testing, and Unix processes |
| [`programming-languages/c-and-cpp/`](skills/programming-languages/c-and-cpp/) | C and C++ style and testing |
| [`programming-languages/shell-scripting/`](skills/programming-languages/shell-scripting/) | Bash and portable POSIX sh scripts |
| [`ui-ux-design/`](skills/ui-ux-design/) | Command-line interface design, usability, and accessibility |
| [`documentation/`](skills/documentation/) | Documentation, Markdown rewrapping, and document conversion |
| [`diagrams/`](skills/diagrams/) | Choosing a diagram and its notation, and diagrams in Mermaid, PlantUML, draw.io, and hand-laid SVG |
| [`writing/`](skills/writing/) | Plain-language prose |
| [`research/`](skills/research/) | Exhaustive research from external sources |
| [`version-control/`](skills/version-control/) | Git commits and recovery, history investigation, worktrees, and GitHub operations |
| [`ci-cd/`](skills/ci-cd/) | GitHub Actions and GitLab CI pipelines, GitLab runners, and CI/CD secrets |
| [`repository-maintenance/`](skills/repository-maintenance/) | Repository setup, audits, landing documents, and TODO and backlog ledgers |
| [`developer-environment/`](skills/developer-environment/) | mise, Just, GNU Make, and chezmoi |
| [`containers/`](skills/containers/) | Docker and Podman images and containers |
| [`nix/`](skills/nix/) | Nix flakes, packaging, NixOS, Home Manager, direnv shells, and Nix secrets |
| [`linux-administration/`](skills/linux-administration/) | systemd units and networking, and offline apt package downloads |
| [`secrets-and-encryption/`](skills/secrets-and-encryption/) | SOPS, age, and hardware security keys |
| [`embedded-development/embedded-linux/`](skills/embedded-development/embedded-linux/) | Yocto, Buildroot, kas, U-Boot, the Linux kernel, board bring-up, and device security |
| [`embedded-development/embedded-debugging/`](skills/embedded-development/embedded-debugging/) | GDB, debug probes and servers, serial consoles, and MCU and embedded Linux debugging |
| [`reverse-engineering/`](skills/reverse-engineering/) | Binary and firmware analysis, disassembly, emulation, and protocol reverse engineering |
| [`agents/agent-context/`](skills/agents/agent-context/) | Agent instruction files, documentation layout for agents, prompts, and context compression |
| [`agents/agent-skills/`](skills/agents/agent-skills/) | Writing, reviewing, and syncing Agent Skills |
| [`agents/agent-workflows/`](skills/agents/agent-workflows/) | Subagent dispatch, unattended runs, session handoffs and reflection, and command guards |

## How the skills are checked

Every skill passes the Agent Skills specification validator and a stricter local policy before it is committed.
A skill's `evals/` folder holds its evaluation cases. A behaviour evaluation runs an agent on a real task with and
without the skill and grades the difference. The run results are the dated records in
[docs/evaluations/](docs/evaluations/README.md). [`evaluations/`](evaluations/README.md) can run a skill's cases
as agent runs; it is optional, and a fork gets `just check` green without promptfoo and without a login.

## Using a skill

Copy a skill's folder, such as `skills/engineering-pipeline/technical-design/`, into your agent's skills directory, for
example `~/.claude/skills/` for Claude Code. The folder works without anything outside itself, but keep its licence
notices with the copy. The MIT licence requires its notice in every copy, so when the skill's `license` field includes
`MIT`, copy the root [LICENSE](LICENSE) file along with it. If the folder has a `LICENSE.upstream` file, keep that too.
[Licensing](#licensing) explains the other licences.

## Working on the skills

You need [mise](https://mise.jdx.dev/). `mise install` provides every other tool `mise.toml` lists, at the
version `mise.lock` pins. Activate mise in your shell as well, because only an activated shell puts those tools on
your `PATH`. The `eval` line below is for bash; the
[mise getting-started guide](https://mise.jdx.dev/getting-started.html#activate-mise) gives the line for other shells
and for adding it to your shell's startup file.

```sh
mise install
eval "$(mise activate bash)"
uv sync
uv run pre-commit install
```

In a fork, set your own identity before the first check. The commit-identity hook accepts only the GitHub noreply
address in `checks/skill_checks/identity.py`, and `just check` runs that hook. Replace the address there with your
own noreply address, and set the same address with `git config user.email`.

```sh
just check
```

The first run downloads the environments pre-commit builds for the hooks, including Node and Go, so it needs
network access and takes a while. `just check` scans the whole history for secrets, runs the commit-stage hooks over
the tree, and runs both test suites. It does not run the commit-message hook or the push hook. `pre-commit install`
wires both to Git. On `git commit`, Secretlint rejects a message that contains a home-directory path or an email address
other than the noreply and reserved example ones. On `git push`, an identity check fails if any commit you publish
carries another address.

[AGENTS.md](AGENTS.md) holds the authoring rules: where a new skill goes, how it is reviewed, and how it is
licensed.

## Layout

| Path | Holds |
| -- | -- |
| `skills/<group>/<skill>/` | Skills grouped by subject, with some groups inside a parent folder such as `programming-languages/` |
| [`skills-refactoring/`](skills-refactoring/) | The refactoring procedure, the rename list, and drafts of new skills with their testing plan, not ready for use yet |
| [`checks/`](checks/) | The checks behind `just check` and their tests |
| [`tests/`](tests/) | Tests for scripts bundled inside skills |
| [`evaluations/`](evaluations/README.md) | Optional agent runs of the skills' eval cases |
| [`docs/`](docs/) | Dated evaluations, reviews, and research, the findings, and the skill conventions |

## Licensing

The original work is MIT-licensed ([LICENSE](LICENSE)). A skill adapted from elsewhere keeps its upstream
licence, such as `Apache-2.0` or `CC-BY-SA-4.0`, in its frontmatter `license` field. It records its sources in
its `ATTRIBUTIONS.md` and ships the upstream licence text as `LICENSE.upstream`.

## Where to go next

- [Engineering pipeline](skills/engineering-pipeline/README.md): how the core engineering skills fit together, from an
  idea to verified work
- [Reverse engineering](skills/reverse-engineering/README.md): binary and firmware investigation, analysis tools, and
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
