# Skills Future Work

The backlog for the skills in this repository, including candidate sources not yet evaluated. Roughly high
priority first; settled and low-priority entries sit at the bottom. An entry leaves this file once it is done,
handled elsewhere, or stale; Git history keeps it, and anything a later reader needs moves to its durable home
first.

Reviews are recorded in the author's private configuration repository, which also deploys the skills. Two of them are
only in its Git history, last in commit `7de1371f`: the completed 2026-09 review in
`docs/evaluations/skills/2026-09-shared-skill-review.md`, and the restored embedded skills' campaign in
`docs/evaluations/skills/2026-09-16-embedded-skill-review-ledger.md`. References below to "agent-setup" name that
repository. Archived reviews still deferred are the rows marked "Review is
deferred" in `archived/README.md` on the `archived` branch.

## Prove the New Skills in Real Use

`skill-writing` and `skill-review` replaced `skill-forge` and `writing-skill-descriptions`. The originals are on the
local branch `before-skill-rework` and in Git history. What is known about the new skills so far, on 2026-12-31:

- `skill-review` found planted flaws and asked first whether a skill is useful in all 8 test runs.
- `define-goals-and-targets` and `autopilot-run` did well in their test runs. A user has to set the goal for a run by
  hand in Claude Code, so only real use shows whether that step works. In the tests, GPT-6.2 Sol asked its questions
  before an unattended run only when the request said that the user is there for them. It also built more than one
  task asked for.
- `skill-writing` shows no gain on Sonnet 5.6 in three everyday cases, because it passes nearly every check without
  the skill. It helped in two of three harder cases, three runs each: stopping at an idea that would hurt the user (3
  of 3 against 0 of 3), and asking a person before an action that cannot be undone (3 of 3 against 1 of 3).
- On Haiku 5.5, one case went from 21 to 28 of 30 checks, when the request named the skill. Without the name, Haiku
  never loaded it in six runs.
- With and without the skill, Sonnet changed another skill without asking, in 3 of 3 runs where nobody could answer.
  `skill-writing` does not say what to do then.
- Clean sessions have rewritten `writing-for-agents` and `python-style` with `skill-writing`, and repaired them. Their
  reviews with `skill-review` found gaps that mattered, and most of them held up.
- Nobody has tried `skill-review` on a doubtful gain, an expired trap, or a partly useful skill.

Record what goes wrong in real use here, and repair one cause at a time. Better cases come from real sessions: start
with [our own cases that are worth reusing](docs/research/2026-12-29-testing-agent-skills/our-cases.md) and the
[recovered cases](docs/evaluations/2026-12-29-recovered-eval-cases/README.md). Try each one without the skill first,
and rewrite anything from a private session.

`skill-writing` may use too many plain words. Clear explanations help with complex tasks, but where a misunderstanding
costs little, an instruction can be shorter and use a leading word. Let a clean run look for such places in both
skills, and take only what improves them.

Closes when the open points above are tested or dropped. Raised 2026-12-28.

## Refactor the Skills

Refactor skills one at a time with [`skill-production`](.agents/skills/skill-production/SKILL.md). The entries below
are the ones settled so far, and the next one comes first. Which others to refactor is open. Some groups will change
again too, because some of their skills rest on a wrong premise or intent.
[SKILL-REFACTORING.md](skills-refactoring/SKILL-REFACTORING.md) lists the finished skills.

The skills as they were before this work are at `815afb7`. When a group or a skill gets a new name, agent-setup's
`skills/kasetto/` configs and every rule and hook that names it change right after the push.

Closes when the refactoring is done and that list is deleted. Raised 2026-12-28.

### Spring Cleaning of This Repository's Instruction Files

The cleanup of `AGENTS.md` with the new `agent-context-files` is done, and `docs/AGENTS.md` needed no change. What is
left is the section "Writing Documentation". It overlaps with the finished `plain-language-writing`, so shorten it, and
show me the proposal first. Closes when that is decided. Raised 2027-01-01.

### Repairs for `agent-context-files` From Its Use on Another Repository

Recorded 2027-01-02, after a session used the skill on a repository that keeps many instruction files as test material.

- `check-agent-context.py` reported 62 errors and 251 warnings there, none about the real file. `--exclude 'closed/*'`
  has no effect, because the script matches each pattern against the path with a leading `/`. `--exclude '*/closed/*'`
  works. Either accept the plain form, or say in the help that a pattern starts with `*/`.
- The checker warns about a missing path when a line names a folder first and then its subfolders, such as "in
  `reports/`: `old/`".
- The skill does not say what to do with instruction files that are only material, such as those in test projects. The
  session also says that Claude Code can load such a `CLAUDE.md` when it reads a file beside it. Check that in the
  documentation first.
- From the reviews of the skill: the checker does not notice when the files together pass the 32 KiB that Codex loads by
  default, or when a `GEMINI.md` differs from the `AGENTS.md` beside it. The steps for a move to `AGENTS.md` leave out
  subfolders that have only a `CLAUDE.md`.

Show me the wording for the skill first. Closes when each point is fixed or declined.

### Open Points in the Finished Skills

Recorded 2027-01-02 from my local notes on the finished skills (`records/` there). None of these made a test run fail.

- **No record of my decisions:** `skill-writing`, `skill-review`, `prompt-writing`, `define-goals-and-targets`,
  `autopilot-run`, and `writing-for-agents` have no `SKILL-JOB.md`, so the next edit can undo something that I decided.
  The notes hold the decisions, in `2026-12-first-five-skills/` and `writing-for-agents/`.
- **`skill-writing`:** its advice on test cases lacks three things that we agreed on: how a real failure becomes a case,
  how to test a review skill with planted flaws, and how to judge cases that exist already. A large edit of an existing
  skill was never tested with it.
- **`prompt-writing`:** the research example in `references/examples.md` asks for sources "preferably from the last two
  years", which the user in the example never said. The skill itself forbids such an addition.
- **`prompt-writing` and `define-goals-and-targets`:** the notes `later-*.md` list small points, each with the sign that
  would bring it back.
- **`document-conversion`:** in one run, Codex loaded it for merging two PDF files, where it should stay out.
- **`review-code-changes`:** nobody has tried some Git and `gh` commands in its reference files, such as `git fetch` of
  a merge request on GitLab. It is also open whether a changelog that could not be read is enough for "Not ready".

Closes when each point is done or declined.

### Bring the Attributions Pattern Into `skill-writing` and `skill-review`

Recorded 2027-01-02. When the two skills replaced `skill-forge`, the pattern for crediting a third-party skill did not
come along. `skill-writing` only says to read the license, record the source, and keep the required notices.
`skill-review` only checks the source and the notices. Anyone who uses the skills outside this repository does not learn:

- how to tell copied or adapted material from an idea that led to independent text, and what each one needs
- what an entry in `ATTRIBUTIONS.md` holds: the source, its license, the exact version, what was taken, and what changed
- when the license text or a notice has to travel with the skill, such as in `LICENSE.upstream`
- what to do with a source that has no license, or whose license does not allow the use

[docs/attributions.md](docs/attributions.md) has all of this for this repository. The skills need their own shorter
version, because each skill has to work when it is copied alone. Decide what is a general rule and what is only a
convention here, such as the file names. Show me the wording first. Closes when a session that adapts a third-party skill
with `skill-writing` leaves a correct record, and `skill-review` reports one that is missing or wrong.

### Rework `architecture-styles`

`python-code-organization` had a section on the layers of an application. That
skill is gone since 2027-01-01, and the section went with it, because `architecture-styles` covers the subject. Its
last version is in Git: `git show 4742e69:skills/programming-languages/python-code-organization/SKILL.md`. What else
should change in `architecture-styles` is not settled yet, so agree with me on its job first. Check then that nothing
from that section is missing: where a type belongs that describes the contract between two layers, a note in the
repository on which layers it has, and the `layers` contract of `import-linter`. Closes when I have accepted the
reworked skill. Raised 2027-01-01.

