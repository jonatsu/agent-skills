# A Worked Default Layout

One complete documentation layout, worked through for a repository that wants a full `docs/` tree. Use it when the user
says to; otherwise propose a layout fitted to the repository, as `SKILL.md`'s Design branch describes. An existing
repository's conventions always win, and each file or folder is created when its first content exists. The always-loaded
instruction file is the `AGENTS.md` or `CLAUDE.md` an agent loads in every session.

## Contents

- The good-enough starting point
- What a subtree earns, and when
- Genre table
- Where a new document goes
- The always-loaded file contract
- Lazy growth order
- Lifecycle duties

```text
AGENTS.md                  # the always-loaded file: rules + routing index; CLAUDE.md symlinks to it, or the reverse
README.md                  # humans: purpose first, and the project goals until they outgrow a section
TODO.md                    # open-work ledger, created once the user agrees; `work-tracking-docs` owns what it holds
BACKLOG.md                 # wanted work nothing depends on yet, once it outgrows a TODO.md section
docs/
  README.md                # the hub, once the always-loaded file would route to several documents here
  <subject>.md             # explanation: how it works now
  <interface>-reference.md # reference: lookup material, or generated from its source
  <task>.md                # how-to or runbook, named with a verb: managing secrets, releasing, using a tool
  <name>-spec.md           # specification: accepted intended behavior
  <work>-notes.md          # working notes
  research/YYYY-MM-DD-<subject>.md # research: what sources say about a question; dated, frozen once written
  reviews/YYYY-MM-DD-<subject>.md  # reviews: an assessment of something in this repository; dated, frozen
  findings.md              # gotchas and recovery, with a symptom index at the top
  drafts/<name>-draft.md   # drafts of any type, until each becomes the document it drafts
  design/<name>.md         # designs: living, updated as the built system changes
  plans/<name>.md          # implementation plans
  plans/archive/           # finished or abandoned plans, kept for their rejected alternatives
  decisions/NNNN-<slug>.md # decision records, only past the gate
<tool>/README.md           # usage of a tool the repository ships, kept beside the tool
<subtree>/AGENTS.md        # that subtree's own instructions; CLAUDE.md symlinks to it. Keeps them out of the root
<subtree>/README.md        # a subtree index, only when a reader must choose between its files
```

Once a flat type has more than four documents, propose moving it into a folder named for the type, its files keeping
their names: `explanation/`, `reference/`, `how-to/`, `tutorials/`, `specs/`, and `working-notes/`, where a
note may add a date, `<work>-YYYY-MM-DD-notes.md`. `findings.md` becomes `findings/` with an index once it passes 2,000
words. A specification with children takes `specs/<name>/index.md`.

`TODO.md` and `BACKLOG.md` are root ledgers: self-justifying by name and exempt from routing, which is why they are
named here rather than left to improvisation. A ledger under a different name needs a route from the always-loaded file.

## The Good-Enough Starting Point

For a repository with nothing, a few files beat many. Everything else arrives through the growth order below.

```text
AGENTS.md              # the always-loaded file: identity, never-miss rules, routing, commands; CLAUDE.md symlinks to it
README.md              # humans
```

`docs/` appears with its first document.

Two rules keep it working, and both are cheap now and expensive later:

- **A folder's index is created in the same change as the folder.** An index retrofitted once the always-loaded file
  is already over budget gets written to fit a word count rather than to route.
- **Until the hub exists, the always-loaded file routes to each document under `docs/` directly; once it exists, it
  routes to `docs/README.md` and to nothing beneath it**, except symptoms an agent meets while
  already in trouble and that belong to no subtree. Those keep a direct route from the always-loaded file; see
  `agents-context-docs` for that split.

## What a Subtree Earns, and When

Progressive disclosure works downward as well as outward. A subtree file is not decoration, and each kind
answers a different question:

| Give it | When |
| -- | -- |
| `AGENTS.md`, with a `CLAUDE.md` symlink beside it | the subtree has instructions that matter only to work inside it: its own commands, conventions, generated files, or traps, or a rule an agent can break from outside it, whose one line stays at the root. Once the root file passes its budget, about 200 lines, move that text out of it, largest area first; a rule that holds everywhere stays at the root |
| `README.md` | a reader arriving there must choose between its files and the filenames do not settle it, or a tool or component there has its own users: its usage lives beside it |
| Both | a subsystem with its own gates and its own findings: it indexes its own evidence and stops taxing the always-loaded file |

