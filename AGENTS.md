# agent-skills

This public repository holds skills for AI agents, and the checks behind `just check`.

If your change makes a fact in this project's instruction files wrong or missing, correct it in the same commit. Ask
before you change a rule.

Read these before any work on the subject, including a review:

| Before work on | Read | Because |
| -- | -- | -- |
| a new or reworked skill | the skill `skill-production`, and `skills-refactoring/SKILL-REFACTORING.md` | how we agree on its job, test it, and review it, and which skills are finished |
| how one core engineering skill hands over to the next | `docs/engineering-pipeline.md` | the flow from an idea to verified work |
| `docs/` | `docs/AGENTS.md` | when a dated record is worth writing, and where it goes |
| runs of eval cases, such as `just evaluate <skill>` | `evaluations/README.md` | the setup, and how many agent runs a command starts |
| an archived skill | `archived/README.md` on the `archived` branch | the archive procedure, and which reviews are deferred |
| a failure of a tool or a check here | `docs/findings/README.md` | known problems by symptom |

## Boundaries

- Decide names, layout, and content by what serves the skills and their readers. How a tool installs or selects them is
  that tool's concern, never a constraint here.
- The repository stands alone. Describe it on its own terms, and name a repository that installs or consumes these skills
  only in `TODO.md` and other ledgers that track work between the two.
- Never commit a secret, a customer or client name or detail, a personal path, an email address, or an internal
  host, in a file or a commit message. Hooks catch secrets, your home directory path, and email addresses
  outside the noreply and reserved example domains, in both. Names, client details, and hosts are your responsibility.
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

- Run `just check` before calling work done.
- **Run both validators, never one.** The specification validator passes a file that breaks every repository policy,
  and the policy validator does not check frontmatter shape. `just skill-check <skill-dir>` runs both, even when the
  first fails. Report them separately; never describe one as covering the other.
- **Commit only when no subagent is editing this checkout.** Pre-commit stashes unstaged changes while its hooks run,
  and edits made in that window are lost. Give an editing subagent its own worktree.
- **Check by hand any reference that is not a Markdown link or a script path.** `just check` matches only those, line
  by line, so any other reference that leaves a skill's folder passes unseen.
- **Run `uv run --frozen pre-commit run --files <your paths>` instead of `just check` while another session has
  uncommitted work here.** The whole-tree hooks reformat its files, and that cannot be undone.
- **The skill validators skip `skill-drafts/`,** so run `just skill-check` on a draft yourself. Never install or cite a
  draft, except as a copy in a test project that is removed afterwards.
- **A skill's `SKILL-JOB.md` holds its agreed job and the user's decisions.** Read it before you change the skill.

## Quality Bar

Adaptable, changeable, and documented come first: people copy these skills into their own setups, agents change them
often, and agents act on these documents. Keep every change passing these checks:

- A skill copied alone works, and `compatibility` declares every sibling skill and outside tool it needs. Notes for the
  person installing it, such as the tool versions it was tested with and the tools it rejects with the reasons, go in a
  `README.md` beside its `SKILL.md`, shaped as the Skill READMEs section of
  [docs/skill-conventions.md](docs/skill-conventions.md) says.
- A fork gets `just check` green from the README alone, with its own identity. Walk that path again whenever the
  README's setup section changes.
- Every bundled script has a test under `tests/` that fails when its exit status breaks. The `script-tests` hook
  catches a script with no test at all.
- Adding a skill touches only its folder, plus one README row for a new group.

## Naming and Placing a Skill

- **Choose a name as `skill-writing` says,** in section "Write the name and description". The names here show all three
  forms: `prompt-writing`, `define-goals-and-targets`, and `systemd-units`.
- **Make the name work without its group,** because an agent sees only the name and description. Repeat the group's
  subject where the job needs it, as `embedded-linux-debugging` does in `embedded-development/`.
- **In a name of thing and job, use these job words:** `-writing` for producing a text, `-review` for judging one
  finished thing, `-audit` for judging a whole set, `-debugging` for finding the cause of a failure, `-testing`,
  `-setup`, `-style`, `-development` for building with a project or framework, `-architecture` for how a system or set
  is organized, and `-standards` for a policy that artifacts must meet.
- **Rename a skill when its name misleads or breaks these rules.** Rename it in its own commit, and update every
  reference here in that commit, because other skills and documents cite it by name.
- **First by who uses it.** A skill that is only for work in this repository goes in `.agents/skills/`, and may rely on
  this repository's files. An unfinished one starts in `skill-drafts/`, and an archived one lives on the `archived`
  branch, never on `main`.
- **Then by coupling.** Agent-agnostic skills go in a subject group under `skills/`. A skill that works with only one
  agent, because it is about that agent's own files or features, goes in a directory named for that agent.
- **Then by subject.** A skill that fits two subjects goes where a reader would look first. **A skill name must
  stay unique across every group**; `just check` fails on a duplicate, because agents receive every skill flat.
- **Name a group for its subject,** the area its skills work in, in words that say what that is, such as
  `nix`, `embedded-development`, or `documentation`. Every group sits directly under `skills/` and holds no other
  group. Put a skill in the group whose subject comes closest, and start a new group only for at least three skills
  that share a subject no group covers. Never make a catch-all such as `tools/` or `utilities/`, because it hides what
  its skills do.
- **Never by how it is loaded.** Whether an agent lists a skill in every session, loads it on demand, or loads it
  only when the user asks is the installer's choice, made by skill name. No directory or file here encodes it: a
  skill sets no invocation control, such as Claude Code's `disable-model-invocation` or a Codex
  `agents/openai.yaml` policy.

## Writing and Reviewing Skills

**Always:**

- Use `skill-writing` when drafting or making any change to a skill or its description, before the draft is shown.
  Invoke it for every new draft, even when an earlier draft in the session loaded it: a compaction drops its text, and
  reading one of its reference files does not load the skill.
- Use `skill-review` for every skill review. It governs assessment and evidence; `skill-writing` governs the shape of a
  proposed repair and any separately authorized edit.
- Keep every skill self-contained: no link, path or script reference may leave its folder. A script in one skill
  may be run by this repository's checks, never by another skill.
- Keep every skill complete for its own job. When two skills both need a rule, each carries its own version,
  sized to that job, because an agent often loads only one of them. Point to a sibling skill for extra depth,
  never for correctness. When you change a shared rule, update every skill that carries it. The one exception is
  a skill that cannot do its job without a sibling and declares it: it names the sibling in `compatibility` and
  tells the agent to load it before the step that needs it. `documentation-writing` and `repo-community-docs`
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
