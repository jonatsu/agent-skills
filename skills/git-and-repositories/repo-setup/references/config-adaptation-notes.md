# Config adaptation notes

These assets encode the author's preferred repository baseline. Preserve the profile for a new repository;
adapt it when an established repository already carries deliberate conventions.

- Preserve patch/diff safety by default. Formatters, fixing hooks, and Git's own whitespace handling
  (`apply.whitespace=fix`, `git diff --check`) must not rewrite or flag `*.patch` or `*.diff` files unless the
  repository explicitly requests it. That takes the hook exclusions, the EditorConfig section, and
  `-text -whitespace` in `.gitattributes` together.
- Add repo-specific exclusions only after confirming generated, vendored, or archived paths with the
  maintainer. Examples: generated docs, snapshots, or bundled third-party directories.
- Keep the active YAML, Markdown, and shell hooks when applying the preferred profile. Add further
  stack-specific hooks only after confirming the stack. Examples include Compose or Kubernetes schema
  checks, language formatters, framework linters, dependency scanners, or release-note validators.
- Add branch protection hooks only after confirming branch names and workflow.
- Wire config to repo-specific ignore files only when a repo wants `.gitignore`-driven ignores, and document why.
- Let mdformat be the only Markdown writer and keep markdownlint report-only. Use markdownlint's built-in
  frontmatter handling; a custom regex can expose the closing delimiter as a heading.
- Leave Markdown indentation to mdformat: keep `indent_size = unset` in `.editorconfig`'s Markdown section. An
  ordered-list continuation indents to the item's content column, three spaces after `1. `, and a code block keeps
  its own indentation, so editorconfig-checker fails ordinary Markdown under any fixed indent size.
- Leave Python continuation lines to a formatter such as `ruff format`, which rewrites them as hanging indents.
  editorconfig-checker reports a continuation aligned with its opening bracket, which PEP 8 allows, as wrong
  left-padding whenever the bracket's column is not a multiple of `indent_size`. A repository that keeps such
  hand-aligned code can pass `args: [-disable-indent-size]` to the hook: that drops only the multiple-of-N rule, and
  tabs where `.editorconfig` asks for spaces still fail.
- Put every formatter option in the tool's own configuration file, such as `.mdformat.toml`, never only in the hook's
  `args`. An editor or a direct run reads the file and never sees the hook, so it formats differently: without
  `--number`, mdformat renumbers a `01.` list to `1.`. A direct run also lacks the plugins the hook pins, so format
  through the hook: `pre-commit run mdformat --files <paths>`.
- Configure markdownlint with descriptive rule aliases such as `ul-style`; put the corresponding `MDxxx`
  identifier in the adjacent comment. Parameterized rules use an object value such as
  `"ul-style": { "style": "consistent" }`, not a bare style string.
- Keep markdownlint's unordered-list style (MD004) off. mdformat writes `-` for every bullet and `*` only for a list
  that directly follows another, because CommonMark joins adjacent lists that share a marker. Every MD004 style
  either fails that output or adds nothing.
- Keep MD060 table-column styling disabled. markdownlint 0.41.0 lost table content under it, and later versions
  were checked only on narrow cases.
- Set mdformat-gfm's `[plugin.tables]` `compact_tables = true`. Padded cells widen to the longest row in the column, so
  editing one long prose cell repads and rewrites every line of the table. Compact tables drop that padding without
  changing GitHub's rendered output. The setting needs mdformat-gfm 1.0.0 or later. The table rules MD055 (pipe style),
  MD056 (column count), and MD058 (blank lines around tables) still pass. Compact tables change only cell width, not
  pipes, column count, or surrounding blank lines.
- Mirror every Markdown exclusion in pre-commit's `exclude` and markdownlint-cli2's `ignores`. A stale entry
  in either layer silently creates format-only or lint-only coverage.
- Neither Markdown hook sees a non-breaking space. U+00A0 is not whitespace to a parser, so a nested item or fence
  indented with one leaves its parent block. The linter then reports a broken list or a missing blank line somewhere
  that reads as correct in every editor. Measured on mdformat 1.0.0 and markdownlint-cli2 0.23.2: a hard tab in that
  position fails MD010, while both hooks pass a U+00A0 file and leave the character intact. The shipped
  `markdown-nbsp-indent` hook closes the gap. Keep it report-only so mdformat stays the sole writer; `language: pygrep`
  is built into pre-commit, so it adds no dependency.
