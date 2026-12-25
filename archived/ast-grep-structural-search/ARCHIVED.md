# ast-grep-structural-search, archived 2026-12-25

Retired at the user's direction because the ast-grep tools are no longer installed, so every step in the skill names
a command the agents cannot run.

## What it was

A skill for searching, mapping, and rewriting code by its syntax tree with ast-grep: outlining long code or Markdown
before a ranged read, matching constructs that text search cannot express, writing and debugging patterns and YAML
rules, and applying mechanical rewrites across files. Its references hold the outline workflow, the rule syntax, and
worked examples.

## Where it was deployed

It lived in `development/` on `main` and reached every agent the installing configuration serves, until that
configuration's pin moved past its removal. Its `SKILL.md` here is byte-identical to `main` at `add9340`. No skill
replaces it; `rg` and a language server cover search and symbol lookups.

## Reviving it

Install the ast-grep CLI again, then `git checkout archived -- archived/ast-grep-structural-search` on
`main` and move it back to `development/ast-grep-structural-search`. Its licence files, `LICENSE.upstream` and
`LICENSE.ast-grep-mcp`, must travel with it.
