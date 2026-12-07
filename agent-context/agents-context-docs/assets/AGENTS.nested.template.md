# AGENTS.md: <area>

\<One line saying which work this file covers, such as "Work inside `<dir>/`".>

<!--
  Keep CLAUDE.md as a symlink to this file, in this directory:  ln -s AGENTS.md CLAUDE.md
  Never use `ln -sf`. If CLAUDE.md already exists here as a real file, reconcile the two by hand instead.
  Delete this comment once the symlink is in place.

  Link this file from the root AGENTS.md with a plain list item, because Codex and Pi never load a file
  below the working directory:
  - [<dir>/AGENTS.md](<dir>/AGENTS.md): <what it covers>.

  Keep this file short. Repeat nothing from the root file, and keep the two from conflicting: a client that
  loads both puts the nearer file later, but none promises which one wins. Write each line as the rule
  stands now, and delete any section the area does not need.
-->

## Gotchas

\<One imperative line per gotcha: what to do, and the symptom that reveals it. Back each with a hook or check where
one can catch it. Keep dates, commit identifiers, and tool-version measurements out; they belong in a findings file.>

- `<what to do, or never do>`: `<what it looks like when it bites>`

## Commands

\<Commands that apply only to this area, with their flags: how to run one test, regenerate a file, or build this
part. Leave the runner's full recipe list in the runner.>

- `<command>`: `<what it does, and the constraint its runner does not state>`

## Conventions

\<Only what differs from the root or applies to this area alone, concrete enough that a diff shows whether it was
followed.>

- `<convention>`, never `<the alternative it replaces>`

## Documents

\<Delete if the area has no documents of its own.>

- [`<document>`](path): `<what it holds>`.