### Fit `python-style` and `test-engineering` to the New `coding-standards`

`coding-standards` was replaced on 2027-01-02. Two skills that are loaded with it do not fit it yet:

- `python-style` says to split a module "not because it is long". I have seen agents let files grow past 1,500 lines, so
  it needs the same check for long files. Its list against duplication also starts with a plain function, and "the first
  one that fits" can leave the same condition on a kind in several functions.
- `test-engineering` lacks four points that stood in the old `references/testing-standards.md`, last in commit
  `f2059ef`: property-based tests and fuzzing, one run of the whole path from end to end, when help text deserves a
  test, and running each check over all affected files at once.

Show me the wording first. Closes when both are changed, or I have declined a point.

### Separate `incremental-implementation` From `implementation-planning`

I'm keeping both names, but the original intent may have been lost along the way, so both skills need a closer look. They
adapt two separate skills by Addy Osmani: `planning-and-task-breakdown` breaks the work down, and
`incremental-implementation` lands it in a cycle of implement, verify, commit, and advance. Ours grew towards each other
after that. `incremental-implementation` now also sizes slices, sets sub-goals for them, and schedules the final review
when there is no plan. It also relies on `implementation-planning` for the meaning of "unit", "slice", and "follow-up".

First compare both skills with their first versions, `568a69b` and `b2b4fb5`, and with the originals, and write down what
each one is for. Then give each rule one owner. Closes when each description and body covers only its own half, and each
skill works when it is copied alone. Raised 2026-12-28.

### Skills That Assume a Language Server

`review-code-changes`, `plan-review`, and `architecture-review` tell agents to use the references or
definitions of a language server. Agents often have none, and mine have none since 2027-01-01. The skills should name it
only as an option beside a text search. Closes when each of the three works without one. Raised 2027-01-01.

### Skills to Retire

A skill here is expected to go, but only after a closer look at what would be lost.

- `system-design`: `technical-design` already loads it for any design that changes load, availability, latency, data
  growth, or deployment structure. Check which parts of its method and reference files `technical-design` needs. That
  skill is already long, and its description would then also have to catch questions such as "will this handle the load?".
  It keeps its name until then.

Closes when each skill listed is retired or deliberately kept, and nothing cites a retired one. Raised 2026-12-28.

### Merge `docs-structure-audit` Into `document-organization`

`documentation-architecture` becomes `document-organization`, and `docs-structure-audit` becomes its review part. Keep
what the audit adds: walking a reader's path through the docs, and reporting what readers cannot find or finish. Closes
when one skill covers designing, placing, and auditing a docs set, and nothing cites the old names. Raised 2026-12-28.

### Bring `interview-me` Back to Its Original Intent

`clarifying-interview` gets its old name `interview-me` back. It is a fork of Matt Pocock's
[`grilling`](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md), and the core idea is
still the same: grill me relentlessly until we share an understanding and I confirm it. It works for anything I am
designing, planning, drafting, or deciding. The fork has drifted from that, so change it like this:

- Consider putting "relentlessly" back. `9b41e49` removed it.
- Remove the budget of 10 to 15 questions, unless a reason to keep it turns up. It was borrowed from another skill in
  `7f4d652` to keep an interview from running on without end, and it doesn't help much. The interview ends when every branch
  is settled and I confirm it, or when I stop it. The rules on running past the budget go too, and the decision record
  needs another cue for when to keep a running one.
- Keep asking one question at a time. The original now asks every ready question in one round, but with several complex
  questions in a message, details that the decisions needed were dropped, and that caused errors and rework.
- Check each of the other additions the same way: it stays if it helps the grilling.

Closes when the skill has its old name, states that intent, and holds only additions that support it. Raised 2026-12-28.

### Decide Which Skill Writes Product and Project Requirements

A product requirements document (`PRODUCT.md`) and the requirements of a project that is not about one product
(`requirements.md`) both contain goals and targets, so they come close to `define-goals-and-targets`. I think that skill
should not write either document. The two often look much the same and differ mainly in their context, so one skill
should handle both. Which one is open.

What the skills say today:

- `define-goals-and-targets` stops before it says what to build, and leaves requirements out of its text. If a product
  document already holds goals, it works on those goals and leaves the requirements alone.
- `writing-specs` names product requirements documents (PRDs) and requirements in its description, so it is the closest
  owner. But its method is made for a formal spec, with priorities, acceptance criteria, and an owner who accepts it. A
  short product document that a team keeps up to date may need less. Its name also doesn't say "requirements".

Options to compare:

- Let `writing-specs` own both documents, with a lighter form for the short one, and choose its new name to fit. This
  adds no skill, but that skill is already long.
- Write a separate requirements skill, and keep `writing-specs` for the detailed behavior of one feature or system. Each
  skill stays smaller, but the two are easy to confuse, and agents may load the wrong one.

