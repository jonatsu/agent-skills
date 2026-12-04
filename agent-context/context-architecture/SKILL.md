---
name: context-architecture
description: "Design, restructure, or audit a repository's documentation system for agents and maintainers: document layout, genres, routing, sharding, and walk-test measurement. Also checks whether docs, from one README to the whole tree, are still true: stale claims, duplicated or unowned facts, and plans whose status misleads. When a repository has no layout, proposes one that fits. Instruction-file internals route to agents-context-docs."
license: MIT
metadata:
  author: Joonas Onatsu
---

# Context Architecture

Build the smallest repository documentation system that lets a cold-started reader orient, act, and report
using only the files present. The reader is usually an agent and often a new maintainer, and both are served by
the same design. Documentation is a retrieval system competing for a finite attention budget, not a document
set: judge every choice by the expected cost of assembling sufficient, correct context for a task, plus the
maintenance cost of keeping that assembly correct as the repository changes.

## Scope and Ownership

This skill owns the system level: which documents exist, the genre each belongs to, how the always-loaded instruction
file (the `AGENTS.md` or `CLAUDE.md` an agent loads in every session) routes to them, when to shard, whether they still
tell the truth, and how the whole is measured. Instruction-file internals (writing and maintaining
`AGENTS.md`/`CLAUDE.md` content, scoped instructions, `llms.txt`) belong to `agents-context-docs`; invoke it as the
executor for those files. Extracting a repeated procedure into a skill belongs to `skill-forge`.

Repository facts are the authority for current behavior. Accepted requirements are the authority for intended
observable behavior within their scope. Verify each claim against its applicable authority or label it unverified. An
existing repository's established conventions outrank this skill's defaults.

## Choose the Branch

- **Design:** the repository has no established layout, or a new area needs one. Propose a layout fitted to what
  the repository already has: the documents, where each lives, what each holds, and why. Agree it with the user
  before creating anything. [references/default-layout.md](references/default-layout.md) holds the genre table,
  the placement rules, and one worked layout; apply that layout as written only when the user says to. Create each
  file or folder when its first content exists, then hand instruction-file creation to `agents-context-docs`. When
  the repository has no convention for a single new document, such as working notes, a how-to, or evidence, the
  same file says where it would go; propose that place the same way.
- **Restructure:** an existing context system misroutes, bloats, or mixes genres unmarked. Diagnose against the model
  below before moving anything; propose structural moves rather than silently applying them, and preserve
  stable anchors other documents cite.
