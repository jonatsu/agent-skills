---
name: agents-context-docs
description: "Create, maintain, and audit a repository's AGENTS.md, CLAUDE.md, scoped agent instructions, and llms.txt. Use for a new repository's orientation, when a change makes that guidance about the stack, shared commands, or top-level areas stale, or when asked to write, fix, or audit those files. Documentation layout and routing belong to documentation-architecture."
license: Apache-2.0
compatibility: Requires Python 3.9 or later on PATH for scripts/check-agent-context.py. Every other capability works without it.
metadata:
  author: Joonas Onatsu
---

# Agents Context Docs

Build and maintain the smallest repository-local context system that gives each intended agent accurate,
useful guidance.

Repository facts are the authority for commands, paths, architecture, and conventions. Verify each claim
against the repository or label it unverified. Do not infer an ecosystem for a greenfield repository or choose
between conflicting manifests without evidence.

## Scope

This skill covers instruction files and the context around them: root and nested `AGENTS.md` or `CLAUDE.md`
files, vendor-specific instruction files, and `llms.txt`. **Scope follows the file, not the repository.** A
ruleset authored here and loaded at user or machine scope is an instruction file, and the tests below bind
harder there, because every word is charged to every session of every agent rather than to one repository's. A
tracked file this repository only relays into another environment, such as a deployed copy of something
authored elsewhere, is a payload rather than context.

Instruction files provide guidance. Hooks, permissions, and continuous integration provide deterministic
enforcement. When a rule must hold every time, propose or identify the enforcement mechanism and use prose
only to orient the agent.

## Choose the Branch

- **Initialize:** create instruction files or add support for a target agent. Write a root orientation directly when
  the root instruction file is the only document in scope. When the work also needs a documentation layout or routing
  decision, start with `documentation-architecture`, which invokes this branch as the executor. Then read
  [references/initialize.md](references/initialize.md), and load templates only if needed.
- **Maintain:** make a focused or broad update, repair drift, reconcile files, or migrate topology. Update the
  affected orientation lines in the same change when the stack, shared commands, or durable top-level areas make them
  stale or incomplete. Read
  [references/maintain.md](references/maintain.md).
- **Audit:** assess validity, loading, usefulness, coherence, or behavioral evidence without assuming edits
  are wanted. Read [references/audit.md](references/audit.md). This branch's object is instruction files;
  auditing the documentation system above them (genres, routing coverage, layout) belongs to
  `documentation-architecture`, which delegates the instruction-file level back here.

Read [references/loading-model.md](references/loading-model.md) when the branch must determine filenames,
precedence, includes, nesting, reload behavior, or symlink support. Load only the relevant client adapters.

## Shared Invariants

- Establish the target agents and repository boundary before judging topology.
- Preserve useful non-obvious knowledge, rationale, ordering constraints, failure modes, and generated-content
  boundaries, routed by when the agent needs them. An obligation the agent must satisfy before it can know it
  has a problem belongs in the instruction file, as one imperative line. Evidence needed only after a symptom
  appears belongs in a separate findings file that a symptom index points to. Never delete preserved evidence
  to shorten an instruction file; relocate it.
- The symptom index may live outside the instruction file, in the evidence directory's own `README.md`, with the
  instruction file routing to it. That trade is real rather than free: an instruction file arrives without being asked
  for, an index only when something follows the route. So keep in the always-loaded instruction file (the `AGENTS.md` or
  `CLAUDE.md` an agent loads in every session) the symptoms an agent meets **while already in trouble**, and leave the
  ones it looks up deliberately to the index. A symptom owned by a subtree belongs to that subtree's instruction file
  and should never reach the root at all.
- Agents reach most documents by search or by links between documents, and take a route from the always-loaded file for
  a minority of reads. So a route never delivers a must-follow rule: keep that rule in the always-loaded file or in a
  file the client loads by itself. Name each routed file for its subject, and put the verbatim error or identifier a
  search would use in its first lines.
- **Write in plain language, and size detail to consequence.** Plain language, as ISO 24495-1:2023 defines
  it, lets the intended readers easily find what they need, understand what they find, and use that
  information. An instruction file is read under load by something deciding what to do next, often a different
  agent or model from the one that wrote it. So every sentence carries a fact, a constraint, or an action, and
  each one leads with the rule rather than its rationale: an agent that stops reading mid-passage must still
  have the obligation. Prefer the specific term to the general one, ordinary words to impressive ones, and one
  term per concept. Write complete sentences, one instruction each within 20 words, with any condition first;
  keep other sentences within 25 words. Omit filler, repetition, hedging, and praise for the repository or its
  tools. Brevity never costs a constraint, a risk, an ordering dependency, or a trade-off: state what the
  reader must not get wrong in as much detail as getting it wrong would cost.
- Never overwrite or automatically reconcile two divergent real context files. Show their unique and
  conflicting content, explain which clients receive each file, and ask which content should survive.
- Reuse authorization in the user's request. Ask only when an unresolved choice changes topology, public
  behavior, compatibility, data preservation, cost, or scope.
- Create a vendor-specific file only for a target client or a verified repository need; recognizing its name
  is not a reason.