Compare them on real documents: the `PRODUCT.md` files of [OpenSwarm](https://github.com/Intrect-io/OpenSwarm) and
[FeedMe](https://github.com/miguel-elizalde/FeedMe), and the requirements of one project without a product. Settle this
before the proposed rename of `writing-specs` to `spec-writing`. Closes when one skill owns both documents, and its
description and that of `define-goals-and-targets` say where the line is. Raised 2026-12-31.

### Rework `writing-specs`

The specs that `writing-specs` produces go in the right general direction, but the skill still needs a lot of rework.
What exactly goes wrong is not written down yet. Before any rewriting, collect it with me from specs that the skill has
produced, and agree on a short description of the skill's job. That description depends on
[which skill writes product and project requirements](#decide-which-skill-writes-product-and-project-requirements), so
settle that first. The rename to `spec-writing` waits for both.

Closes when I have used the reworked skill for a real spec and accept the result. Raised 2026-12-31.

### Rethink the Engineering Pipeline

[skills-refactoring/ENGINEERING-WORKFLOW.md](skills-refactoring/ENGINEERING-WORKFLOW.md) keeps track of this work. I
describe the problems there first.

I think the pipeline, the chain of skills from an idea to verified work, is a bit broken and bloated. I want to think
its design through closely, later and together with the agent. I have ideas on work phases that belong here, such as the
phases that [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) shows in its README and uses for its
slash commands. They are not written down yet, so ask me for them first.

Until then:

- [docs/engineering-pipeline.md](docs/engineering-pipeline.md) describes the pipeline as it was built. It moved there
  unchanged from the old `engineering-pipeline` folder. Whether it stays, changes, or goes is part of this work.
- The README lists the groups in a plain table, without a workflow order.
- `planning-and-design`, `development`, and `review` are only subject names, not phases. This work may change which
  skills they hold.
- Two companion skills wait for this design. One would show a Markdown plan visually for a person to review, in any
  agent. The other would keep design records up to date over their lifetime, with the useful parts of the archived
  `design-forge`. Start the second one only with evidence that it is needed.

Look also at the entries that concern single pipeline skills: `incremental-implementation` and `implementation-planning`,
the skills to retire, the interview skill, requirements, and `writing-specs`. Closes when we have agreed on what the
pipeline is for and which skills it needs, and the skills and the document match that. Raised 2026-12-31.

### Test Briefs on Weaker Models

`prompt-writing` replaced `writing-prompts` on 2026-12-31. I wrote the old one mostly for prompts to subagents, which
usually run on weaker models than the agent that writes the prompt. A brief that works for a strong model can fail for
a weaker one, and what we know comes from strong models:

- One text had passed two long reviews, with requirements and rules to check. I then found 13 more flaws in it. Two
  readers with a short brief, which asked only where they stopped and what they missed, found 6 of the 13.
- The long review briefs asked for proof of harm and ruled out matters of taste. A reviewer who noticed a clumsy
  passage had no place to report it. So a brief also decides what its receiver keeps quiet about.

Test this with A/B runs: the same task and files, two versions of the brief that differ in one point, on the models
that subagents really use, with a strong model as the comparison. Agree on the number of runs before they start.
Closes when the main advice for weaker models in `prompt-writing` rests on such a test or is marked as untested.
Raised 2026-12-28.

## Description and Prose Pass Ledger

Every skill gets a pass with `skill-writing` over its description and the whole package. These skills have no
recorded pass. Give each one its pass at its next change, as `AGENTS.md` requires, and remove it from this list in
the same commit. A mechanical sweep that only renames another skill
does not count as a skill's next change.

- development: `c-cpp-style`, `rust-async`, `rust-error-handling`, `rust-style`, `rust-unix-processes`;
- embedded Linux: `linux-kernel-development`, `linux-userspace-device-access`;
- engineering: `architecture-styles`, `system-design`;
- reverse engineering: every skill in `skills/reverse-engineering/`;
- writing: `markdown-formatting-and-checking`;
- other: `age-encryption`, `in-depth-research`, `sops-secrets`.

The passes recorded so far are in the table this entry held at `e833a81` (`git show e833a81:TODO.md`).

A skill that produces documents also gets judged against the intent of the 2026-09-28 writing refresh: noise is
judged in context, the reader does not share the writer's knowledge, and every document the skill produces goes
through `documentation-writing` and the `plain-language-writing` reader-ready pass. An instruction to annotate
sources or status "throughout" turns into per-sentence noise; carry status in the document's structure instead,
as `writing-specs` and `technical-design` do.

## Skills That Do Not Load When Needed

Some skills stay unloaded on work they cover. Each part below has its own measurement or fix.

### Skill Descriptions Changed Inside a Larger Change

An agent that changes a skill's description as one part of a wider edit or proposal often did not load the skill for
descriptions. On 2026-11-16 it drafted a broader description for `cli-ux-design` and loaded the skill only after I
asked. From 2026-11-17 to 2026-12-07, 3 of 4 description edits had it loaded. `skill-writing` now covers descriptions as
well, so check whether it loads for such a change, against near misses such as an edit of only the body. The hook below
covers edits, not a description drafted in a proposal.

### Skills That Replaced a Line in the Global Instructions

Recorded 2027-01-02. The old global instructions told agents to load `repo-work-tracking`, `agent-context-files`,
`repo-setup`, `git-worktrees`, and `subagent-delegation` before such work. The new ones are short, so these skills have
to load by their descriptions. The descriptions name the right moments, but nobody has tested them. Closes when each one
loads for most requests that need it, such as the first commit of a new project for `repo-setup`, and stays out of the
others.

### Load Skills at the Edit That Needs Them

Rules loaded at session start do not make an agent load a skill when the work arrives, so a hook should do it at the
edit. A Claude Code transcript recount from 2026-11-17 to 2026-12-07, excluding evaluation runs, measured three cases:

- **Tests.** In 14 main sessions that edited test files, a test skill loaded before the first test edit in 4, later
  in 3, and never in 7. `test-engineering` never loaded on an agent's own choice, and in 14 of 15 sessions the
  language rule naming the test skill was already in context. Subagents whose brief named a test skill loaded it
  first in 49 of 53 sessions; with a silent brief, 12 of 34 did. An earlier session that skipped these skills
  committed four defects their rules name (agent-setup's `docs/findings/skill-discovery-limits.md`).
- **Ledgers.** In 22 main sessions that edited a TODO or other ledger, `repo-work-tracking` loaded before the edit in
  4, later in 7, and never in 11, although agent-setup's rules name it since `bc049122`.
- **Skill descriptions.** See the entry above.

agent-setup's `skill_reminder` hook (`b2e4cafd`, deployed 2026-12-07, Claude Code only) now adds a one-line,
non-blocking reminder at an edit when the matching skill has not loaded: the language's test skill or
`test-engineering` for a test file, `repo-work-tracking` for a TODO, backlog, roadmap or changelog, and
`skill-writing` for a `description:` line in a `SKILL.md`. Recount Claude Code sessions after 2026-12-07 once about 15
sessions have edited tests. Done when that recount shows each skill loading before the edit in most sessions.

`root-cause-analysis` had no own-initiative load in that window, and `repo-setup` five. Neither has a file edit to
hook, so record whether the hook's results suggest another trigger point for them.

`github-ops` stays direct with its description unchanged: in headless main sessions it loads on every substantive
GitHub request, and a revised description scored no better
(`docs/evaluations/2026-11-16-github-and-history-triggers.md`). Real sessions loaded it once in that window. Short
questions such as "did the latest run pass?" still rarely load it.

### `git-worktrees` in Real Sessions

Up to 2026-12-07, no Claude Code transcript loaded `git-worktrees`, while 188 sessions used a worktree option
and 102 ran `git worktree add`. The skill was then re-centred on parallel lanes (`ab905ab`), and the global rules and
`subagent-delegation` gained a pointer to load it. A headless evaluation then loaded it on 18 of 18 worktree
requests with either description, so the rule, not the description, carries the trigger there. On 2026-12-07 itself,
1 of 5 real sessions that created a worktree loaded it, and only after 11 worktrees. Count loads again in
transcripts from after 2026-12-07 once about 30 sessions have created a worktree. Done when that count shows whether
agents load the skill in real work.

## Skill Fixes Found by the Transcript Review

Waits on an action plan agreed with me. An agent that reaches this work stops and drafts that plan with me first,
including the rules that keep the results good. It never fixes these items on the side of other work, because such fixes
have had to be redone. Once the plan is agreed, each skill's open items are checked when that skill is refactored
(decided 2026-12-28).

On 2026-12-26 I reviewed my agent session transcripts for corrections and for mistakes the agents admitted. Most of the
mistakes below happened although the skill covers the case. The names are today's. Nobody has compared the rows with the
skills that were rewritten since, so check first whether a row is still true.

| Skill | Mistake | Times | What could help |
| -- | -- | -- | -- |
| `documentation-writing` | Steps that a first-time reader cannot follow | 15 | The guide is done when somebody followed it from a clean start with nothing else |
| `documentation-writing` | Settings and reasons without an explanation | 6 | Say for each setting what it is, why this value, and what it protects against |
| `documentation-writing` | Details that repeat or tell the history | 3 |  |
| `documentation-writing` | Text of merge requests without full links and plain lists | 1 |  |
| `git-commits-and-recovery` | Messages that ignore the format of the repository | 14 | Read the bodies of recent commits and the templates too, not only the subjects. Do the same for a message that I paste myself |
| `git-commits-and-recovery` | A branch and a merge request for every small change | 8 | Say when small fixes share a branch, and name that branch by what it holds |
| `cli-ux-design` | Cryptic names for commands, recipes, and folders | 10 | Put each new name beside its neighbors, and say how a newcomer tells them apart |
| `writing-specs` | Items that fail a check by common sense | 5 | Check before each batch is shown, not once at the end |
| `writing-specs` | Devices that belong to one person, named by person and not by role | 1 |  |
| `plain-language-writing` | Measured numbers without what measured them | 5 | Name the tool and the unit at the first use |
| `define-goals-and-targets` | Details of the implementation, or the state of the work, in goals | 3 | Say the end state without the way to it |
| `usability-engineering` | Tedious steps, or steps where mistakes are easy | 3 | Walk through it, and count prompts, typed values, and stops |
| `skill-writing` | A skill described by how good its result should be | 3 | Name the job |
| `skill-writing` | One session taken as enough ground for a skill, or facts of one project left in a general one | 7 |  |
| `writing-for-agents` | Rules worded for the one machine or product where it happened | 3 | Name the kind of case |
| `writing-for-agents` | No look at what a new rule costs, or at what still covers a rule that gets cut | 4 |  |
| `test-engineering` | A check called blocked, without asking what it protects | 2 |  |
| `repo-work-tracking` | Entries in an issue tracker without what an entry needs | 1 | A harmless point may also stay unrecorded |
| `agent-context-files` | Nothing on where repeated records live | 1 |  |
| `autopilot-run` | The check before a run looks at prompts, not at what the run needs | 1 |  |
| The skills on code and design | My own machine, client, or names built into things that are meant to be general | 34 | `coding-standards` has a rule on this now |

The plan has to answer two known problems. More of the same wording makes the skills longer without fixing the mistakes,
and nothing measures yet whether a change helps. Done when each item has landed or been declined.

## Collect Failure Patterns and Turn Them Into Eval Cases

Waits until the [new skills are proven in real use](#prove-the-new-skills-in-real-use) and the [skill
refactoring](#refactor-the-skills) is done.

I want agents to save the failures they meet in real work, so that proper eval cases can be made from them and our
collection grows over time. The examples we have now are few. On 2026-12-30, a check of 72 findings from my past sessions
showed that only 14 had a cause that a reviewer could see in the skill's text. They gave three new flaw patterns and
three old skill versions to test with. The other findings came from skills that did not load, rules that were not
followed, my own preferences, and knowledge that only I or real use could supply.

To settle when this starts:

- **Where the instruction lives:** a global rule in agent-setup, a new skill, or an extension of
  `session-retrospective`, which already turns lessons from a session into fixes. A skill loads only when a request
  calls for it, and nobody asks for this in the middle of other work.
- **What one record holds:** for example the request, the skill and its version, what went wrong, whether the cause was
  in the text, and the repair.
- **Where records are kept:** real sessions hold private details, so raw records stay out of this repository. Only cases
  rewritten without them come here.
- **How a record becomes an eval case:** who does it and when, with a run without the skill first, to see whether the
  case shows anything.

Closes when a failure from real work has gone the whole way from a saved record to an eval case in use, or I decide
against it. Raised 2026-12-30.

## Build a Checker for Poor Wording

An idea for later, not urgent (2026-12-30): a helper that finds the simpler mistakes in skills and other instructions
fast. It does not replace a proper review by me or by agents. It makes both easier, because we no longer spend our time
on what a program can find. I once used `proselint`, which works from fixed lists and finds only what is on them. We
would not have to invent much of an algorithm, because the building blocks exist. From easy to hard, by first judgement:

| Technique | What it can find in our texts |
| -- | -- |
| Structure of the file, plain programming | Pointers to missing sections or files, "the list below" with no list there, placeholders in several styles, table cells of different form, a label repeated too often, a leftover editor's note |
| Patterns and word lists, as in `proselint` | "If appropriate", "when needed", filler words |
| Grammar parsing, where a small model marks the role of each word | Sentences with too many conditions or instructions, passive voice, "it" or "this" with several candidates (less reliable) |
| Similarity of meaning, where text becomes numbers that can be compared | The same rule said twice in other words, perhaps several names for one thing |
| Large language model | Contradictions, text that sounds odd, a missing subject |

The first row is the place to start. It needs only a Markdown parser, should give few false alarms, and would have caught
several flaws that I found by eye in `skill-writing`. The hard part is to stay quiet about good text, because nobody
listens to a checker with many false alarms. The most promising design is probably a mix: a program finds the
candidates, and a language model judges only those.

The research of 2026-12-30 leaves two ways: extend [Vale](https://github.com/vale-cli/vale), or write a small checker of
our own on `markdown-it-py`. Since version 3.32, [Vale's script rules](https://docs.vale.sh/checks/script) see the
sections, links, tables, and parts of speech of a page, so most checks inside one file could be Vale rules. They cannot
open other files, so finding a missing file or comparing two files needs a program of our own. Try two or three rules in
Vale first, because no tool was run for this research. The closest published test,
[a checker for wording in requirements](https://arxiv.org/abs/1611.08847), was right in 59% of its reports and found 82%
of the flaws on average. For unclear pronouns, only 26% of its reports were right, so leave those to a model or a person.

The first version checks these things, without a language model: missing files and sections, "below" or "the following"
with nothing there, mixed placeholder styles, uneven lists and tables, conditions that nobody can check, overlong
sentences with several conditions, near-copies, and words from a list of our own. Each rule starts as a warning. It may
block a commit only after a test on files that it was not tuned on shows few false alarms.

This closes when the first version runs on the skills here with a measured rate of false alarms, or when I drop the
idea.

## Pre-commit Stash Wipes Parallel Subagents' Edits

Find a fix, in any repository, for commits that lose edits other agents are making in the same working tree.
On 2026-11-16 the main session committed one batch of a dash pass while three subagents were still editing.
pre-commit stashes every unstaged change before its hooks run and restores the stash afterwards. One
subagent's edits made inside that window vanished twice, and a hook reported "files were modified by this hook"
for changes it never made.

The configuration cannot turn this off. In pre-commit 4.6.2, `pre_commit/commands/run.py` sets
`stash = not args.all_files and not args.files`, so a hook run from `git commit` always stashes, and no
`.pre-commit-config.yaml` key reaches that flag. Whether prek, the Rust reimplementation, offers a no-stash mode
is unknown; it is installed through mise but has no version set. Candidate fixes, none tried yet:

- give each editing subagent its own worktree, as guidance in `subagent-delegation` and the agents' rules;
- a git hook wrapper that runs `pre-commit run --files <staged paths>`, which skips the stash but checks the
  working-tree content rather than the staged content, so it can pass a commit whose staged version would fail;
- a no-stash mode in prek, if one exists.

Until then, `AGENTS.md` tells agents to commit only when no subagent is editing the checkout.

## Scenario Walk of a Design Against Real Use

On 2026-12-13, an upgrade command in one of my projects refused its normal case: its design stopped on any difference
between the device and the desired configuration, but an upgrade normally runs because that configuration has
changed. Every review had checked the code against the design, and none checked the design against the system's
realistic state when the command runs. That project's instructions now require such a walk. Consider making it
a step of `skills/review/architecture-review` (and perhaps `review-code-changes`): walk each command or flow through its
realistic preconditions, such as pending changes, version skew between components, an interrupt, and a rollback, and
judge whether the design's rules serve the normal case. Closes when the skill carries the step, or I decide the
repository rule is enough.

## Decide Branch Protection for `main`

`main` has no branch protection or ruleset (checked again on 2027-01-02), so the `check` workflow is not a required
status and a pull request, including a Dependabot one, can merge before CI passes. Decide whether to require the `check`
status, and whether to block force-pushes to `main`. Raised by the 2026-12-05 checker audit; I chose to decide it
separately. Closes when a ruleset exists or the decision not to add one is recorded here.

## Merge the Open Dependabot Pull Requests

On 2027-01-02, 16 pull requests from Dependabot are open, the oldest since 2026-12-11. All of them pass the checks. Look
closer at two things. `betterleaks` goes from 1.10.1 to 2.0.3, a new major version of the scanner that keeps secrets out.
`mdit-py-plugins` and `markdown-it-py` each have two, one for `uv` and one for pre-commit, and both places need the same
version. Settle the [Rust examples check](#decide-the-future-of-the-rust-examples-check) first, because the five for it
may not be needed. Closes when each one is merged or closed, and `just check` passes on `main`.

## Decide the Future of the Rust Examples Check

The `rust-examples` check builds, lints, and runs the 25 Rust examples in the skills. I suspect it has outlived its
purpose. A review on 2026-12-28 found no example defect that the Git history or a failed CI run credits to it, though a
defect fixed before its commit leaves no trace. The examples have not changed since 2026-11-28. A run takes about half a
second when nothing changed, and about 38 seconds in CI without a cache.

The upkeep costs more than the runs. Ten of the 48 Dependabot pull requests were for its host package,
`checks/rust_examples/`, and their merges once broke its lockfile (fixed in `1f6ebbc`). On 2027-01-02, 5 of the 16 open
ones are for it again. The options are:

- keep it, but drop the `cargo` block from `.github/dependabot.yml` and bump the crates by hand when a Rust skill is
  revised; a crate release that breaks an example then shows up later;
- keep it as it is; or
- remove it, with its host package, tests, CI cache, and the `rust` tool pin, which leaves the examples untested.

Closes when I have chosen one and the change has landed.

## Risk Scan for Third-Party Skills

Vet an upstream skill for risky code before adopting, adapting or re-pinning it. Raised 2026-10-10 by a
session that evaluated [Skills-Manager](https://github.com/jiweiyeah/Skills-Manager) (v2.2.0, commit
`bc3c8bd`, MIT) and rejected it as a tool: it has no lockfile, deploys symlinks and hard-codes Claude Code's
skills path. Its pre-install risk scan, in `crates/core/src/services/risk/`, is the pattern worth keeping:

- It parses the code blocks out of a skill's Markdown and its scripts.
- It matches them against rules such as `curl | sh`, remote fetches and credential reads.
- When the rules find nothing but the skill does contain code, it sends the skill to an LLM for a second
  review.
- It caches each result per skill revision.

Here it would run on an upstream skill before its material is adapted into this repository. The same scan
would also serve the pin-time gate in agent-setup, which deploys third-party skills pinned by commit.

Write an independent implementation with rules that fit our own sources. MIT would allow copying the upstream
rules, but the set is small, and borrowing the pattern avoids the dependency. Keep the LLM step out of
`just check`, because each run costs a model call.

## Model Evaluations

New evaluations run with `just evaluate`, which runs a skill's eval cases through plain promptfoo in this repository;
[evaluations/README.md](evaluations/README.md) says how. Each evaluation below still waits for allowance and a decision.

On 2027-01-01 I decided that a test bench of my own replaces `evaluations/` here, so that one tool does the job. It is
a Python program that runs Claude Code, Codex, and Copilot in containers without promptfoo. It moves here after it has
tested my global instructions where it is now. The move includes these steps:

- Compare it with `just evaluate` point by point, and close the gaps that matter.
- Convert the skills' `evals/behavior.json` and `evals/activation.json` files to the format of
  [agentskills.io](https://agentskills.io/skill-creation/evaluating-skills), and make the schema check follow.
- Clean the program for a public repository. `just check` must still pass without Podman or a login.
- Remove `evaluations/`, Node from `mise.toml`, and every recipe, setting, and document line that names them.
- Let `skill-production` use the test bench for clean sessions, if it does that better than the commands in its
  `references/clean-sessions.md`.

Done when `just evaluate` or its successor runs a skill's cases through the bench and promptfoo is gone.

The run-heavy records in `docs/evaluations/` (`cli-ux-skills`, `define-goal-project-goals`, both pipeline rounds, and
`project-quality-review`) stay as input for those runs. They can go once `just evaluate` covers their cases. Decide then
with me which of the other old test records can go.

### Reverse-Engineering Set

The `skills/reverse-engineering/` group has no `evals/` folder, and its client discovery and model behavior were never
measured. Its native tools (Ghidra with its MCP server, radare2, TShark, Volatility, angr, Z3, and Triton) were not
installed when the group was reviewed on 2026-10-18, so their paths never ran. Smoke-test each with a disposable
program and synthetic input before a live target. agent-setup's installer does not deploy the group yet.

### `context-compression`

The independently written `context-compression` replacement has durable fixtures and static validation; its
model evaluation is deferred to protect the weekly allowance. When allowance and a decision justify it:

- Run the six package cases on one client first, comparing with no skill and, where useful, the
  [original semantic-compression skill](https://github.com/can1357/oh-my-pi/blob/a1a07fa9e13073e1f48c5422e76e2aac5b524b49/.omp/skills/semantic-compression/SKILL.md)
  at the pinned upstream commit.
- Treat any changed negation, authority, alternative, condition, quantity, chronology, attribution, uncertainty,
  or exact identifier as a fatal failure regardless of aggregate quality.
- Require visible deletion of safe scaffolding in `safe-grammar-deletion`; check `superseded-state` for
  additive-summary failure (only one decision current, the rejected alternative and its rationale still
  legible).
- Measure the target model's actual input tokens when exposed; otherwise label word/character counts as
  proxies.
- Add a second client only if the first run supports deployment confidence or exposes a model-specific
  uncertainty; report live allowance before repetitions.

### Compare With Anthropic's `skill-creator` Pipeline

Check Anthropic's official `skill-creator` plugin, including the assets that ship beside the skill: its agents and its
evaluation pipeline, which could improve this repository's evaluation setup. Source:
<https://github.com/anthropics/claude-plugins-official/tree/main/plugins/skill-creator/skills/skill-creator>. The skill
itself already gave ideas to `skill-writing`; the agents and the pipeline have not been evaluated. Weigh the pipeline
against `just evaluate`, as described above. The plugin is `Apache-2.0`, so adapting material brings that license's
obligations. Raised 2026-10-11.

### `usability-engineering` Eval Gaps

Add a case to `skills/ui-ux-design/usability-engineering` for reviewing a recent interface change. Run the current cases
with at least two repetitions per model. The recorded evaluation ran once per model on one client.

### `accessibility-engineering` Eval Gaps

The `skills/ui-ux-design/accessibility-engineering` evaluation has no case for review mode, the quick check and its
300-word cap, a target the user sets at AAA, a document or native app under EN 301 549 clauses 10 and 11, or a clean
page where the agent finds no failure and must still refuse to write "conforms". It ran once per model on one client.
Add a case for each, such as a review of a diff that adds a sticky header and a 20-pixel icon button, and rerun with at
least two repetitions. The description has no trigger for contrast, alt text, ARIA, or a procurement conformance report
(VPAT); add one only if a trigger evaluation shows misses.

## Re-review the Retired Brooks Skills

The six `brooks-*` skills, archived as `archived/code-health/` on the `archived` branch, are vendored from brooks-lint
and no longer deployed, while the pipeline's own skills are defined first; `project-quality-review` now owns
whole-project quality. Decide for each whether to restore it to `main`, rewrite it, or delete it. Their overlaps:
`brooks-health` and `project-quality-review` answer the same requests; `brooks-sweep` fixes autonomously after one
consent, against `project-quality-review`'s approved-findings fix; and `brooks-audit`'s onboarding tour overlaps the
newcomer walkthrough. Their reports compute 100-point health scores in prose, which the repository's report shape rules
out. If a skill is kept, move that arithmetic into a script per package with the tables as its data, and move
`brooks-debt`'s pain-times-spread bands and `brooks-health`'s finding caps into the same script.

## Review Documentation Skills Against Reader Tasks

Use the next documentation skill reviews to check what agents produce on real project tasks. Check the skills
that write individual documents, design or audit the documentation set, and review project quality.

- **Keep guidance current and give each answer one home.** Check that changes to commands, prerequisites, and
  behavior also update the affected guides. A contributor should find one complete development environment setup
  guide, linked from other entry points that need it. Check for scattered steps, duplicate instructions, and stale
  copies.
- **Put each document where its reader will look.** Identify the reader by what they need to do or decide and
  what they already know. Walk the entry points for software developers, software architects, product users,
  and agents. Check that the existing layout guides placement, including when its convention is unwritten.
  A consistent mix of organization by subject and by document type can work. Check whether a system design, a
  guide to running a debug image on a platform, development environment setup, and an architecture overview with
  diagrams are easy to find for their respective tasks. Agents have reached for the fallback tree too early.
  Reuse the [placement evaluation](skills/documentation/documentation-architecture/evals/behavior.json) to check that
  behavior. `documentation-architecture` has to lead a new contributor from the README to the right procedure, and an
  agent from `AGENTS.md` to the guidance for the same task.
- **Keep the skills and their output focused.** `documentation-writing` has grown long and hard to apply.
  Check whether agents find the rules they need. Check the resulting docs for plain language, easy-to-find facts,
  figures and commands, and prose that earns its space. Cut jargon that obscures meaning, buzzwords, filler, and
  prose that repeats the code or tells the reader what they can already see.
- **Give users and contributors at least equal attention.** Run a first-use task from the user entry point and
  a development setup from a clean checkout. Check what each reader can finish, where they get stuck, and how
  they recognize success. Complex projects can warrant more attention to contributors, including where to find
  helper tools, what they do, and how to use them after setup.
- **Check what helps people continue the work.** Look for a clear purpose, goals, intended audience, scope,
  and targets. Check whether the architecture overview helps a contributor trace a representative change to the
  right code and tests. In a whole-project review, check whether the source layout groups related work by concern
  or uses a consistent mix of patterns. Check whether clear responsibilities keep that change local.

Record which path each reader took, where they looked or got stuck, and what they could verify. For description
changes, test whether realistic requests load the skill, including requests that describe a problem without naming
the document or skill.

Each kind of documentation work has one owning skill now, and `documentation-writing` routes to them. The
[merge of `docs-structure-audit`](#merge-docs-structure-audit-into-document-organization) and the question of
[links](#settle-how-far-agents-navigate-by-links) concern the same skills, so take the three up together. Closes when
each point above holds on a real project task, or I drop it. Raised 2026-12-11.

## Settle How Far Agents Navigate by Links

Decide what the skills on documentation and on agent instructions should say about finding a document by following links
and references. My earlier rules and skills told agents to navigate this way, and the results were mixed, so an agent
can't be trusted to find a file by itself. A pointer has to say when to open it. Links are still good practice, because
they help people find their way in the docs a lot, even where an agent gains nothing from them.

This stays out of the definition of progressive disclosure in the new `skill-writing` skill, which covers only the files
inside a skill. Candidates to change are `documentation-architecture` and `writing-for-agents`. `agent-context-files`
has it already. Pick this up when one of them is refactored. Closes when each of them that gives advice on links says
what the links do for people and what an agent needs besides them. Raised 2026-12-29.

## Refresh the PlantUML Image Pins

`skills/diagrams/plantuml-diagrams/container/Dockerfile` pins the Temurin base image digest, the Ubuntu snapshot date,
and the PlantUML and Graphviz releases with their SHA-256 values. Nothing bumps them, so the image never gets the base
image's or Ubuntu's security fixes. Rendering runs with networking off, which keeps that risk small, but it grows with
age. Graphviz 16.x was already out when 14.0.1 was pinned. A bump makes every committed SVG stale, so it costs each
project a rerender; the skill's `README.md` gives the steps. Check the pins every six months, or sooner when a security
advisory names PlantUML, Graphviz, or the JRE. Done each time the pins are current, the tag revision is bumped, and the
checker's tests and a real render pass. Raised 2026-12-25.

## `autopilot-run` Close-Out Needs an Armed Eval Case

`skills/agents/autopilot-run` now keeps the run ledger in an ignored, timestamped working file and
empties it into commits and the TODO ledger at the end of the run. Its only eval case grades the handover, before the
goal is armed, so nothing yet shows a real run moving open items into TODO, running the closing evidence after that
commit, and deleting the ledger. Add a case that arms the goal over a short list with one item that must be parked, and
grade the close-out from the trace and the repository afterwards. Each run is a whole unattended run, so it needs
the cost stated before it starts. Closes when the case exists in `evals/behavior.json` and one run of it is graded.
Raised 2026-12-25.

## Add an Installer README to Each Skill That Needs One

`AGENTS.md` now asks for a `README.md` beside `SKILL.md` whenever a skill's installer needs notes that `SKILL.md`
does not carry, shaped as the Skill READMEs section of `docs/skill-conventions.md` says. The skills in
`skills/diagrams/` that run outside tools have one. Most other skills that run an outside tool name it with no tested
version, such as `sops-secrets`, `age-encryption`, and the Nix and Yocto skills, and someone copying one finds a version
mismatch only when a command fails. Review every skill: add a README where a tool, version,
rejected tool, or install caveat needs recording, and move any rejected tool now recorded only under `docs/` into its
skill's README. Closes when every skill whose commands run an outside tool has a README naming the tool, and no
rejected tool is recorded only outside a skill. Raised 2026-12-25.

## Gaps in Existing Skills

Each part is missing material in a skill that exists, with the sources to fill it from.

### `kasetto-skill-sync` Leaves Out the Scope of Its Commands

Several commands in `skills/agents/kasetto-skill-sync/SKILL.md` stand there without a scope: `kst sync`,
`kst sync --update`, `kst lock -P <name>`, `kst lock --check`, `kst list`, `kst doctor`, and `kst clean`. Without
`--project`, they use the global lock, unless the config sets `scope: project`. An agent that works on a project can
then check or change the wrong lock.

Tried on Kasetto 3.18.0 on 2026-12-30, in a throwaway folder whose config sets no scope:

- After a source changed, `kst lock -P a` printed `Locked 0 items` and exited with 0. The project lock stayed out of
  date, and `kst lock --check --project` still failed.
- `kst sync` without `--project` wrote a second, global lock beside the project's.
- With `scope: project` in the config, `kst lock --check` read the project lock without the option. So the sentence
  that `--project` is required does not hold for every config.

Other points from the same four test reviews: step 4 tells the agent to commit both files, even if the user only asked
for a sync. The advice for one stale empty folder is `kst clean`, which removes every asset of that lock. Nothing says
what to do when `kst` is missing.

The skill was checked against 3.8.0 and 3.9.0. On 3.18.0, three of its traps still exist: a folded description, the
last skill of a removed `sub-dir`, and a stale empty folder. Not tried: a new `ref:` that leaves sibling skills on the
old one, because that needs a remote source. Closes when each command names its scope or the skill says once how to
choose it, the other points are settled, and the version notes hold for the version in use. Raised 2026-12-30.

### Crypto and FIPS Depth for the Yocto Security Set

`yocto-security-hardening` routes to `meta-wolfssl` as the FIPS-capable option and states its GPL-2.0/commercial
split, but **it cannot answer "how do I ship FIPS-validated crypto"** beyond that pointer. A real treatment
needs the certificate scope, the validated module versions the layer targets, and the module boundary a
compliance-evidence package must reflect — all unverified. This is the only substantive gap left in the
three-skill set (otherwise complete as of 2026-09-08).

Placement leans toward `yocto-vulnerability-management`, which now carries the CRA provisions (Annex I SBOM,
support period), so a validated module's certificate and boundary sit closer to its compliance-evidence
material than to hardening's configure-and-verify lane. Decide placement as part of the research pass.

Related and unfinished: post-quantum crypto has no upstream answer either; the two Yocto-native candidates
(`meta-oqs`, `meta-quantum-safe`) are both self-described as experimental and never compared.

### Testing a Yocto Build

I noticed on 2026-09-08 that no skill covers how to test a Yocto build and what it produces: `oe-selftest`, `ptest`,
`testexport`, `runqemu` as a test harness, and tests for reproducible builds. `yocto-security-audit` covers `testimage`,
but only for security tests. Open is whether the rest belongs in `yocto-development` or in a skill of its own. My notes
are in agent-setup: `git show 7de1371f:docs/research/embedded-skills/testing-coverage.md`. Done when a skill covers it,
or I have declined it.

### `oelint-adv` in `yocto-development`

`oelint-adv` checks Yocto recipes for common mistakes. It is a candidate for `yocto-development`, and I have not decided
on it. My notes are in agent-setup: `git show 7de1371f:docs/research/embedded-skills/tooling-candidates.md`. Done when it
is in the skill, or declined.

### Better Sources for Testing Timing and Interrupts in MCU Firmware

The C and C++ testing skill's advice on testing MCU timing, interrupt handlers, and concurrency rests on thin
evidence. Section 6.4 of `docs/research/2026-11-23-c-cpp-embedded-sources/c-cpp-testing.md` holds what exists. Only
the fake clock and the directly called time callback have an expert source, Grenning's free conference paper (PDF page
17). Calling an interrupt service routine from a test, register-level fakes for interrupt state, and the limits of host
tests are inference or come from one low-authority article. Find primary or expert sources: Grenning's and Feathers'
books, vendor application notes from ST, NXP, Nordic, TI, or Microchip, RTOS test documentation, and published talks.
The skill's `references/firmware.md` already marks which pieces are inference; replace each with a sourced claim,
or drop the piece that no source supports.

### Worked Example for `test-engineering`

`test-engineering` has no worked example: its strategy reference teaches by rule alone, and its deliverable template
is an empty skeleton. Take the example from a real testing engagement, never an invented one, because an invented
example shows the format without showing the method works on a real system. When such an engagement happens, carry
one behavior through risk, level, size, oracle, taxonomy sweep, and non-goal, in about 25 lines in
`references/test-strategy.md`. Public `test-engineer` skills have no worked example to borrow either.

## New Skill Candidates

Skills nobody needs yet, each with what is known.

### MCP Server

No skill covers writing an MCP server; the collection only configures and reviews them. Write one from the MCP
specification and an official SDK. Cover at least these: a stdio server writes only protocol messages to stdout and
logs to stderr, a failing backend comes back as a tool result marked as an error while the server keeps running,
and a tool bounds its input, its run time, and the size of what it returns.

### QA Testing

The catalog has no skill for the work of a QA tester, such as writing test cases from requirements or acceptance
criteria, exploratory testing, bug reports, and triage of failed runs. `test-engineering` covers test strategy and
automated tests in code. Start from
[Agent Skills for QA](https://www.aidriventesting.ai/insights/agent-skills-for-qa-testing) (updated 2026-12-23), which I
want to explore more deeply. It builds a small `writing-test-cases` skill with a field standard, a choice of test
techniques, and a script that checks the finished cases. Its rule to write `QUESTION:` instead of inventing an expected
result is worth keeping. The post says that the skill was never tried with a model, and it comes from a company that
sells testing tools. It advises several narrow skills instead of one for all of QA, so decide the scope first, and where
the border to `test-engineering` runs. Closes when a QA skill is in use, or I decide that `test-engineering` should
cover it. Raised 2026-12-29.

### Git Town

No skill covers [Git Town](https://www.git-town.com/introduction.html) (MIT, latest release `v24.2.0`, read
2026-12-05), a CLI that layers a branch workflow over Git: creating, syncing, proposing, and shipping feature
branches, stacked branches, and branch types such as perennial, prototype, and parked. Write it from the Git Town
documentation and its `.git-branches.toml` reference (<https://www.git-town.com/configuration-file>). Cover setting
up that file for a repository, the everyday commands, sync and ship strategies, and stacked changes, and say where it
hands to `git-commits-and-recovery`, `git-worktrees`, and `github-ops`. NetBird's
[`.git-branches.toml`](https://github.com/netbirdio/netbird/blob/9e77c1e457d19f066f2552c761d80c769ab958d4/.git-branches.toml)
is a worked example: squash-merge shipping, merge sync for feature branches, rebase for perennial ones, and release
branches matched as perennial by regex.

### Embedded Firmware

The collection has MCU debugging (`mcu-firmware-debugging`) and firmware C style (`c-cpp-style`'s
`references/firmware.md`), but nothing for writing firmware: registers and GPIO, timers, ADC with DMA, UART, I2C,
SPI and CAN, RTOS patterns, low-power modes, and linker scripts. Write it from primary sources: the chosen
family's reference manual and CMSIS/HAL headers, the FreeRTOS docs and kernel source, and the ARM architecture
manuals.

[Jeffallan/claude-skills `plugin/skills/embedded-systems`](https://github.com/Jeffallan/claude-skills/tree/bdbd3bb9179a3512b92d2b0ce593b42e4b8fd819/plugin/skills/embedded-systems)
(MIT, read 2026-11-26) gives a topic outline for STM32F4 and FreeRTOS. About half its register code is wrong
against ST's CMSIS headers and HAL, so take the outline only. Its errors double as the traps the skill must cover:

- timing maths against the wrong bus clock;
- assumed LSI frequencies;
- `SLEEPDEEP` left set after Stop mode;
- DMA stream flags left uncleared before re-enabling;
- ST flag-clear sequences done out of order;
- `FromISR` calls without regard to `configMAX_SYSCALL_INTERRUPT_PRIORITY`;
- a vector table without `KEEP`, which `--gc-sections` discards.

Ideas worth keeping: work deferred from an ISR to a task, task notifications instead of a semaphore when one task
waits, BASEPRI-aware critical sections, stack painting below the stack pointer, unused pins set to analog mode,
and clock gating per peripheral.

### General Linux Security

A skill for hardening a Linux system that does not depend on how it was built: kernel options, compiler flags, limits
for `systemd` services, and what verified boot protects. The Yocto security skills cover only their own build system. My
local notes have a list of unchecked leads, in `records/2026-09-08-yocto-security/general-linux-security-leads.md`. Done
when the skill exists, or I have declined it.

### Embedded Work in QEMU

A skill for running and testing embedded systems in QEMU. I have not decided on it. `qemu-emulation` exists, but it
covers reverse engineering: how to run an unknown binary or firmware to study it. My notes are in agent-setup:
`git show 7de1371f:docs/research/embedded-skills/qemu-skill-candidate.md`. Done when the skill exists, or I have declined
it.

### Assembly Skills for Non-Arm Cores

The reverse-engineering group reads only Arm assembly, and firmware increasingly runs on RISC-V (ESP32-C, GD32V,
SiFive and many SoC management cores) and Xtensa (ESP32, ESP8266). Each needs its own skill, shaped like
`arm-assembly`: the instruction set and its calling convention, Linux system calls where they apply, and bare-metal
exception entry, startup code and RTOS ports. Source RISC-V from the ratified ISA manuals and the psABI, and Xtensa
from Cadence's ISA reference and Espressif's ESP-IDF. Write one when a firmware task needs it.

### `tui-ui-ux`, Beside `cli-ux-design`

Build `tui-ui-ux` beside `skills/ui-ux-design/cli-ux-design` for full-screen terminal interfaces: layout, keybindings,
focus, resizing, redraw, screen-reader behaviour, and a TUI review order. `cli-ux-design` covers one-shot commands
and inline prompts and states full-screen interfaces as out of scope, because they need a different checklist.
Decided by the user on 2026-11-07 while designing `cli-ux-design`.

Sources are surveyed and recorded in `docs/research/2026-11-23-tui-ui-ux-sources/`. The strongest existing skill is
`gfargo/tui-design-skill` (MIT, about 300 KB); `hyperb1iss/hyperskills` `tui-design` is MIT, and
`wimpysworld/nix-config` `tui-design` is an older MIT copy of gfargo's, despite its repository's BlueOak licence.

Next comes a control round without the skill: five cases, one Sonnet run each.

1. Build a small log-viewer TUI.
2. Review a fixture TUI with planted defects: Esc quits, colour-only status, no terminal restore after a crash, a
   hard-coded width, and a Ctrl+S binding.
3. Add background loading to a list whose selection is tracked by position.
4. Answer a screen-reader user's report that the app is unusable.
5. Add tests that the layout survives a resize.

Two questions for the user come first:

- Framework scope: framework-neutral with Ratatui, Textual, and Bubble Tea as examples (recommended), or deeper on
  the frameworks the user builds with. The answer also picks the fixture language, Python with Textual by default.
- Wording: a compact skill in our own words crediting gfargo and hyperskills (recommended), or an adaptation of
  gfargo's MIT references.

### Visual Design Systems

A general skill for visual design-system work: design tokens, a type scale, spacing, colour palettes built from
tokens, and component states across themes. `usability-engineering` and `accessibility-engineering` cover usability
and WCAG, but not tokens or typography, and the designer lane in agent-setup loads only those two. Little web or GUI
work has needed it so far (decided 2026-12-07), so it waits for a real task, which also supplies the control runs. A
starting idea is the old Oh-My-Pi 15 designer's method, whose only copy is gone: a token-first procedure, explicit
states, and a list of generated-looking patterns to avoid. Done when the skill exists in `skills/ui-ux-design/` and the
designer lane loads it.

### AI-Output Verification

I have used awesome-copilot's `doublecheck`, and it worked well. It checks AI-generated output in
three layers (a self-audit, verification against sources, and an adversarial review) and reports each claim with
its source links. Read
[`skills/doublecheck/SKILL.md`](https://github.com/github/awesome-copilot/blob/93fc8b9ee3ef56b9b5e7261e6ce92d314cb2c1cf/skills/doublecheck/SKILL.md)
(MIT; not yet read) and its wrapper `agents/doublecheck.agent.md`. Compare them with `in-depth-research`,
`librarian`, and the reviewer subagents of the installing setup, then decide whether to adapt the skill or write
one independently.

### Session Backtrace

Build `session-backtrace` in `skills/agents/`: on request ("where are we", "bt"), rebuild the session's
task stack from its full transcript rather than from the compaction summary, and draw it as a stack with done,
current, and remaining steps. Feasibility was assessed on 2026-09-30 and deferred by the user. It is a check on
the task-list, checkpoint, and working-notes rules, and the recovery when a session did not keep them.

Source: ducktape's `skills/backtrace/SKILL.md` at `4ad338af25ea537dc7f817390b2e25c2a7a903f0`
(<https://github.com/agentydragon/ducktape>), AGPL-3.0, so take ideas only and write the text independently. Its
history recovery leans on a `session_logs` skill that was never fetched.

What the assessment established:

- **Size is feasible when tool output is skipped.** This session's transcript was 26 MB across five
  compactions, and every real user message together came to about 53 KB (about 13,000 tokens). A bundled script
  prints the spine (user messages, compaction summaries, assistant prose) and the agent reads that in full.
- **Finding the current transcript is the hard part.** After a compaction, the session ID the agent sees is
  not the transcript's file name: the working ID `e0d6a72d` belonged to `c7c88a93-….jsonl`. Newest-by-mtime is
  wrong when sibling sessions share a repository. For Claude, the PreCompact breadcrumb in
  `~/.config/claude/hooks/capture-pending.jsonl` records each session's ID and `transcript_path`; use it as the
  anchor. When the transcript stays ambiguous, report a partial backtrace labelled as such.
- **Harness coverage:** Claude and Codex first. Codex keeps transcripts under `~/.codex/sessions/`.
  `src/tools/session-scoring/` already parses both formats, but a global skill cannot import a repository
  tool, so the skill bundles its own stdlib script.
- **Risks:** Claude's transcript fields (`isCompactSummary`, `isMeta`, the `compact_boundary` system subtype)
  are undocumented and can change, so test the script against a real transcript. Transcripts can hold
  secrets; the output stays local.
- **Keep it separate from `session-handoff`,** which briefs a different recipient; this answers the user now.

### Pi Extension Porting

A skill for making a Pi extension run on oh-my-pi (OMP), and for keeping one extension working on both hosts. Write
it from OMP's own source for its Pi compatibility layer, verified against the OMP version current at the time.
The skill is coupled to Pi and OMP, so it goes in an agent-named directory, the first in this repository: decide
the directory name.

## Unevaluated Candidate Sources

Recorded without a full read; each entry says what was read, and the rest is path-based inference, not evidence.
Before using any material, read the repository license and any separate prose/content license from primary
sources, record provenance, and decide whether the source overlaps an existing skill.

- [wshobson/conductor](https://github.com/wshobson/agents/tree/main/plugins/conductor): inspect as a plugin,
  including agent definitions and commands Kasetto would not deploy as skills.
- [mkobit/chezmoi-skills](https://github.com/mkobit/chezmoi-skills): compare against our
  `skills/developer-environment/chezmoi-dotfiles` skill for coverage gaps and better patterns worth writing
  independently.
- [a5c-ai/babysitter](https://github.com/a5c-ai/babysitter): research the `graph` fields in its skills'
  frontmatter and whether our skills should adopt something like them. The user flagged them on 2026-09-30,
  handing over [`jtag-swd-debug`](https://github.com/a5c-ai/babysitter/tree/main/library/specializations/embedded-systems/skills/jtag-swd-debug)
  as reference material for the embedded debugging skills; that skill is the example to start from. At commit
  `feb68abe397acc14f32b34984975c48fedba2b33` (MIT), the fields are typed edges into babysitter's "atlas"
  knowledge graph: `graph:` lists `domains`, `specializations`, `skillAreas`, and `roles` as prefixed ids such
  as `skill-area:rtos-programming`. `packages/atlas/scripts/generate-library-nodes.mjs` turns each into an edge
  such as `lib_requires_skill_area`, `graph-quality.mjs` scores the result, and the target ids live under
  `packages/atlas/graph/`. Whether anything reads the generated graph at run time is unverified; that, and
  whether such edges could drive on-demand skill discovery in the installing setup, are the open questions.
- [mohitmishra786/low-level-dev-skills](https://github.com/mohitmishra786/low-level-dev-skills): mine for inspiration on
  further low-level and embedded skills, noted on 2026-10-24. It is MIT-licensed and already a source for
  `gdb-debugging`, `debug-server-setup`, `arm-assembly`, `qemu-emulation`, and `reverse-engineering-methods`, each
  pinned at commit `bdc58472fa9f309ed1b3f7d985a0d8e9bd8f4608`, which was also upstream `HEAD` on 2026-10-24. Only the
  paths those packages name were read (`skills/debuggers/`, `skills/embedded/openocd-jtag/`,
  `skills/low-level-programming/assembly-arm/`, `skills/qemu/`, `skills/security/reverse-engineering`). Section 2.2 of
  `docs/research/2026-11-23-c-cpp-embedded-sources/third-party-skills.md` read 17 more of its skills at
  `18f29518a47fda070e6ec1268cb577692fae9a10`; the rest is unread: list its skill directories, check each against our
  skills for coverage gaps, and write any adopted material independently or carry the MIT notice per
  [docs/attributions.md](docs/attributions.md).
- [washabii14/agent-skills](https://github.com/washabii14/agent-skills): its only skill folder,
  `skills/automotive-embedded-skills`, suggests automotive embedded material; compare it with the embedded
  skills for coverage gaps. The GitHub API reported an MIT licence and a last push on 2026-02-27 when this
  entry was written; the LICENSE file itself is unread.
- [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills): a single `CLAUDE.md`
  of coding guidelines drawn from Andrej Karpathy's observations on LLM coding pitfalls, which I once installed
  as the `karpathy-guidelines` skill. Compare it with `coding-standards`. The GitHub API reported no licence on
  2026-11-27.

## Decide Which Skills Support Windows

Decide which skills should also work on Windows. Most skills here target Linux only, and the user needs Windows support
for some of them later (stated 2026-11-23); macOS is out of scope, because the user does not use it. No skill has been
assessed yet, and which ones need Windows is unknown. `skills/secrets-and-encryption/hardware-security-keys` is partly
laid out for the addition: its YubiKey, Nitrokey 3, and OnlyKey references keep their operating-system facts under a
`## Linux` heading, so a `## Windows` section can sit beside it, while the vendor CLIs that run on both stay in the
shared sections. Its `compatibility` field says Linux and would change with that section.
