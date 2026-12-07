# Attributions

- Author: Joonas Onatsu
- License: `MIT`

The package adapts upstream material, whose MIT license requires its notice to travel with the material; keep
`LICENSE.upstream` with the skill.

## Third-party Sources

### Jesse Vincent: using-git-worktrees skill

- Source: <https://github.com/obra/superpowers>, `skills/using-git-worktrees/SKILL.md`
- License: `MIT`
- Version: `bc868020bbcec32bbaf9d6b51fa0538dba0b487f`

The skill is adapted from the upstream skill of the same name, rewritten around the official Git worktree model. It
keeps the upstream flow: detect an existing linked worktree, prefer the harness's own worktree mechanism, ask before
isolating, choose a location by declared preference, verify that a project-local directory is ignored, record a
baseline, and report readiness.

### Every: ce-worktree skill

- Source: <https://github.com/EveryInc/compound-engineering-plugin>, `skills/ce-worktree/SKILL.md`
- License: `MIT`
- Version: `fc5b828b43fbed47dc05e07dd9d1967b0b1bce13`

Two ideas came from this skill, written independently with nothing copied: checking a ref out in the current linked
worktree rather than nesting another, and reporting where a branch is already checked out instead of forcing a
second checkout of it.
