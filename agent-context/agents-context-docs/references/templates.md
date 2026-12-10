# Instruction File Shapes

Use these shapes only during initialization or a structural rewrite. Include a section only when verified
repository knowledge earns the recurring context cost.

## File Shapes

- **Root `AGENTS.md`:** what the repository is, in a few lines; its languages and main tools; the rules every session
  needs; the commands for repository-wide work; and a linked list of the nested files and documents, each with what it
  covers. Text that applies to one area stays here until the file passes its budget, about 200 lines; then the largest
  areas move out.
- **Nested `AGENTS.md`:** one line saying which work it covers, then that area's commands, conventions, and traps, and
  links to its own documents. Keep it short, repeat nothing from the root, and keep the two from conflicting: a client
  that loads both puts the nearer file later, but none promises which one wins. Example: the root says "Tests use
  pytest; run them with `just test`", and `tests/AGENTS.md` says how the suite is laid out, how to run one test, which
  fixtures exist, and what a new test needs.
- **`CLAUDE.md`:** a symlink to the `AGENTS.md` beside it, or, in a checkout without symlinks, a file holding only
  `@AGENTS.md`, at the root and in every nested directory.

Examples of the split, each a line in the root and the detail in the area's own file:

- `tests/`: the root says "Tests use pytest; run them all with `just test`". `tests/AGENTS.md` gives the suite's
  layout, how to run one test, the shared fixtures, the markers, and what a new test needs.
- `migrations/`: the root says "Schema changes go through Alembic migrations; never edit an applied migration".
  `migrations/AGENTS.md` says how to generate one, that every upgrade needs its downgrade, and how to try it on a copy
  of the database.
- `deploy/`: the root says "Never apply anything in `deploy/` without asking". `deploy/AGENTS.md` lists the
  environments, the plan and apply commands, where each secret comes from, and how to roll back.
- `web/` and `server/` in one repository: the root says "TypeScript front end in `web/`, Go back end in `server/`".
  Each area's file has its own toolchain, lint and test commands, and the step that regenerates the API client.
- `src/generated/`: the root keeps the one rule an agent can break from anywhere, "Never edit `src/generated/`;
  regenerate it". `src/generated/AGENTS.md` says which command regenerates what, and from which source.
- `firmware/boards/`: the root says "Board support lives in `firmware/boards/<board>/`". Each board's file has its
  flashing command, its debug probe, and its pin and clock quirks.
- `docs/`: the root links the documentation index. `docs/AGENTS.md` has the house style, the site build command, and
  where diagrams and their sources live.
- `third_party/`: the root says "Never modify `third_party/`". `third_party/AGENTS.md` says how each vendored library
  is updated and where its patches are kept.

Lines that earn their load, each a different kind of rule:

- Point to the source, not a copy: "Take the allowed pull request title tags from `allowedTags` in
  `.github/workflows/title-check.yml`, never from a copied list, this file included."
- Mark a trust boundary: "A security check that hits an error denies: unparseable input, a failed lookup, and an
  unknown `switch` case all deny."
- Name the question to settle first: "Before changing packet handling, establish which of the three forwarding modes
  the change applies to, and what it does in the other two."
- Give a command its safety condition: "Run the daemon only on a throwaway VM, and run `<teardown>` on every exit path."
- Say how far to trust review bots: "Check a bot's finding against the code before changing anything. Treat a security
  finding as real until disproved, and report it to the user."
- State a choice that departs from the model's default: "Value types are frozen `attrs` classes, never
  `dataclasses`", backed by a linter rule such as Ruff's `banned-api`.

## Root File

