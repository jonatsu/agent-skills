---
name: documentation-architecture
description: "Design, restructure, or audit how a project's documentation is organized for people and agents: which documents exist, where each one lives, how readers reach it from a README, docs site, or AGENTS.md, and who owns each fact. Use when deciding where a new document goes or what to call it, proposing a docs layout, fixing docs that agents route to wrongly, or checking whether docs are still true: stale claims, duplicated facts, and plans whose status misleads. Not for writing one document (documentation-writing), auditing how people find and use an existing docs set (docs-structure-audit), or the content of AGENTS.md or CLAUDE.md (agent-context-files)."
license: MIT
metadata:
  author: Joonas Onatsu
---

# Documentation Architecture

Build the smallest repository documentation system that lets a cold-started reader orient, act, and report
using only the files present. The reader may be a person arriving at a README, docs landing page, or site
navigation, or an agent loading the always-loaded instruction file; one design serves both. Documentation is a
retrieval system competing for a finite attention budget, not a document set: judge every choice by the expected
cost of assembling sufficient, correct context for a task, plus the maintenance cost of keeping that assembly correct
as the repository changes.

## Scope and Ownership

This skill owns how a project's documentation is organized: which documents exist, the genre each belongs to, where
each lives, how people reach it from a README, docs landing page, or site navigation, how agents reach it from the
always-loaded instruction file (the `AGENTS.md` or `CLAUDE.md` an agent loads in every session), when to shard, whether
the documents still tell the truth, and how the whole is measured. Writing one document belongs to
`documentation-writing`, and auditing how people find and use an existing docs set belongs to
`docs-structure-audit`. Instruction-file internals (writing and maintaining
`AGENTS.md`/`CLAUDE.md` content, scoped instructions, `llms.txt`) belong to `agent-context-files`; invoke it as the
executor for those files. Extracting a repeated procedure into a skill belongs to `skill-writing`.

Repository facts are the authority for current behavior. Accepted requirements are the authority for intended
observable behavior within their scope. Verify each claim against its applicable authority or label it unverified. An
existing repository's established conventions outrank this skill's defaults.

## Choose the Branch

- **Design:** when a repository or area needs a layout, identify the readers by the tasks and decisions that bring them.
  Trace their existing routes through indexes, nearby docs, or component directories. Use those routes as evidence of
  placement conventions. Propose the smallest layout that gives each task an owning page and a route to it. Agree on
  that layout with the user. For examples after checking the project, see [Worked layout](references/default-layout.md).
  Use the full example when the user chooses it. Create files and folders as material needs a home, and hand off
  instruction-file creation to `agent-context-files`.
- **Place one document:** a new document needs a home and a name. Follow "Place One Document" below.
- **Restructure:** an existing docs set misroutes, bloats, or mixes genres unmarked. Diagnose against the model
  below before moving anything; propose structural moves rather than silently applying them, and preserve
  stable anchors other documents cite. Carry out agreed moves as "Improve an Existing Set in Place" describes.
- **Audit:** assess how agents route through the docs and what the decision records cover, without assuming edits are
  wanted. How people find and use the docs is `docs-structure-audit`'s audit. Run the checker (below), read
  [references/walk-test.md](references/walk-test.md) for the behavioral measurement, and delegate instruction-file
  internals to the `agent-context-files` skill's audit branch. Coverage is a separate question from navigation, and the
  walk test cannot ask it: compare the decisions the repository visibly made (framework and dependency choices, data
  models, authentication strategies, anything expensive to reverse) against the records in its decisions genre, and
  report an unrecorded one as a gap. Report in the shape that [references/truth-audit.md](references/truth-audit.md)
  step 6 sets, tiering each finding by its cost to navigation or coverage. In a root file over its budget, the passages
  about its largest areas are a Should fix finding; their fix is the move into that area's `AGENTS.md`, as the truth
  audit describes. Record the measurements in a dated review (in `<reviews-folder>`, the repository's own home for
  reviews, `docs/reviews/` when it has none) where the repository keeps evidence or the user asks for one; otherwise the
  report carries them.
- **Truth audit:** check whether documents still tell the truth, from one README to the whole tree: stale
  claims, duplicated or unowned facts, copies of volatile facts, misleading status, and knowledge in the wrong
  home. Read [references/truth-audit.md](references/truth-audit.md) and follow its steps; it ends in a report
  whose findings the user selects from.

Read [references/writing-rules.md](references/writing-rules.md) before writing or reviewing any agent-facing
document in any branch.

## Place One Document

Put the document where its intended reader would look for the answer it owns.

1. **Find the existing home.** Follow the reader's route from a README, docs index, site navigation, or component guide.
   Check nearby documents and what they link to. A consistent route is evidence of a convention even when unwritten.
   Extend the page that already owns the answer when it can keep the task together.