- Scope an invisible-character hook to the leading whitespace run rather than banning the character. A mid-line U+00A0
  is legitimate typography, as in `5000<U+00A0>ms`, and harms no block structure, so a blanket pattern fails honest
  prose. Write the UTF-8 bytes out and use alternation instead of a character class. Pygrep compiles the entry as a
  bytes regex, where `[\xc2\xa0]` matches each byte alone and fires on the tail of characters such as `à` (`\xc3\xa0`).
  Single-quote the entry so YAML keeps the backslashes. Select files with `types_or: [markdown, mdx]`, because identify
  tags `.mdx` as `mdx` rather than `markdown`. A plain `types: [markdown]` reports "no files to check" on every MDX
  file.
- Prove any check-only hook with both controls before trusting it. One file that must fail, one that must pass,
  and then the whole tree. A pattern that never matches and a pattern that matches everything are
  indistinguishable from a working one on a tree that happens to be clean. Each control must fail for the reason
  under test, so read its output, not only its exit code: a hook that errors out, such as a scanner that skips the
  path it was given, fails the must-fail case for the wrong reason.
- Give wrapping to one tool. The shipped profile uses mdformat `wrap = "keep"`. Markdownlint supplies the numeric
  ceiling, 120 for prose and headings, and EditorConfig deliberately leaves Markdown line length unset. Adopting the
  profile in a repository with long prose lines reports every one of them at once. Rewrap them with the
  `markdown-formatting-and-checking` skill's rewrap instructions before the first commit under the hooks.
- Keep mdformat's line ending at `lf` to agree with the global EditorConfig rule. `keep` leaves CRLF Markdown
  unchanged, so editorconfig-checker fails on every pass while mdformat reports success.
- Keep an inline code span on one physical line. CommonMark turns its internal line ending into a space, so mdformat
  rejoins the span even when wrapping is set to `keep`.
- Exclude model-facing prompt files from both Markdown tools when formatting changes their payload semantics.
  Prefer narrow rule exceptions when only one rule conflicts.
- Run pre-commit against explicit changed files. Whole-tree formatting can rewrite generated or vendored
  content, and every mutating hook must remain at the `pre-commit` stage.
- Express a formatter's exception to EditorConfig as `unset` per glob in `.editorconfig`, not as a pre-commit `exclude`.
  The commit gate and the editor then read one ruleset and cannot disagree. This generalizes: give each tool an external
  configuration file that both the hook and the editor read. Keep tool options out of the hook definition. There they
  drift from the editor's copy and surface as a formatter fight, not as an obvious misconfiguration.
- Where a repository already runs Prettier, keep mdformat as the sole Markdown writer and scope Prettier to JSONC. Take
  Prettier from `rbubley/mirrors-prettier`; `pre-commit/mirrors-prettier` is archived. Three checkable arguments support
  the split. First, mdformat is CommonMark compliant and extends through the plugin set the bundled hook pins, which
  Prettier has no equivalent of for Markdown. Second, mdformat's `--number` matches markdownlint's `ol-prefix: ordered`,
  while Prettier writes `1.` everywhere and conflicts with it. Third, Prettier's prose-wrap offers `preserve`, `always`
  and `never` where mdformat's `--wrap` takes a numeric column. No head-to-head trial is on record, so treat the
  preference itself as a stated convention rather than a measured result.
- Shell repos get both `shellcheck` (lint) and `shfmt` (format). They touch only shell files through the hooks' own file
  matching, so both stay in the baseline.
- Keep shell formatting in `.editorconfig`, not in `shfmt` flags. shfmt reads `.editorconfig`:
  `indent_style`/`indent_size` plus its extensions (`switch_case_indent`, `binary_next_line`, `space_redirects`,
  `keep_padding`, `function_next_line`). It does so only when no formatting flag is passed on the command line; any
  printer flag (`-i`/`-ci`/`-sr`/…) makes shfmt ignore `.editorconfig` entirely. So give the shfmt hook operation flags
  only (e.g. `-w`) and let `.editorconfig` be the single source of truth. Omit shfmt's `shell_variant` property so shfmt
  infers the dialect from the file or shebang. A value of `auto` panics shfmt 3.13.1, which passes it to a parser that
  does not support it. `editorconfig-checker` ignores the remaining shfmt extension keys, so the two coexist.
- Write a heredoc with `<<` and an unindented body. A `<<-` body needs tab indentation, which shfmt keeps and
  editorconfig-checker fails under the profile's space indentation.
- Leave `shell=` out of `.shellcheckrc`. It overrides each script's shebang, so ShellCheck stops reporting POSIX
  portability problems in a `#!/bin/sh` script and suggests Bash-only `[[ ]]` there.

## Secretlint Beside the Credential Scanner