```markdown
# <Project Name>

<One sentence that distinguishes this repository for an agent.>

- The project goals live in [<goals file or section>](<path>): <owner> decides any change to them; stop and ask
  before work that would break them.

## Boundaries

- Never `<action>` without asking: `<the consequence it prevents>`. Exempt: `<cases>`.
- Before `<action>`, ask the user: "<the exact question>"
- When unsure whether a task is in scope or safe, stop and ask rather than guess.

## Gotchas

- `<what to do, or never do>`: `<failure symptom or consequence>`

## Stack

- `<languages and versions>`, built with `<toolchain>`; versions are pinned in `<file>`.

## Commands

- Build: `<command>`
- Test everything: `<command>`
- Lint and format: `<command>`
- Run: `<command>`
- Before calling work done: `<command>`. Report work done only once it passes and, after a push, every check
  the repository requires is green; report any check still running or that you can't see.

## Layout

- `<dir>/`: `<what it holds>`; see [`<dir>/AGENTS.md`](<dir>/AGENTS.md)

## Conventions

- `<concrete, repository-evidenced convention>`

## Writing

- Write every document, for people or for agents, in plain language as ISO 24495-1:2023 defines it: readers
  easily find what they need, understand what they find, and use that information.

## Documentation

Route to the hub; do not inline what belongs in a genre beneath it.

- Read when `<the reader needs durable documentation beyond this file>`: [documentation hub](docs/README.md)
  routes by genre.

## Findings

Open the matching file when the symptom appears.

- Symptom `<what the agent observes going wrong>`: [`<finding>`](docs/findings.md#the-symptom) holds the evidence.

## Pointers

Link every nested file that Layout does not already link, so Codex and Pi, which never load a file below the working
directory, still find it.

- [`<dir>/<subdir>/AGENTS.md`](<dir>/<subdir>/AGENTS.md): `<what it covers>`.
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
`documentation-architecture` skill's job. Its worked default layout puts findings in `docs/findings.md`, split into
`docs/findings/` once it passes 2,000 words, and an existing repository convention wins over both.

Keep Stack, Commands, and Layout: they are the orientation `SKILL.md` requires, one line per fact. Delete other
sections that would contain a runner's full recipe list, a file tree, generic advice, or a README summary. The
fillable versions are `../assets/AGENTS.template.md` for the root file and
`../assets/AGENTS.nested.template.md` for a nested file.

Keep `Writing` by default. It sets the writing standard for every document the repository's agents produce, so
documents written without a writing skill still follow it. Delete it only when the repository's own writing
rules already cover plain language.

Keep the goals line when the project states its goals, so every session loads where they live and who decides
a change. `Boundaries` comes first and collects every action that needs the user's approval, so an agent reads them
before anything else; back each hard limit with a hook, permission, or CI gate where one can enforce it.
`Gotchas` follows it, before the orientation, because an agent meets those traps on its first ordinary edit, and a
trap read after that edit has already sprung.

`Gotchas` holds one imperative line per entry. Its supporting evidence, meaning dates, commit identifiers,
tool-version measurements, and superseded arrangements, goes to a findings file instead, indexed by symptom.
`Findings` and `Pointers` route differently and both can apply: `Pointers` sends an agent to a scope before it
starts work, while `Findings` sends it to evidence after something has already gone wrong.

## Nested File

Use a nested file when a subtree has instructions that matter only to work inside it. Fill it from
`../assets/AGENTS.nested.template.md`, add its `CLAUDE.md` symlink, and link it from the root file with a plain list
item.

```markdown
# <Area Name>

<Which work this file covers.>

## Gotchas

- `<what to do, or never do>`: `<failure symptom or consequence>`

## Commands

- `<command that applies only here>`: `<its flags and constraints>`

## Conventions

- `<convention that differs from the root, or that only this area needs>`

## Documents

- [`<document>`](<path>): `<what it holds>`.
```

The same split applies here. A nested file inherits the root file's findings directory rather than starting its own,
unless the area indexes its own evidence.

## llms.txt

Use `../assets/llms.template.txt` only when the user requests a documentation index. Keep an H1, an optional
summary blockquote, H2 groups of resolving links, and an `Optional` group last. Do not place agent
instructions in it.