- Route to a repository skill by its name and the task that calls for it: "Before adding a service, load the
  `deploy-service` skill." Each client then loads it through its own skill mechanism. A `SKILL.md` path leads
  the agent to read the file outside that mechanism, and a client that ranks skills by use never counts it.
  Give the path only where a maintainer edits the skill.
- Keep `llms.txt` conditional. It indexes documentation for language models; it is not an instruction file.
- Report unknown loading behavior and unavailable evidence without blocking useful work for recognized
  capabilities.

For additions, apply two tests. The **cache test** asks whether the agent can recover the fact cheaply from
the repository or authoritative runtime help. A passage explaining a tool passes only if it would be false in
some other repository using that tool; otherwise name the tool and keep only what differs here. The **behavior
test** asks whether the instruction changes likely agent behavior. Retain a derivable fact only when it adds a
reason, constraint, ordering dependency, or failure mode that the source does not show.

Every root instruction file opens with what the repository is, its boundaries, and its **gotchas**: the traps an agent
hits during an ordinary edit with no signal at the time, such as a generated file or a file the build ignores. A short
**orientation** follows, even where its facts are derivable, because an agent without it spends its first steps
rediscovering them or guesses. The
orientation names the languages and the main tools, such as "Python 3.12, tests with pytest", with where versions are
pinned; the command for each repository-wide task, such as build, test everything, lint, format, and run, and the one to
run before calling work done; and one line per top-level area saying what it holds, linking that area's own `AGENTS.md`
where it has one. Text that applies to one area, such as how its tests are organised, how to run one test, its fixtures,
or its traps, stays in the root while the root fits its budget, about 200 lines. Once the root passes it, move the areas
with the most lines into their own `AGENTS.md`, largest first, until it fits. Even then, a must-follow rule stays at the
root as one line when an agent can break it from outside the area, or when breaking it is a security or data-loss
defect. A few lines about an area don't earn a file of their own. Write one line per fact, and leave the runner's full
recipe list in the runner and the file tree to the filesystem. The cache and behavior tests apply to everything beyond
the orientation.

A passage costs its size times how often it loads. A sentence in a root instruction file is paid by every
session; the same sentence in a document reached by a pointer is paid only when followed. Weigh every addition
and every cut by that product. An `@path` import moves text without saving any, because the imported file loads
with the file that imports it. Claude Code's documentation targets under 200 lines per instruction file, since
longer files reduce adherence, and the checker's default 2,000-word budget sits near that.

Those two tests judge a single addition. The **accretion test** judges the file: an edit that adds an
obligation must leave the instruction file no longer than it found it, or state what it relocated and where.
Every passage in a bloated instruction file passed the other two tests on the day it arrived, so neither one
can detect accumulation. A file that only grows becomes an incident log whose rules compete for attention with
narrative that no longer changes any decision. Satisfy it by relocating detail, never by cutting a qualifier
the reader must not get wrong and never by compressing clear guidance into cryptic density: the target is the
shortest wording that stays clear and complete, not the shortest wording.

## Completion

For an edit, inspect every changed path and its removed lines. Restore any convention, reason, or gotcha that
was not deliberately superseded. Verify referenced paths and commands, link targets, intended client coverage,
generated-content boundaries, and the absence of placeholders. Use a fresh or reload-capable session when live
loading verification is available; otherwise state the limitation.

Then run `python3 "<skill-dir>/scripts/check-agent-context.py" .` from the project root,
where `<skill-dir>` is this skill's folder. Resolve every failing finding, and review each advisory
warning. An `area` warning appears only when the root file is over its budget. It names each top-level directory the
root describes on three or more lines, largest first. Move the largest until the root fits, or state why those lines are
orientation. The warning counts lines that name a path, so treat it as a candidate: read those lines, and move only the
passages that apply to that area alone. Orientation lines and repository-wide rules that name a path stay. A `dated`
warning is a prompt, not a defect. Keep a date that records a decision (who decided what, and when), such as a
decision-ledger row or a rule's origin. Move a date that records a measurement or an incident to the evidence file. The
checker answers the accretion test with a measurement rather than an impression, and it catches the two failures an edit
cannot see from its own diff: an evidence link that no longer resolves, and an evidence file that nothing reaches. It
follows exactly one hop through the evidence directory's own index, and only when an instruction file routes to that
index, so deleting the route reports every file the index carried. Pass `--budget`, `--budget-for`, `--evidence-dir` and
`--exclude` when the repository's conventions differ from the defaults, and `--help` for the full contract. Report its
result rather than only that it ran.

**`--names` is what points the script at a ruleset whose files are not called `AGENTS.md` or `CLAUDE.md`**, so
pass it whenever the files under review carry their own names. Without it the run measures the default set and
reports it clean, which reads as a pass for files it never opened. Check the count it prints against the files
you meant to cover, and exclude any archived copies the names would also match.

A script the agent runs is weaker than a gate the repository runs. When the repository has a task runner,
pre-commit configuration, or continuous integration, propose wiring this check into it, so the next edit is
measured whether or not an agent loads this skill.

For an audit, report in the shape [references/audit.md](references/audit.md) sets, keeping mechanical
validity, loading and topology, content quality, whole-ruleset coherence, maintenance safety, and behavioral
evidence as separate judgments in its Scope. Do not collapse them into an aggregate score or letter grade.

Preserve `ATTRIBUTIONS.md` and `LICENSE.upstream` during every update.