Secretlint is a pluggable, opt-in linter for leaked data in working-tree files. Its value next to Betterleaks is the
rules a credential scanner lacks. `no-homedir` reports the home directory path of the user running it, `no-dotenv`
reports `.env` files, and `pattern` reports any regular expression or file glob the repository declares, such as email
addresses or internal host names. The profile enables the first two; add `pattern` per repository, as another rule in
`.secretlintrc.json`. Secretlint 14 builds `pattern` in, so it needs no package. The `preset-recommend` credential
rules, built in as well, duplicate Betterleaks, so use them only where Secretlint is the repository's chosen credential
scanner.

- Run it as a local `language: node` hook with its rule packages in `additional_dependencies`, as the bundled
  `.pre-commit-config.yaml` does. It needs no `package.json` and no Docker. Secretlint publishes no
  `.pre-commit-hooks.yaml`, so there is no hook repository to pin. Its README's example is a local `docker_image` hook
  on `secretlint/secretlint:latest`. The Docker image and the release binaries, however, bundle only
  `preset-recommend`, `pattern`, and the SARIF formatter, so neither carries `no-homedir` or `no-dotenv`.
- Secretlint needs Node.js 22 or later. pre-commit uses the host's Node.js whenever `node` and `npm` are both on
  `PATH`, and downloads one through nodeenv only when they are not, so an older host Node.js breaks the hook. Ubuntu
  24.04 ships Node.js 18. Set `language_version` on the hook to an exact release, such as `22.23.5`, or to `lts`, and
  pre-commit downloads that version instead. nodeenv accepts an exact version, `lts`, `latest`, or `system`, but not a
  bare major version such as `22`.
- Pin every Secretlint package to the same version, since they release together. `pre-commit autoupdate`
  updates `rev` fields only, so bump `additional_dependencies` by hand from the release page.
- Keep `--no-glob` in the entry. pre-commit passes literal paths, and a path such as `src/(auth)/login.ts` would
  otherwise be read as a glob.
- `no-homedir` checks the home directory of whoever runs it. CI jobs often run as root, so a literal `/root/...`
  path in a tracked file, such as `rm -rf /root/.cache` in a Dockerfile, passes on a contributor's machine and fails
  in CI. Write `$HOME` or `${HOME}` in scripts and shell-form `RUN` lines. An exec-form `RUN ["…"]` expands
  nothing, so wrap it in `sh -c` or use the shell form.
- Write `pattern` rules by shape rather than by literal value, because `.secretlintrc.json` is itself tracked. A pattern
  spelling out a customer name or internal host publishes that name. A literal that must stay private belongs in a
  configuration outside the repository, passed with `--secretlintrc`.
- Test every `pattern` rule on a fixture before enabling it. An email pattern whose domain part accepts digits
  matches the hook's own `secretlint@14.1.0` dependency line; requiring a letters-only top-level domain,
  `\.[A-Za-z]{2,}`, avoids that.
- Secretlint skips `.gitignore`d paths since v13, reads `.secretlintignore` as well, and never scans its own
  `.secretlintrc*` files. Silence a single finding with `allowMessageIds` on the rule, or with
  `secretlint-disable` comments where `secretlint-rule-filter-comments` is enabled.
- Leave its output masking on. Findings print as asterisks unless `--no-maskSecrets` is passed, which keeps a
  leaked value out of CI logs and agent transcripts.

## Bringing a Previously Excluded Document Under the Hooks

Expect a large diff. mdformat keeps line breaks as they are under `wrap = "keep"`, but rewrites GFM tables to the
shipped `compact_tables` style, alphabetizes link reference definitions, and turns `+` and `*` bullet markers into
`-`. markdownlint's MD040 then fails every fence without a language, so a plain diagram needs a `text` tag.

The diff is content-preserving, but reading it is not a practical check. Compare the alphanumeric-token
multiset instead, which is unaffected by rewrapping, table cell rewriting, and reference reordering:

```sh
for f in <files>; do
  a=$(git show "HEAD:$f" | tr -cs '[:alnum:]' '\n' | sort | md5sum)
  b=$(tr -cs '[:alnum:]' '\n' < "$f" | sort | md5sum)
  [ "$a" = "$b" ] && echo "PRESERVED $f" || echo "DIFFERS $f"
done
```

A token added on purpose, such as a `text` fence tag, is then the only difference; confirm it by diffing the
sorted token streams. The same check covers an `mdwrap.py` rewrap, since its hard-break backslashes are
not alphanumeric.

For a subtree that stays excluded, apply surgical edits only; do not hand-run the formatters over it to make it "pass" a
gate that does not run there by design.
