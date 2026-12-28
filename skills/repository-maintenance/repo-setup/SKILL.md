---
name: repo-setup
description: "Set up a repository's baseline files and hygiene hooks (.gitignore, .editorconfig, .gitattributes, pre-commit with formatter, linter, and secret-scanning hooks). Use before running git init or creating a repository, for a prototype, experiment, or drafting workspace too; when asked to set up, bootstrap, or refresh one; or to add or fix named baseline files or hooks. Not for a README alone (writing-readmes), other common documents alone (common-repo-documents), checker audits (repo-audit), or commits (git-commits-and-recovery)."
license: MIT
metadata:
  author: Joonas Onatsu
---

# Repository Setup

Apply an opinionated repository baseline without erasing established project conventions. The bundled
configurations encode the author's personal preferences; treat them as deliberate defaults. Repository evidence
and explicit user choices take precedence when they conflict with those defaults.

This skill owns baseline files and repository-local hygiene hooks. Neighbouring work has its own skill:

- `writing-readmes` owns the README, and `common-repo-documents` the other common documents, such as `CONTRIBUTING.md`.
- `repo-audit` audits an established repository's checkers and tracked files.
- `git-commits-and-recovery` owns commits, branches, recovery, and history rewriting.
- `git-history-investigation` answers history questions, and `using-git-worktrees` covers worktrees.
- `agents-context-docs` covers agent instruction files.

## Choose the Task

- **Start light:** a new repository for a prototype, an experiment, or drafts whose direction isn't settled. When it's
  unclear whether the workspace should become a repository at all, ask once before creating it. Adapt the official
  `.gitignore` to the paths the project generates. From the bundled pre-commit profile, take one credential scanner and
  the formatter and linter hooks for the languages present, with only the companion files those hooks read, and install
  them once Git is initialized. Write a short root `AGENTS.md` orientation of verified facts and commands, with
  `agents-context-docs` when it is available. A request that settles this scope needs no separate plan. When someone
  else needs to run or contribute to the project, or a release is planned, offer the documents or checks that work
  needs, and settle the versioning scheme as "Choose a Versioning Scheme" says. Offer the full bootstrap when the user
  wants a maintained baseline, `project-quality` when maintainability is in scope, and `defining-goals` when the
  project's purpose or constraints need setting.
- **Targeted change:** add or revise named baseline files or hooks. Inspect only the affected files, their consumers,
  and the repository's existing conventions. A request for one file is not a request for an audit.
- **Bootstrap:** establish a baseline in a new or nearly empty repository. Load `writing-readmes` for its README and
  `common-repo-documents` for its other common documents when they are available. Without them, write a short README
  that says what the project is, how to start, and its status, and list the other common documents as follow-ups.
  When the project records neither a quality bar nor a decision to go without one, offer to set one while the scope
  is agreed: through `defining-goals` when the project's goals are being set, or with `project-quality`'s Set the
  bar mode otherwise. Without either skill, ask which qualities matter most and record a check for each where the
  user chooses. A split from an existing repository must also carry the in-flight state about the moved part. That
  state includes open review items, TODO and backlog entries, notes, and plans. The bootstrap is done only when all of
  it has moved or been rewritten. Write the root `AGENTS.md` with `agents-context-docs` when it is available.
- **Refresh:** compare an established repository with the preferred baseline, then fill approved gaps and
  leave healthy files as they are.

Use Bootstrap when the request calls for a full baseline, and keep changes to named files or hooks in Targeted change.
Route a follow-up that must outlive the task to the project's existing ledger, with `work-tracking-docs` when it is
available, or agree its home before creating the first one.

## Work Proportionately

1. Inspect the relevant repository state, existing files, configured checks, and instructions.
2. Resolve only the choices that the repository and the request leave open. Ask when a missing choice decides
   the license, public behavior, repository visibility, governance model, toolchain, a destructive target, or
   an outward-facing action.
