# Instruction File Shapes

Use these shapes only during initialization or a structural rewrite. Include a section only when verified
repository knowledge earns the recurring context cost.

## Root File

```markdown
# <Project Name>

<One sentence that distinguishes this repository for an agent.>

- The project goals live in [<goals file or section>](<path>): <owner> decides any change to them; stop and ask
  before work that would break them.

## Stack

- `<languages and versions>`, built with `<toolchain>`; versions are pinned in `<file>`.

## Commands

- Build: `<command>`
- Test everything: `<command>`; one test: `<command>`
- Lint and format: `<command>`
- Run: `<command>`

## Layout

- `<dir>/`: `<what it holds>`; `<which changes go here>`

## Conventions

- `<concrete, repository-evidenced convention>`

## Boundaries

- Never `<action>` without asking: `<the consequence it prevents>`
- When unsure whether a task is in scope or safe, stop and ask rather than guess.

## Writing

- Write every document, for people or for agents, in plain language as ISO 24495-1:2023 defines it: readers
  easily find what they need, understand what they find, and use that information.

## Gotchas

- `<what to do, or never do>`: `<failure symptom or consequence>`

## Documentation

Route to the hub; do not inline what belongs in a genre beneath it.

- Read when `<the reader needs durable documentation beyond this file>`: [documentation hub](docs/README.md)
  routes by genre.

## Findings

Open the matching file when the symptom appears.

- Symptom `<what the agent observes going wrong>`: [`<finding>`](docs/findings.md#the-symptom) holds the evidence.

## Pointers

Open the matching file before working in its area.

- Read before touching `<path or glob>`: [`<instruction file>`](path/to/AGENTS.md) covers `<scope>`.
- Before `<task>`: load the `<skill-name>` skill.

## Update triggers

When the left changes, update the right in the same change.

| When this changes | Update |
|---|---|
| `<source of truth>` | `<doc or file that must resync>` |
```

The always-loaded instruction file (the `AGENTS.md` or `CLAUDE.md` an agent loads in every session) routes to
`docs/README.md` and to the findings and scoped-instruction files above; it does not
enumerate the genres beneath the hub. Which documents exist and how they are organized is the
`context-architecture` skill's job. Its worked default layout puts findings in `docs/findings.md`, split into
`docs/findings/` once it passes 2,000 words, and an existing repository convention wins over both.

Keep Stack, Commands, and Layout: they are the orientation `SKILL.md` requires, one line per fact. Delete other
sections that would contain a runner's full recipe list, a file tree, generic advice, or a README summary. The
fillable version is `../assets/AGENTS.template.md`.

Keep `Writing` by default. It sets the writing standard for every document the repository's agents produce, so
documents written without a writing skill still follow it. Delete it only when the repository's own writing
rules already cover plain language.

Keep the goals line when the project states its goals, so every session loads where they live and who decides
a change. `Boundaries` collects every action that needs the user's approval, so an agent finds them without
reading the whole file; back each hard limit with a hook, permission, or CI gate where one can enforce it.

`Gotchas` holds one imperative line per entry. Its supporting evidence, meaning dates, commit identifiers,
tool-version measurements, and superseded arrangements, goes to a findings file instead, indexed by symptom.
`Findings` and `Pointers` route differently and both can apply: `Pointers` sends an agent to a scope before it
starts work, while `Findings` sends it to evidence after something has already gone wrong.

## Package File

Use a package file when its instructions differ materially from the root. Add the verified filename adapter
beside it and a trigger-keyed route in the root file.

```markdown
# <Package Name>

<What differs from the repository root.>

## Usage

- `<non-obvious usage constraint>`

## Dependencies

- `<ordering or initialization dependency the manifest does not show>`

## Gotchas

- `<package-specific failure mode>`
```

The same split applies here. A package file inherits the root file's findings directory rather than starting
its own.

## llms.txt

Use `../assets/llms.template.txt` only when the user requests a documentation index. Keep an H1, an optional
summary blockquote, H2 groups of resolving links, and an `Optional` group last. Do not place agent
instructions in it.
