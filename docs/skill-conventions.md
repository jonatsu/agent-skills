# Skill Conventions

How a skill is named and where it goes, and rules for particular kinds of skill content. `AGENTS.md` routes here before
an edit that needs them; the rust-examples check and the attributions hook fail what breaks the matching section.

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

## Review Report Shape

Every skill that reviews, audits, or evaluates an artifact reports in one shape, so a reader, or a caller merging
several reviews, meets the same parts and words everywhere. Each skill carries its own copy, sized to its job.
Match this shape when you write or change a review skill's report, and take only content, never the report
format, from a third-party source.

1. **Verdict**: one of three words, then one sentence that answers the review's question in the domain's own
   terms, such as "does not conform to WCAG 2.2 AA".
   - `Ready`: no Must fix finding is open.
   - `Ready after changes`: fixing the listed findings makes it ready, with no rework.
   - `Not ready`: it needs rework or a decision that the findings cannot settle.
2. **Scope**: what was examined, what it was judged against, and how: reading, a scan, or a test run.
3. **Findings**, most consequential first, tagged `F1`, `F2`, and so on. Each gives where it is, what is wrong
   and its consequence, the evidence, and the fix. A domain with a published rating, such as a WCAG level or a
   security severity, adds that rating as a field.
4. **Unverified**: suspicions the evidence does not yet support, each with the check that would settle it.
5. **Next checks**: the tests or commands still to run, and the reviews to run next.
6. **What holds**, only when something specific should survive a revision: at most two sentences, with its
   location.

Give each finding one of three tiers, by what the verdict needs:

- **Must fix**: the verdict cannot be `Ready` while it is open.
- **Should fix**: worth fixing now, and it may wait for a recorded follow-up.
- **Consider**: an optional improvement. Report at most five, and say how many you left out.

Report a finding only when its evidence holds, and put every suspicion under Unverified. Leave out scores, grades,
percentages, and health totals, because they claim a measurement nobody made; a count of findings is fine. A
clean result is the verdict, the scope, and the next checks.

`skill-review` differs in one point: an open Should fix finding also rules out `Ready`, because a skill is edited right
after its review.

A report that is not a review, such as a diagnosis or research notes, is outside this shape.

A review skill tells the agent where a saved report goes: `docs/reviews/YYYY-MM-DD-<subject>.md`, or the repository's
own home for reviews, never with research notes.

## Rust Code Examples

- Label every Rust code block in a skill with what it must prove: `rust` builds and passes clippy, `rust,run`
  also runs, and `rust,compile_fail,E0277` fails with that error. For an error without a code, write
  `rust,compile_fail` and make the block's first line `// error: <the compiler's message>`. Label a `Cargo.toml`
  fragment `toml,manifest` and a `clippy.toml` one `toml,clippy-config`. Write a snippet that should not be checked as
  `text`; an unlabelled `toml` block in a skill with Rust examples fails the check. Examples may use only the
  dependencies in `checks/rust_examples/Cargo.toml`.

## Attributions

- Write `ATTRIBUTIONS.md` to the scheme in [attributions.md](attributions.md): what the skill is based
  on, under which license, and what each source gave it, in first-party and third-party sections. It is never a
  work ledger; repairs, reviews, and investigations belong in Git history.
- Keep a third-party source entry permanently, restated in the past tense once the material is replaced. The
  revisions that carried the material stay in history, so deleting the entry hides a relationship a later
  reader still needs. The author's own absorbed or deleted skills get no entry; no reader can inspect them.

## Skill READMEs

- Give a skill a `README.md` only when its installer needs something `SKILL.md` does not carry: the outside tools it
  runs and the versions it was tested with, the tools it rejects with the reasons, or an install caveat. An agent
  never needs the file to do the job, so nothing in it may be an instruction the agent must follow.
- Open with a short description of what the skill does, for a person: GitHub shows the README first when someone
  opens the skill's folder. Name the neighbouring skills that own the nearby jobs.
- Then give a table of the outside tools, each with what it does for the skill and the version tested, or "Not
  tested". Record each rejected tool with its version or commit, the date, and the observed reason.
- End with the licence and a pointer to `ATTRIBUTIONS.md`. Leave out the sections a repository README carries, such
  as installation of the skill itself, contributing, and badges; the root README covers those once.
