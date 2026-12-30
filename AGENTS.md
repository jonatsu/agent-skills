# AGENTS.md: agent-skills

Instructions for agents working in this repository; `CLAUDE.md` is a symlink to this file. The repository holds
skill packages and the checks behind `just check`, nothing that installs them. Decide names, layout, and content
by what serves the skills and their readers; how a tool installs or selects them is that tool's concern, never a
constraint here. The repository stands alone: describe it on its own terms, and name a repository that installs or
consumes these skills only in `TODO.md` and other ledgers that track work between the two.

## Boundaries

This repository is public.

- Never commit a secret, a customer or client name or detail, a personal path, an email address, or an internal
  host, in a file or a commit message. Hooks catch secrets, your home directory path, and email addresses
  outside the noreply and reserved example domains; names, client details, and hosts are your responsibility,
  as are commit messages.
  Use reserved example values (`example.com`, `/home/user`) in a skill's examples.
- Material drawn from the author's private or work projects can carry their vocabulary without their name:
  project, product, host, layer, machine, or configuration names, and paths into them. Before committing work
  that drew on such a project, ask the user which projects it touched, unless your agent memory already records
  them. Derive each project's terms from its own repository, and keep the terms and their sources only in your
  agent memory, never in this repository or a commit message. Scan the change, any untracked drafts, and the
  history for each term, with the scanner your agent memory names where one exists, and otherwise with
  `git log --all -S` per term and a positive control that proves the scan can match. When a match or a doubt
  remains, ask the user before committing.
- Commit as the GitHub noreply address in `checks/skill_checks/identity.py`; the `commit-identity` hook fails
  any other. The user has authorized agent pushes to `main`: push once a change has landed and `just check` passes,
  without asking. Pushing publishes, so never force-push or rewrite pushed history without the user's approval.
- Commits use Conventional Commits, `type(scope): subject`, with the scope naming the skill or tool changed.
- Report a review's findings first; change a skill only when the user also asked for the change.
- Relicensing needs the user's approval.

## Gotchas

- **Run both validators, never one.** The specification validator passes a file that breaks every repository policy,
  and the policy validator does not check frontmatter shape. `just skill-check` runs both, even when the first fails.
  Report them separately; never describe one as covering the other.
- **Commit only when no subagent is editing this checkout.** Pre-commit stashes unstaged changes while its hooks run,
  and edits made in that window are lost. Give an editing subagent its own worktree.
- **Check by hand any reference that is not a Markdown link or a script path.** `just check` matches only those, line
  by line, so any other reference that leaves a skill's folder passes unseen.
- **Run `uv run --frozen pre-commit run --files <your paths>` instead of `just check` while another session has
  uncommitted work here.** The whole-tree hooks reformat its files, and that cannot be undone.

## Focused Sources

Read the focused source before acting:

- `README.md` describes the layout and how the skills are used.
- `skills/engineering-pipeline/README.md` states the intended flow of the core engineering skills, from idea to verified
  work. Read it before changing a pipeline skill's handoff or scope.
- [skills-refactoring/SKILL-REFACTORING.md](skills-refactoring/SKILL-REFACTORING.md) sets the procedure for refactoring
  a skill. Read it before starting or resuming one. The file is temporary and goes away or moves once the current
  refactoring is over.
- `archived/README.md` on the `archived` branch defines the archive procedure, and its "Review is deferred" rows
  record which reviews are still outstanding.
- `TODO.md` holds the skill backlog and unevaluated candidate sources.
- [docs/findings/README.md](docs/findings/README.md) indexes past findings by symptom. Open the matching note when its
  symptom appears.

## Stack

- Skills are Markdown with YAML frontmatter; their bundled scripts are mostly Python and Bash.
- The checks under `checks/` are Python 3.11 or later, run through `uv` with the committed `uv.lock`; the Rust skills'
  examples build with Rust and clippy. `mise.toml` pins every tool version.
- The optional runs under `evaluations/` use promptfoo, pinned in `evaluations/package-lock.json`, on Node.

## Commands

