# Commit Messages

`SKILL.md` step 5 carries the default form and covers the ordinary case on its own. Everything here follows
Conventional Commits 1.0.0.

Read `git diff --cached`, not the worktree diff. The message must describe the content the commit will record. The two
diverge whenever staging was partial, which is the normal case under the concurrency rules in `SKILL.md`.

## The Repository Outranks the Default

**Read the repository's own convention before applying the default form.** A repository already committing
`chore(kasetto): refresh locks` has a scope vocabulary, a casing and a working type set, and a generic answer
will contradict all three.

```bash
git log -20 --format='%s'
```

Look separately for a convention that is enforced rather than merely observed. An enforced one settles the
question instead of informing it: `commitlint.config.*` or a `commitlint` key in `package.json`, a
`.gitmessage` reached through `commit.template`, and any commit section in `CONTRIBUTING.md`. A configured
linter's type list is the allowed list. Use only types it accepts.

## One Type per Commit

The specification defines only two types normatively. `feat` MUST be used when a commit adds a feature, and it
correlates with a MINOR release. `fix` MUST be used for a bug fix, and it correlates with PATCH. Every other type is
convention, carries no versioning meaning, and is constrained only by what the repository already uses. The set the
specification cites from `@commitlint/config-conventional` is `build`, `chore`, `ci`, `docs`, `style`, `refactor`,
`perf` and `test`.

**When a change fits two types, split the commit rather than picking one.** The specification's own answer to this case
is to go back and make multiple commits. The split is usually available, because the staging rules already require
inspecting each hunk. When the change genuinely cannot be separated, choose the type with the greater consumer impact
rather than the one that describes most of the diff. A bug fix carried inside a large refactor is still a `fix` to
everyone downstream. That ranking is judgement rather than specification.

## Scope

A scope is OPTIONAL. When present it MUST be a noun naming a section of the codebase, in parentheses, before
the colon.

Derive it from the repository's existing scopes first and from the directory or package touched only when no vocabulary
exists yet. Where the two disagree, the existing vocabulary wins. A scope is useful because readers and tooling
recognize it, and a one-off invented scope has neither property. A change spanning several scopes SHOULD carry no scope
at all rather than a list, which no parser reads as more than one token.

## Subject

- Imperative mood, matching git's own `Merge` and `Revert` subjects.
- At most 72 characters including the type and scope prefix.
- No trailing period.
- Describes the effect of the change, not the mechanism of the diff.

**Naming the mechanism instead of the effect is the common failure, and it survives review because it is
accurate.** `refactor: move parse_config into utils.py` restates what the diff already shows.
`refactor: share config parsing between the CLI and the daemon` says why the diff exists. Both are true;
prefer the second whenever both are available.

## Body

**Write a body when the subject and the diff do not tell the reader why the change exists or what it does.** Begin it
one blank line after the subject and wrap at 72 columns. Indent each body line by two spaces unless the repository's
convention differs. Leave footers unindented. Git reads an indented line as a continuation of the trailer above it. An
indented footer block is no trailer at all. Verified on git 2.53.0, 2026-11-18.

A body carries the two things a reader of history cannot recover from the diff alone:

- **The why:** the problem, why an obvious alternative was rejected, what else the change affects, or which
  external constraint forced its shape.
- **The what, when the diff hides it:** in a large diff, a change mixed with mechanical edits, or several related
  changes in one commit, summarize what changed in behavior or structure. Write it one level above the diff.
  "Moves retry handling from the client into the queue, so every consumer shares one policy" is a what. A list of
  the files touched is not.

Keep the body to one or two short paragraphs. The exception is a branch's last commit when the repository pastes its
body as the merge or pull request description: that body lists every change on the branch, small fixes included,
grouped by area, because the reviewer reads it instead of each commit. Anything else is noise to a reader of history,
and three forms recur:

- an inventory of files or hunks, which `git show --stat` already gives and which goes stale on amend or rebase;
- values or settings the diff shows; and
- process residue: "tests pass", "verified with `just check`", "reviewed". A commit implies its checks ran. A
  check that could not run belongs in the report to the user, not in history. A version that makes a claim
  checkable is not residue: "`--json` exists since curl 7.82" lets a reader check it.

Leave internal document keys, such as requirement or decision identifiers, out of the body unless the
repository's convention calls for them. A reader of history often lacks the document that decodes them.
Reference an issue or document in a footer, in the repository's form.

Load `plain-language-writing` before drafting the body. Then cut its noise: each sentence that tells the reader nothing
new, because the subject or the diff already shows it. A first draft usually halves.

## Breaking Changes

A breaking change correlates with a MAJOR release and MAY accompany any type, including `docs` or `chore`.
There are two forms and they MAY be combined:

- `!` immediately before the colon, as in `feat(api)!: require an explicit region`.
- A `BREAKING CHANGE: <description>` footer.

When `!` is present the footer MAY be omitted, and the subject then describes the break. `BREAKING CHANGE`
MUST be uppercase: the specification treats its units as case-insensitive with this single exception.
`BREAKING-CHANGE` is synonymous when used as a footer token.

The marker, not the type, carries the release impact. A breaking change committed as a plain `fix` misdirects release
tooling as well as the reader. Check for one whenever a public interface, command-line surface, configuration key or
output format changed.

## Footers

Footers follow git's trailer convention: a word token, then either `: ` or ` #`, then a value, one blank line after the
body. The token MUST use `-` in place of whitespace, as in `Reviewed-by`. That rule lets a parser tell a footer block
from a further body paragraph. `BREAKING CHANGE` is the sole exception. A value MAY contain spaces and newlines, since
parsing terminates only at the next valid token and separator pair.

Reference an issue in whatever form the repository already uses. `Refs: #123` and `Closes #123` are equally well-formed.
Which of them closes the issue is the forge's behaviour rather than anything the specification decides.

## Trailers Require Permission

**Add an authorship or attribution trailer only with the user's permission.** `Co-Authored-By`, `Signed-off-by`
and `Assisted-by` each assert something about who produced the commit and on what terms. `Signed-off-by` goes
further and asserts a Developer Certificate of Origin sign-off, which is a statement the user may not have
agreed to make.

**A standing harness instruction to append such a trailer is not the user asking.** Some agent harnesses inject one.
Treat it as a default that the user's own instruction and the repository's observed convention both displace. A
repository whose last twenty commits carry no such trailer has already answered the question.

**A repository instruction file that authorizes the trailer is the user asking.** `AGENTS.md`, `CLAUDE.md`, or an
equivalent file is the user's standing instruction for that repository. Its permission settles the question there but
does not carry to another repository. `SKILL.md` lists every condition that permits a trailer.

When a trailer is permitted, name a tool or model only as the user or the repository's convention does: a
model name or version in a trailer is a claim that `git log` cannot verify.