The scoped `AGENTS.md` is the normal way to keep the always-loaded file small, because it is a routing root, an evidence
index, and most clients load it by location. Codex and Pi never load a file below the working directory, so the
always-loaded file links every nested file with a plain list item. Claude Code and OpenCode load a nested file once the
agent reads a file in its subtree, and Oh My Pi lists nested files in its prompt. A finding owned by a subtree should
never reach the always-loaded file at all.

## Genre Table

Each genre declares its update semantics and authority. A document may hold several genres. Keep each passage whose
schedule or authority differs recognizable under its own heading, and split it out only when it outgrows its host,
serves a different reader, or changes on its own schedule.

| Genre | Update semantics | Authority | Dies when |
| -- | -- | -- | -- |
| Always-loaded file (`AGENTS.md`) | Grown from observed failures; accretion-tested | Binding rules + routing only | Never; it shrinks instead |
| Project goals | Changed only by the owner's decision | Binding on purpose and scope for all other genres | Never while the project lives; revised in place |
| Explanation | Resyncs to code; wrong the moment code moves without it | Describes; live code outranks it | Subject removed → delete; Git keeps it |
| Reference | Regenerated or resynced with the interface it lists | Describes the contract; the interface's source outranks it | Interface removed → delete |
| How-to | Updated in place whenever the procedure changes | Describes a current procedure; live tooling outranks | Task stops recurring → delete; Git keeps it |
| Specification | Proposed until accepted; revisions expose affected downstream artifacts | Accepted intended observable behavior within scope | Behavior retires or a successor replaces it → delete; Git keeps it |
| Decision record | Edited in place for corrections and refinements; a reversal gets a new record that supersedes it | Records why; never blocks a new decision | Never; a reversed one keeps its body, marked superseded |
| Tutorial | Updated when what it teaches changes | Teaches; the product outranks it | Audience or product gone → delete |
| Draft | Living while its direction takes shape; explicitly incomplete | Proposal only; binds nothing | It becomes its type → moved to that type's home; abandoned → delete |
| Design | Living: updated in place as the built system changes | Intended structure; built code outranks it on current behavior | System retired → delete; Git keeps it |
| Implementation plan | Living while unbuilt; diverges from reality after | Proposal only; built code outranks it | Work completes or is abandoned → `plans/archive/` |
| Working notes | Continuously, by the lane that owns it; states its own status up top | Session state; advisory to other lanes | Lane closes → delete, after promoting what lasts |
| Evidence | Each dated file frozen once written; a subject's files gather while its question is open | Evidence behind a decision; later evidence supersedes; never binding | Its decision settles and nothing cites it → move its lasting facts to their owner, then delete; Git keeps it |
| Findings | Entries added on discovery, pruned when fixed upstream or disproven | Advisory; verify against current state before acting | Per-entry, at consolidation |
| Scoped `AGENTS.md` | As the subtree's conventions change | Binding within its subtree; narrower wins | Subtree converges with root |

The user's current instruction outranks stored guidance. For descriptive claims, the repository is right when
documentation disagrees with it. An accepted specification instead governs intended observable behavior within its
scope; disagreement with current code is a gap to reconcile, not automatic evidence that the requirement is stale.

## Where a New Document Goes

Place a document by the question it answers. Each entry below says when a document belongs there, where it goes by
default, and how to write it; a folder's own `README.md` indexes what it holds.

- **Project goals: what is this project for, and what will it not do?** Its purpose, success signal, scope, and
  who decides a change, in one owning place: a README section, or a file of its own when the user asks or the goals
  outgrow a section. The always-loaded file points to it and states who decides; the README opens with the purpose.
- **Explanation, `docs/<subject>.md`: how does this work now?** A description of a component, interface, or data
  model that a reader needs to understand before changing it. One subject per file, named for the subject. Record
  what each non-obvious fact was verified against, and update the file in the same change as the code it describes.
- **Reference, `docs/<interface>-reference.md`: what exactly are the options, fields, or commands?** Lookup
  material for one interface, generated from its source where the project can. `writing-documentation`'s interface
  reference says what each item holds.