2. **Place it by scope.** Follow an explicit destination or an established convention. Place project-wide guidance
   where the whole audience can reach it. Place component, platform, or workflow guidance with that concern.
   Use a common collection for designs or decisions when readers already look there.
3. **Name what readers came for.** Name procedures for the action, overviews for the subject, and designs for the
   system or change. Keep the project's naming conventions. Link to the owning page from other relevant entry points.
4. **Create structure when it helps readers choose.** Group related documents by concern, type, or both when the route
   is clear and consistent. If no convention fits and a new layout is needed, propose the smallest layout that serves
   the tasks and agree it with the user. See the [worked layout](references/default-layout.md) for an example at that
   point. Apply its complete layout when the user explicitly chooses it. Create each folder when it has material to
   hold.

Examples of how scope affects placement:

- Link the authoritative development setup guide from the contributor entry point. Keep prerequisites, commands,
  verification, and recovery for that task together.
- Put instructions for running a debug image on a specific platform with that platform's guidance, or where the
  project collects debugging procedures.
- Put a design for a proposed change with its subsystem or in the project's design collection. Link to it from the
  architecture overview when it helps readers follow a change.
- Put a high-level architecture overview where readers arrive to understand the whole system. Keep its diagrams
  with the explanation, and link to subsystem documents for detail.

Walk from the intended entry point to the answer before calling the placement done. Check for misleading labels,
competing copies, and required steps scattered across pages.

### The Docs Landing Page

A docs landing page, such as `docs/README.md`, `docs/index.md`, or a docs site's home, is the docs set's front door.
It names the readers the set serves and routes each reader's task to the page that owns it, in the order readers
arrive: first use, then common tasks, then reference and design. It holds routes, not procedures or facts, so it
cannot go stale ahead of the pages it links. The README links to it in one line. Walk each reader's first task from
the landing page before calling it done.

## Improve an Existing Set in Place

Restructure one reader path at a time. Trace where readers look and fix the first placement or navigation problem
that matters to the task. Keep material together when readers need it together.

Land a file move as its own commit before rewriting any moved file. Move with a tool that keeps history, such as
`git mv`, then search for links and backticked paths to the old location. A split, merge, deduplication, or prose
pass loses and changes facts silently. Snapshot the input first. After the pass, check the result against the
snapshot for dropped facts and against the governing source for changed facts. Confirm each finding against the
source before applying it. A move or merge that should preserve content is proven by comparing the words before
and after.

When you move a topic out of a document, search the result for that topic's own terms. The move is done when
they appear only where the document mentions the topic on purpose. A check that nothing was lost cannot show
this.

A docs set serves the project's newcomers and maintainers: a newcomer gets from a clean checkout to first use, a
maintainer finds what a change needs, and every claim matches the current version. `project-quality-review` walks those
scenarios across the whole project.

## The Model

Five concerns, in order of leverage. Topology is deliberately last.

1. **Always-loaded file discipline.** The always-loaded file taxes every session of every agent. It carries only
   never-miss rules and the routing index; everything else is a pointer. Grow it from observed failures: every rule in
   it should trace to a failure it prevents. Apply the `agent-context-files` skill's accretion test to keep it from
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

5. **Lazy topology.** Put a destination directly in the always-loaded file when the agent must choose it there.
   Give related destinations a focused index when it helps readers choose. Group by concern, document type, or a
   consistent mix when the route improves. Check the proposed route from a reader's entry point before moving pages.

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

After any change, run `python3 "<skill-dir>/scripts/check-documentation-architecture.py" .` from the project root.
Use `<skill-dir>` for this skill's folder. Resolve every finding. It
measures the system level: documents no structural route reaches, routing entries without a trigger condition,
and line-number references that rot. The default structural route is a list item that links a document: every
Markdown document link in a list item routes, whether the item opens with the link and says what the document holds
or opens with the reader's task and ends on the link. Starting an item with `Read when`, `Symptom`, `Read before`, or
`If you` makes it trigger-keyed, and the checker then also requires its condition. An item may wrap onto indented
continuation lines in the same list paragraph. A trigger-keyed routing table or a standalone Markdown inclusion link
also routes. Links in prose paragraphs and incidental backticked paths do not establish reachability. See
[references/writing-rules.md](references/writing-rules.md) for the exact forms and table headers.
For the instruction-file level, load `agent-context-files` and follow its bundled check instructions.
Neither substitutes for the other. Propose wiring both into the repository's gates.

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
  why those lines are orientation. The `agent-context-files` skill's `check-agent-context.py` reports them as `area`
  warnings where it is installed.
- Structural moves, deferred decisions, and unverified claims are reported explicitly.
- An audit's measurements sit in a dated review (in `<reviews-folder>`) where the
  repository keeps evidence or the user asked for one, and otherwise in the report.
