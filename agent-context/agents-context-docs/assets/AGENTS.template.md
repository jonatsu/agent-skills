# AGENTS.md: <project>

\<One or two lines: what this repo is, from an agent's perspective. Not a README rehash.>

\<Keep the next line when the project states its goals, and delete it otherwise.>

- The project goals live in [`<goals file or section>`](path): `<owner>` decides any change to them; stop and
  ask before work that would break them.

<!--
  Keep CLAUDE.md as a symlink to this file:  ln -s AGENTS.md CLAUDE.md
  Never use `ln -sf`. If CLAUDE.md already exists as a real file, reconcile the two
  by hand instead. Delete this comment once the symlink is in place.
  Detail that applies to one area stays here until this file passes its budget, about 200 lines. Then move the
  largest areas into their own AGENTS.md, from AGENTS.nested.template.md, and link each from here.
  their own AGENTS.md, from AGENTS.nested.template.md, and link each from here.

  Every line below should provide something the agent cannot get by reading the repo.
  Write each line as the rule stands now; how it was learned belongs in a findings file or Git history.
  Delete any section the repository does not justify; an empty section costs the
  same as a full one.

  Stack, Commands, and Layout are the orientation every root file keeps, even
  where the facts are derivable. Fill them from the ecosystem the repo actually
  has: its manifest, its runner, its layout. If the repo has no ecosystem yet,
  leave out Stack and Commands rather than guessing one: a greenfield repo
  should not be committed to a package manager or test runner by its
  instruction file.
-->

## Boundaries

\<Every action an agent must not take without asking, first, so it reads them before anything else. Give each the
consequence it prevents and the cases exempt from it. Where the user must decide, give the exact question to ask.
Back each hard limit with a hook, permission, or CI gate where one can enforce it.>

- Never `<action>` without asking: `<the consequence it prevents>`. Exempt: `<cases>`.
- Before `<action>`, ask the user: "<the exact question>"
- When unsure whether a task is in scope or safe, stop and ask rather than guess.

## Gotchas

\<One imperative line per gotcha: what to do, and the symptom that reveals it. Gotchas come right after Boundaries
because an agent hits them on its first ordinary edit with nothing to warn it: generated files, files the build
ignores, ordering dependencies, silent failures, restart requirements. Back each with a hook or check where one can
catch it, such as a hook that fails when a generated file differs from its source, and keep the line.

Keep the evidence out of this file. No dates, commit identifiers, tool-version measurements, or accounts of
arrangements that have since been replaced. That material is read once a symptom appears, so it belongs in a
findings file below rather than in every session's context. Relocate it; never delete it to save room.>

- `<what to do, or never do>`: `<what it looks like when it bites>`

## Stack

- `<languages and versions>`, built with `<toolchain>`; versions are pinned in `<file>`.

## Commands

\<One line per repository-wide task with the exact command and its flags, using the runner's recipe name where one
exists. Name each repository-wide task once; the runner keeps its full recipe list, and an area's own commands go in
that area's AGENTS.md once it has one.>

- Build: `<command>`
- Test everything: `<command>`
- Lint and format: `<command>`
- Run: `<command>`
- Before calling work done: `<command>`. Report work done only once it passes and, after a push, every check
  the repository requires is green; report any check still running or that you can't see.

## Layout

\<One line per top-level area a newcomer must tell apart: what it holds, and which kind of change goes there. Link
the area's own AGENTS.md where it has one. Not a file tree. In a large repository, a table keyed by task
(`| Task | Location |`) finds the place faster than one line per directory.>

- `<dir>/`: `<what it holds>`; see \[`<dir>/AGENTS.md`\](<dir>/AGENTS.md)
- `<dir>/` looks like `<other dir>/` but is `<status>`; `<boundary>` exists because `<reason>`

## Conventions

\<Only what is evidenced in the repo: commit history, a contributing guide, an editorconfig. Concrete enough
that a diff shows whether it was followed. Not the language's general idioms, unless the repository departs from
what a model writes by default.>

- `<convention>`, never `<the alternative it replaces>`

## Writing

\<Keep this section unless the repository's own writing rules already cover it. It applies to every document,
including this file, whichever agent or skill writes it.>

- Write every document, for people or for agents, in plain language as ISO 24495-1:2023 defines it: wording,
  structure, and design so clear that readers easily find what they need, understand what they find, and use
  that information. Lead with the point, use familiar words and one term per concept, and keep sentences short.

## Environment

- `<VAR_NAME>`: `<purpose, and when it must be set>`

## Documentation

\<Delete if the repository has no `docs/` tree yet. Otherwise route to the hub once rather than inlining
what belongs in a genre beneath it. `context-architecture` owns which documents exist and how they are
organized; point here, do not enumerate genres.>

- Read when you need durable documentation beyond this file: [`docs/README.md`](docs/README.md) routes by
  genre.

\<Keep the next line when the repository keeps working notes, and delete it otherwise. Name the place the
repository uses. An agent writes working state without first asking where it belongs, so this is a rule rather
than a route.>

- Keep the state of multi-step work in working notes, `docs/<work>-notes.md`, listed in
  [`docs/README.md`](docs/README.md).

## Findings

\<Delete unless a gotcha above has evidence worth keeping. Otherwise put one entry per subject in the findings
tier, each holding the measurements, superseded arrangements, and reasoning behind the rules above.

Index them by symptom rather than by subject. An agent that recognizes what it is looking at will open the
entry; an agent reading a list of topics has no reason to. `context-architecture`'s worked default layout puts
these in `docs/findings.md`, split into `docs/findings/` once it passes 2,000 words; an existing repository
convention wins.>

Open the matching file when the symptom appears. Every rule above stands without it; these hold the evidence.

- Symptom `<what the agent observes going wrong>`: [`<finding>`](docs/findings.md#the-symptom) holds the evidence.

## Pointers

\<Delete if the repo has no nested instruction files beyond the ones Layout links, and no skills. Otherwise link
each remaining nested file with a plain list item, because Codex and Pi never load a file below the working
directory. A link here is a fallback, not delivery: put a rule the agent must not miss in a file
its client loads by itself, or in this file.>

- \[`<dir>/<subdir>/AGENTS.md`\](<dir>/<subdir>/AGENTS.md): `<what it covers>`.
- Before `<task>`: load the `<skill-name>` skill.

## Update triggers

\<Keep the first two rows, which hold the orientation current; delete the section only when the repo has no
manifest or runner yet. Freshness is part of done-ness, so when the left changes, update the right in the same
change.>

| When this changes | Update |
| -- | -- |
| `<manifest>`, `<runner file>`, `<toolchain pin>` | Stack and Commands above |
| A top-level directory appears or goes | Layout above |
| `<source of truth>` | `<doc or file that must resync>` |