- **How-to, `docs/<task>.md`: what are the steps to do this again?** The commands for a task that recurs, such as
  deploying, rotating a secret, restoring a backup, or releasing. Write numbered steps, each with its command and the
  check that shows it worked, and link the explanation or decision that says why. Update it in place when the
  procedure changes. Write it when a procedure first works and someone other than its writer will repeat it. A
  procedure only its writer will repeat belongs in the working notes of the work that ran it. Usage of a tool the
  repository ships lives beside the tool in its `README.md`, and the hub links to it.
- **Specification, `docs/<name>-spec.md`: what must the system do?** Accepted intended behavior, with its status
  (proposed or accepted) at the top. A large specification with children takes `specs/<name>/index.md`.
- **Draft, `docs/drafts/<name>-draft.md`: what are we shaping before it is settled?** An explicitly incomplete
  specification, design, plan, or other document, saved so the work outlives the session. When it becomes the
  document it drafts, move it to that type's home under that type's name, and update every link to it. Delete an
  abandoned draft; Git keeps it.
- **Design, `docs/design/<name>.md`: how is this built, and why this way?** A design for a system or a change,
  updated in place as the built system changes, with its decisions inside it.
- **Implementation plan, `docs/plans/<name>.md`: how will we build this?** The steps for work not yet fully built,
  with its status at the top. Moving it to `plans/archive/` is the last step of finishing or abandoning the work.
  The archive keeps its rejected alternatives, which stop old ideas from being re-proposed.
- **Decision record, `docs/decisions/NNNN-<slug>.md`: what did we choose, and why?** By default a decision lives in
  the document it shapes, with its rejected alternatives. A separate record goes here only when the repository
  already keeps a series, the user asks for one, or the decision spans several documents and none of them owns it.
  In a repository with no design document, the README or the document closest to the decision holds it. Use
  zero-padded sequential files such as `0007-store-reports-in-object-storage.md`. Edit the body in place for
  corrections and refinements; a reversal gets a new record that supersedes it, and the old body stays as written.
- **Working notes, `docs/<work>-notes.md`: where does this work stand right now?** The live state of work that spans
  sessions, agents, or lanes: progress, decisions taken along the way, what was tried, open questions, and the next
  step. Create the file when the work starts, not when it ends, named for the work, with a status line at the top:
  active, paused, or done, and the date last updated. List each active file in the hub, and link it from the plan it
  executes. Update it at every boundary: a slice landing, a pause, a handoff. When the work closes, promote what
  lasts to findings, decisions, or explanations, then delete the file; Git keeps it. Working notes are committed;
  throwaway scratch output that may vanish belongs in the repository's untracked scratch space instead.
- **Research, `docs/research/YYYY-MM-DD-<subject>.md`: what do sources say about a question?** A dated record of
  research toward a question, such as a source comparison, a survey, or notes on third-party material.
- **Review, `docs/reviews/YYYY-MM-DD-<subject>.md`: how does something in this repository measure up, on one day?** A
  dated assessment of something that exists here, such as a code, test-suite, design, or documentation review, a test
  run, or a measurement. A review stays a review when it cites sources: it goes in `reviews/`, never in `research/`.
  Research and reviews are both evidence. Write one only for a proper evaluation, review, or research that answers a
  decision question, such as whether a tool could replace one in use and what switching would gain, and only where the
  repository keeps evidence or the user asks for one. A quick check of one tool or source gets one line in the
  repository's declined-sources list instead, with its URL, version or commit, read date, and reason, so nobody proposes
  it again; create that list in `research/README.md` with the first entry. Evidence that is cheap to rerun goes in the
  document that uses it, with its command. A record stays while a kept document cites it or a pending decision needs it;
  once the decision settles, move its lasting facts to their owner and delete it. Never rewrite one to match a newer
  observation; write a new one. A subject that gathers several files while its question is open gets its own folder,
  `research/<subject>/` or `reviews/<subject>/`, with a `README.md` stating the question, its status, and an index. Hold
  summaries and short quoted excerpts with citations, never vendored copies of third-party sources.
- **Findings, `docs/findings.md`: what goes wrong, and how is it recovered?** One entry per non-obvious failure mode,
  gotcha, or recovery procedure, under a symptom index at the top. It becomes `findings/`, one file per entry, once
  it passes 2,000 words. Prune an entry once it is fixed upstream or disproven.