```bash
just check                     # history secrets scan, every commit-stage hook, both test suites; run before calling work done
just skill-check <skill-dir>   # both validators over one skill
just test                      # the checks' own tests and the bundled-script tests
just evaluate <skill>          # plan the agent runs of a skill's eval cases; --max-runs starts them
uv run --frozen pre-commit run --files <paths>   # the hooks over only the files you changed
uv run --frozen skill-checks --help   # each single check over the whole tree, such as spec or rust-examples
```

## Layout

- `skills/` holds every skill, one folder per skill inside a group named for its subject, such as `skills/nix/`.
  Related groups can share a parent folder, as in `skills/programming-languages/python/`.
- `skills-refactoring/` holds the refactoring procedure, the rename list, the testing plan for the new skills, and their
  drafts until they move to `skills/`. Never install or cite a draft. The skill validators, mdformat, and markdownlint
  skip the drafts; the checks for secrets, addresses, and links do not.
- `checks/` holds the validators and checks behind `just check`, with their tests; `tests/` holds the tests for
  scripts bundled inside skills.
- `docs/` holds dated evaluations, reviews, and research, the findings, and `docs/skill-conventions.md`; see
  [docs/AGENTS.md](docs/AGENTS.md).
- `evaluations/` runs skills' eval cases as real agent runs; see [evaluations/README.md](evaluations/README.md).
- Archived skills live on the `archived` branch, never on `main`.

## Quality Bar

Adaptable, changeable, and documented come first: people copy these skills into their own setups, agents change them
often, and agents act on these documents. Keep every change passing these checks:

- A skill copied alone works: no reference leaves its folder, `compatibility` declares every sibling skill and
  outside tool it needs, and its licence terms travel with it. Notes for the person installing it, such as the tool
  versions it was tested with and the tools it rejects with the reasons, go in a `README.md` beside its `SKILL.md`,
  shaped as the Skill READMEs section of [docs/skill-conventions.md](docs/skill-conventions.md) says.
- A fork gets `just check` green from the README alone, with its own identity. Walk that path again whenever the
  README's setup section changes.
- Every bundled script has a test under `tests/` that fails when its exit status breaks. The `script-tests` hook
  catches a script with no test at all.
- Adding a skill touches only its folder, plus one README row for a new group.

## Naming and Placing a Skill

- **Name the job accurately, first.** A name is `<subject>-<job>`: the tool, language, or artifact a user names,
  then what the skill does with it, as in `python-testing`, `change-review`, or `sops-secrets`. It covers every
  branch the body serves and claims none it lacks, because an agent sees only the name and description, without
  the group folder. A name therefore repeats its group's subject where the job needs it, as `python-testing` does
  in `python/`. When a scope change makes a name inaccurate, raise a rename.
- **Then make it easy to remember.** Reuse the collection's job words, so that knowing one name predicts its
  siblings: `-review` for judging one finished change or artifact, `-audit` for judging a whole set,
  `-debugging` for finding a failure's cause, `-testing`, `-style`, `-development` for building with a project or
  framework, `-architecture` for how a system or set is organized, `-standards` for a policy that artifacts must
  meet, and `writing-<artifacts>`, plural, for producing a kind of document. Spell the job out in words people
  already say for it, in as few words as keep the name accurate, and name a job rather than a person or a phrase
  addressed to the agent.
- **Weigh a rename against its readers.** Other skills and this repository's documents cite a skill by name.
  Rename only when the old name misleads, in its own commit, and update every reference here in that commit.
- **By coupling.** Agent-agnostic skills go in a subject group under `skills/`. A skill that works with only one
  agent, because it is about that agent's own files or features, goes in a directory named for that agent.
- **Then by subject.** A skill that fits two subjects goes where a reader would look first. **A skill name must
  stay unique across every group**; `just check` fails on a duplicate, because agents receive every skill flat.
- **Name a group for its subject,** the area its skills work in, in words that say what that is, such as
  `embedded-linux`, `version-control`, or `documentation`. Each group covers one subject and sits directly under
  `skills/`, or one level deeper in a parent folder when at least two groups share that parent's subject. A folder
  holds either skills or groups, never both. A skill that fits no group starts a new one, because a catch-all such as
  `tools/` or `utilities/` hides what its skills do.