3. When the project will publish releases, settle its versioning scheme as "Choose a Versioning Scheme" says, so the
   README and other documents in the plan can record it.
4. For bootstrap, refresh, or ambiguous work, propose a plan naming each file to create, adapt, preserve, or skip. Get
   approval for the scope the request did not settle. A request naming its files or changes already authorizes them.
5. Apply the smallest coherent delta, and keep existing content unless the user authorized replacing it.
6. Validate each changed artifact with its real consumers and the repository's checks.
7. Report completed work, deferred findings, and external settings that still need the user's action.

## Apply the Preferred Baseline

Use assets as starting points after inspecting the repository. The README belongs to the `writing-readmes` skill,
and the other common documents (LICENSE, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT, the issue and pull request
templates, and their kin) to the `common-repo-documents` skill. Each holds its templates. On a bootstrap or refresh, load
them for those files when they are available.

- `.gitignore`: Retrieve the applicable official GitHub template and adapt it to confirmed generated files.
- `.editorconfig`: The bundled profile deliberately uses two spaces as the fallback and supplies targeted
  overrides. Preserve these personal defaults for a new baseline; reconcile them with established project
  conventions during refresh work.
- `.gitattributes`: Keep the bundled cross-platform text, script, document, serialization, image, archive, and
  patch rules unless repository evidence requires a narrower adaptation.
- `.pre-commit-config.yaml`: The bundled asset is the full preferred profile: pre-commit-hooks, Betterleaks, Secretlint,
  EditorConfig checking, YAML and Markdown formatting and linting, a local invisible-character check for Markdown,
  ShellCheck, and shfmt. Use the complete profile when the user requests the preferred baseline, minus the hooks for
  file types the repository neither has nor plans to have, and their companion files. A hook's own configuration file
  does not count as a file of that type. Make only the requested delta when extending an established configuration. The
  bundled hook revisions are a snapshot: run `pre-commit autoupdate` before first use, unless the user or repository
  pins them for a reason. Secretlint, configured
  by `.secretlintrc.json`, catches what a credential scanner does not look for: the committing user's home path and
  `.env` files. It needs Node.js 22 or later. When the user wants more data kept out of commits, such as email
  addresses or internal host names, add pattern rules. The adaptation notes below describe how. It installs a pre-push
  hook too, which reruns the checking hooks on the files a push changes, read from the working tree, so a lint failure
  stops at the push rather than reaching the remote. When several branches are pushed at once, pre-commit checks only
  the first one's range. Keep a hook that rewrites files, or reads only staged changes, at `stages: [pre-commit]`.
- `.githooks/`: for a repository that doesn't use the pre-commit framework. `pre-push` runs the repository's own lint or
  check recipe before every push: take the command from its runner, such as `make lint`, `just check`, or
  `npm run lint`, and set it up by default. `commit-msg` refuses attribution trailers and "Generated with <tool>"
  footers. Add it only when the user wants them kept out: it stops an accidental trailer before it needs a history
  rewrite. Before setting `core.hooksPath`, check `git config --get core.hooksPath` and the executable hooks in
  `.git/hooks`, such as Git LFS's: the setting switches those off, so move them into `.githooks` or call them from
  there first. Then wire the hooks with a recipe that runs `git config core.hooksPath .githooks`, and keep them
  executable. While `core.hooksPath` is set, `pre-commit install` refuses to run, so a repository on the framework wires
  `commit-msg` as a local hook at `stages: [commit-msg]` and adds `commit-msg` to `default_install_hook_types`.
- `.shellcheckrc`: The companion to the ShellCheck hook above, and the one place its options belong. The hook, an editor
  extension, and a direct CLI run all read it, so per-tool arguments drift apart. The bundled profile enables every
  optional check and disables two by name, with the reason attached to each. Adopting it in an established repository
  turns the whole shell tree red at once. The file's own comments carry the sweep procedure and the trap that makes a
  sweep look finished when it is not.