- **Audit:** assess navigation efficiency and coverage without assuming edits are wanted. Run the checker (below), read
  [references/walk-test.md](references/walk-test.md) for the behavioral measurement, and delegate instruction-file
  internals to the `agents-context-docs` skill's audit branch. Coverage is a separate question from navigation, and the
  walk test cannot ask it: compare the decisions the repository visibly made (framework and dependency choices, data
  models, authentication strategies, anything expensive to reverse) against the records in its decisions genre, and
  report an unrecorded one as a gap. Report in the shape that [references/truth-audit.md](references/truth-audit.md)
  step 6 sets, tiering each finding by its cost to navigation or coverage. In a root file over its budget, the
  passages about its largest areas are a Should fix finding; their fix is the move into that area's `AGENTS.md`, as
  the truth audit describes.
  Record the measurements in a dated review (`docs/reviews/` or the repository's own home for reviews) where the
  repository keeps evidence or the user asks for one; otherwise the report carries them.
- **Truth audit:** check whether documents still tell the truth, from one README to the whole tree: stale
  claims, duplicated or unowned facts, copies of volatile facts, misleading status, and knowledge in the wrong
  home. Read [references/truth-audit.md](references/truth-audit.md) and follow its steps; it ends in a report
  whose findings the user selects from.

Read [references/writing-rules.md](references/writing-rules.md) before writing or reviewing any agent-facing
document in any branch.

## The Model

Five concerns, in order of leverage. Topology is deliberately last.

1. **Always-loaded file discipline.** The always-loaded file taxes every session of every agent. It carries only
   never-miss rules and the routing index; everything else is a pointer. Grow it from observed failures: every rule in
   it should trace to a failure it prevents. Apply the `agents-context-docs` skill's accretion test to keep it from
   becoming an incident log.

   **An always-loaded file over its budget is a routing defect until routing is proven clean.** Diagnose before
   trimming: trimming under budget pressure deletes meaning a word at a time, while moving one route block can free
   hundreds of words and make its contents more reachable. When a section does move, the never-miss obligation stays as
   one imperative line and its trigger, exceptions and rationale go to the hub: "archive before reporting done" stays,
   while its trigger details leave.

   Routing is the first lever but not always an available one: a ruleset loaded at user or machine scope has
   no hub to route to, because no second file loads in every session of every harness. There the register and
   the accretion test are the whole remedy: shorten by deleting what changes no decision, never by thinning a
   rule.

2. **Specific index entries and search findability.** Every index entry, document header, and skill description lets a
   reader decide to load or skip. Say what the document holds specifically enough to decide ("which gate proves what,
   and when to run each"), never as a bare topic ("verification"), and add the condition for reading it when the
   description alone leaves that open. Agents reach most documents by search or by links between documents, not
   straight from the always-loaded file, so every document must also be findable by the words its task uses: a subject
   name, and the task's identifiers in its first lines. Keep structural routes distinct from inline references so an
   incidental mention cannot masquerade as a usable path.

3. **Recognizable genres with declared authority.** Types describe content, not files. A document may hold several: a
   README is often a short design overview, a how-to, and an index at once. Keep each passage that is updated on a
   different schedule, or carries different authority, recognizable as such, under its own heading or in its own
   document, so a reader can tell what still holds and what governs. When where something belongs is unclear, propose a
   place and agree it with the user. Each genre declares its update semantics and its place in the override chain.
   Live code outranks descriptions of current behavior; accepted specifications govern intended observable behavior;
   the user's current instruction outranks stored guidance. The genre table and a worked default layout live in
   [references/default-layout.md](references/default-layout.md).

4. **Truth maintenance.** One owner per fact, and the owner is the file someone must touch when the fact
   changes; everywhere else carries a pointer. Generate what is derivable from code and never hand-edit the
   output; stamp non-obvious facts with what they were verified against, not just when; gate what enters
   (no secrets, no speculation, no unverified recall); schedule consolidation and pruning, not only appending.

5. **Lazy topology.** Hub-and-spoke. Put a destination directly in the always-loaded file only when the agent must
   choose it there; route related destinations through a read-when hub before direct entries crowd it. Shard a hub only
   when its own index no longer fits one comfortable read. Past four documents of one type, propose moving them into a
   folder named for the type. Graphs emerge from evidence; never design one up front.

## Cross-Agent Invariants

- Durable state lives in agent-neutral files in the repository. The always-loaded file is `AGENTS.md`, with `CLAUDE.md`
  as a symlink for clients and versions that read only that name.
- Client capabilities (skill auto-discovery, subagents, lifecycle hooks, proprietary memory, auto-compaction) are
  progressive enhancement. Every one of them gets a files-based fallback reachable from the always-loaded file. Put a
  skill's trigger in it only when it is a choice the agent makes from the always-loaded file; otherwise route it to a
  focused skill or workflow index whose own read-when entries expose the trigger without taxing unrelated sessions.
- Deterministic obligations belong to repository-run gates (pre-commit, CI, task runner), which fire whichever
  agent edits. Prose orients; gates enforce. When a rule must hold every time, propose the gate.

## Enforcement

Run `scripts/check-context-architecture.py <repository-root>` after any change and resolve every finding. It
measures the system level: documents no structural route reaches, routing entries without a trigger condition,
and line-number references that rot. The default structural route is a list item that links a document: every
Markdown document link in a list item routes, whether the item opens with the link and says what the document holds
or opens with the reader's task and ends on the link. Starting an item with `Read when`, `Symptom`, `Read before`, or
`If you` makes it trigger-keyed, and the checker then also requires its condition. An item may wrap onto indented
continuation lines in the same list paragraph. A trigger-keyed routing table or a standalone Markdown inclusion link
also routes. Links in prose paragraphs and incidental backticked paths do not establish reachability. See
[references/writing-rules.md](references/writing-rules.md) for the exact forms and table headers.
Pair it with the `agents-context-docs` skill's `check-agent-context.py` for the instruction-file level;
neither substitutes for the other. Propose wiring both into the repository's gates.

**Run both before calling a restructure done, because they can be made to disagree.** Moving an evidence index
off the always-loaded file satisfies this checker and, unless that file still routes to the index, orphans every
file that index carried by the other one. The handshake is the route: the always-loaded file names the index, the index
names the evidence. Losing either end is a finding in one checker and silence in the other.

One unreachable parent reports as many findings as it has children, so read a batch of unreachable files as one
broken route rather than as many problems, and check that the parent's own entries are structural, since a
route landing on an index whose links are prose stops there.

Scripts prove structure, not behavior. The behavioral acceptance gate is the walk test in
[references/walk-test.md](references/walk-test.md); a context system nobody has walked is unmeasured, and its
efficiency claims are hypotheses.

## Completion

- Every created or moved document keeps each passage of a differing genre recognizable, is reachable through structural
  routes rooted in the always-loaded file, and carries its subject's search terms in its name and first lines.
- The always-loaded file is no longer than the work found it, or the report states what was relocated and where.
- Both checkers pass, or every remaining finding is reported with a reason.
- A root file over its budget has moved its largest areas into their own `AGENTS.md` until it fits, or the report states
  why those lines are orientation. The `agents-context-docs` skill's `check-agent-context.py` reports them as `area`
  warnings where it is installed.
- Structural moves, deferred decisions, and unverified claims are reported explicitly.
- An audit's measurements sit in a dated review (`docs/reviews/` or the repository's own home for reviews) where the
  repository keeps evidence or the user asked for one, and otherwise in the report.