- **Never by how it is loaded.** Whether an agent lists a skill in every session, loads it on demand, or loads it
  only when the user asks is the installer's choice, made by skill name. No directory or file here encodes it: a
  skill sets no invocation control, such as Claude Code's `disable-model-invocation` or a Codex
  `agents/openai.yaml` policy.

## Writing and Reviewing Skills

**Always:**

- Use `skill-forge` and `writing-for-agents` when drafting or making any change to a skill, before the draft is
  shown, and `writing-skill-descriptions` whenever a description is written or changed. Invoke each one for every
  new draft, even when an earlier draft in the session loaded it: a compaction drops their text, and reading one of
  their reference files does not load the skill.
- Use `skill-forge`'s review mode for every skill review. It governs assessment and evidence; its authoring
  mode governs the shape of a proposed repair and any separately authorized edit.
- Keep every skill self-contained: no link, path or script reference may leave its folder. A script in one skill
  may be run by this repository's checks, never by another skill.
- Keep every skill complete for its own job. When two skills both need a rule, each carries its own version,
  sized to that job, because an agent often loads only one of them. Point to a sibling skill for extra depth,
  never for correctness. When you change a shared rule, update every skill that carries it. The one exception is
  a skill that cannot do its job without a sibling and declares it: it names the sibling in `compatibility` and
  tells the agent to load it before the step that needs it. `writing-documentation` and `common-repo-documents`
  depend on `plain-language-writing` this way, because a document's sentences are that skill's job.
- Before writing or changing a review skill's report, a Rust code example, or an `ATTRIBUTIONS.md`, read the matching
  section of [docs/skill-conventions.md](docs/skill-conventions.md). The rust-examples check and the attributions hook
  fail what breaks it.
- Keep a skill's `description` one inline YAML scalar, because some tools that read frontmatter mishandle a
  folded one.
- Ask what a user would have to say for a proposed skill to load, before writing it. Guidance for a moment
  nobody verbalizes, such as whenever someone writes code, belongs in an agent's rules instead; a skill for
  such a moment does not activate, and no wording repairs it.
- Keep a skill's licence: an adapted skill carries its upstream licence in the `license` field plus
  `ATTRIBUTIONS.md`. Where an upstream licence blocks the use needed, write an independent replacement rather
  than a relicensed adaptation.

**Never:**

- Spend time validating or repairing an archived skill marked deferred, unless its review is explicitly
  resumed.

## Writing Documentation

A durable document describes its subject as it stands. These rules come from
`docs/findings/2026-10-11-documentation-flaw-patterns.md`, which holds the examples.

- Record the current state only. Repairs, reviews, investigations, and the dates they happened belong in Git
  history and the repository's ledgers, as do lists of what was checked and found irrelevant.
- Write a dated record only for a proper evaluation, review, or research that answers a decision question a later
  decision will cite; [docs/AGENTS.md](docs/AGENTS.md) says what qualifies and where each goes. A quick check of a
  third-party source gets one line under Declined Sources in `docs/research/README.md`. For a source worth taking,
  put each idea in a `TODO.md` entry that names it by URL and commit, and record what a skill takes in its
  `ATTRIBUTIONS.md`.
- Pin material with identifiers that survive regeneration: a release, tag, or commit, the version the material
  embeds, or the date it carries. Keep the precision the evidence supports; without a recorded pin, give the read
  date rather than deriving one.
- Cite only what a reader of the published document can inspect.
- State each fact once. Keep a rule in the repository's rules rather than in every file it governs, and never
  restate a header or a structured field in prose.
- Lead with the fact a reader scans for, and group content by what it is, never by when or why it was gathered.
- Say what something is or supplied. Summarize to the main points rather than inventorying every item, name the
  kind of a change rather than listing each one, and add an exclusion only where a reader would otherwise assume
  the opposite.
- Give each section a reader question to answer, and state facts without arguing the document's own legitimacy.
- Point to another document with one neutral sentence.
- Use a dash only where grammar requires one; a comma, colon, semicolon, or parentheses carries most clause
  relationships.