Read [config-adaptation-notes.md](references/config-adaptation-notes.md) before copying or changing a
configuration asset.

### Choose a Versioning Scheme

When a project will publish releases and has no versioning practice yet, ask the user which scheme to use before the
first release, and propose [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html) as the default. A project
that already has a scheme keeps it, whether its documentation, its release configuration, or its tags show it, such as
calendar versioning. Record the choice where readers look for it: the README's status or versioning section, and the
release steps in `CONTRIBUTING.md` when the project has one. Under Semantic Versioning, also state what the public API
covers, because the version number signals changes to that API only. Below 1.0.0 it promises no compatibility, so
never describe a 0.x release as stable.

### Configuration Compatibility

Treat each formatter and linter pair as a pipeline. Run modifying hooks in configured order, run checking
hooks afterward, then repeat the complete sequence. A compatible configuration reaches a fixed point: the
second pass changes nothing and every checker succeeds.

Change a setting that both tools own only after exercising it on a representative fixture. The documentation of either
tool alone does not predict the pair. This matters most for Markdown list markers and numbering, line wrapping, hard
line breaks, frontmatter, tables, YAML aliases and comments, and shfmt's EditorConfig extensions.

Keep explanatory comments attached to retained settings. They record why patches and diffs avoid rewriting,
Markdown may preserve trailing spaces, Makefiles use tabs, and `[[shell]]` is a shfmt extension rather than a
standard EditorConfig section.

### Wrap Markdown Prose With Hard Breaks

The preferred convention wraps Markdown prose at the line limit. Every line of a paragraph but the last ends with a
trailing-backslash hard break (`\`). A soft wrap is short only in the raw file: the rendered page joins it into one long
line. The backslash, rather than two trailing spaces, stays visible and survives editors that trim whitespace. Where a
repository already soft-wraps by convention, keep its convention.

To rewrap long prose, load `markdown-rewrap-and-checks` and follow its rewrap instructions.
Typically this follows enabling Markdown hooks on existing documents.

## Preserve Safety Boundaries

- Leave the license, visibility, governance model, runtime, and framework to the user's choice.
- Take tool versions, paths, and commands from the repository or the user; a placeholder is better than a
  plausible invention.
- Describe a staged-diff secrets hook as covering new commits only, never as a history scan.
- Run one credential scanner: Betterleaks by default, or Gitleaks or Secretlint's recommended preset when the
  repository or the user selects it. Secretlint's home-path, dotenv, and pattern rules may run beside it, since
  they cover what it does not.
- Treat GitHub settings, CODEOWNERS, Dependabot, CI, releases, and history rewrites as separate requests. List
  them as follow-ups rather than applying them as part of setup; `github-ops` owns the GitHub ones.

## Verify Completion

Check the exact files changed:

- the official ignore templates were used when applicable;
- configurations contain no unresolved placeholders or settings for tools the repository does not use;
- formatting and linting configurations reach a clean second pass on representative files;
- the selected hooks are installed, and each passes a clean file and fails a synthetic bad input; report an uninstalled
  or unverified hook as pending;
- where pre-push is installed, it runs and fails on a planted lint error;
- an opt-in `commit-msg` hook rejects a test commit that carries a refused trailer;
- where the project will publish releases, the README records its versioning scheme;
- repository checks pass without weakening existing gates.

Report exact validation results and untested environments.

## Assets

Repository configuration: `.editorconfig`, `.gitattributes`, `.pre-commit-config.yaml`, `.markdownlint-cli2.jsonc`,
`.mdformat.toml`, `.secretlintrc.json`, `.shellcheckrc`, `.yamlfmt.yaml`, and `.yamllint.yaml`. Git hooks:
`.githooks/pre-push` and `.githooks/commit-msg`.

## Provenance

See [ATTRIBUTIONS.md](ATTRIBUTIONS.md) for the sources behind the Secretlint guidance and the `commit-msg` hook.