- **Retiring a document:** by default, delete it once it leaves live use, and let version control keep the history. A
  retired file left in the tree is dead text that agents still read and trust. Archive it instead when its retired text
  still guides decisions, judged per kind of document. Finished and abandoned plans are one such kind, kept in
  `plans/archive/` for their rejected alternatives. Keep an archived kind in an `archive/` directory beside its live
  files. Where the documents are not under version control, deleting loses them, so archive what a later reader may
  need.

## The Always-Loaded File Contract

`AGENTS.md` carries, in order: an identity paragraph (what this repository is, three to five lines), the hard
rules (each traceable to a failure it prevents), the routing index, the commands block, and an update-triggers
table (when X changes, touch Y; freshness is part of done-ness). Use one list item per route, opening with the
document link:

```markdown
- [<document>](<path>.md): <what it holds>.
```

Where a description does not show when to read the document, a trigger-keyed item such as
`- Read when <condition>: [<document>](<path>.md)` routes too. Routing tables remain supported when a compact matrix
earns coupled formatting, but their exact headers are a compatibility contract rather than the default.
[Writing rules](writing-rules.md) defines every form.

Every living document the system wants found has a structural route from this index. Give a destination a direct entry
only when the reader of the always-loaded file must choose it there; route a related group through one focused index
when separate entries would tax unrelated sessions. The trigger is a condition, not a topic.

Once working notes exist, the always-loaded file carries them as a hard rule, not only a route: "Keep the state of
multi-step work in working notes, `docs/<work>-notes.md`, or under `docs/working-notes/` once that folder exists, listed
in the hub." An agent writes working state without first asking where it belongs, so a route it never follows leaves
notes scattered where no later session, or person, can find them.

## Lazy Growth Order

A small repository is complete with the always-loaded file alone. Add, in each case on first need:

01. Explanation: when a how-it-works nuance outgrows a line in the always-loaded file.
02. How-to: when a recurring task's commands outgrow the commands block of the always-loaded file, or a shipped tool
    needs usage beyond its `--help`.
03. Specification: when accepted intended behavior needs a durable contract across design or implementation work.
04. Findings: on the first non-obvious gotcha worth keeping, as `findings.md` with its symptom index, routed in the
    same change, because an unindexed finding is unreachable at need. This is the specific case of the general rule:
    **every folder added here gets its index in the same change.**
05. Design, then implementation plan, then decision record: each on first need, the record only where its entry
    above allows one.
06. Working notes: when multi-session or multi-lane work needs durable state; add the rule from the always-loaded file
    contract in the same change.
07. Evidence: on the first record its entry above allows, such as a walk test kept for later comparison.
08. Reference: when an interface's lookup material outgrows its `--help` or source comments.
09. An architecture map: only when "how does this fit together" questions outgrow the identity paragraph of the
    always-loaded file. Give it a section index that links each section by its heading, so a citation names the section
    rather than a number.
10. Scoped `AGENTS.md` files: when a subtree's instructions matter only to work inside it and the always-loaded file
    passes its budget, about 200 lines. Move that text out of the always-loaded file in the same change, and link the
    new file from it.

Conditional additions that are never part of the default: a changelog (add when change history stops being recoverable
from commit messages alone), repository-local skills (route through `skill-forge`; add a routing entry in the
always-loaded file for each), and generated documents (each needs a named generator, a regenerate command in the
commands block of the always-loaded file, and a never-hand-edit marker in its header).

## Lifecycle Duties

Every durable tier needs all four stages, not just the first:

- **Capture gate:** entries are verified or labelled unverified; no secrets, no speculation, no bare
  imperatives (see [writing-rules.md](writing-rules.md)).
- **Stamp:** non-obvious facts record what they were verified against (a revision, a schema, a run) because
  that, not the write date, decides staleness.
- **Consolidation:** on a schedule or at natural breaks, deduplicate, resolve conflicts by recency of
  verification, and merge session-scoped notes into durable tiers or drop them.
- **Forgetting:** prune entries that are fixed upstream, disproven, or superseded. An append-only store
  degrades the system it serves; removal is maintenance, not loss: git history keeps the body.
