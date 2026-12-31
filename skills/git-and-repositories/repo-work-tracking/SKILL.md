---
name: repo-work-tracking
description: "Keep a project's TODO, backlog, roadmap, changelog, and plan status: what each holds, where it lives, and how entries are added, closed, and pruned. Use whenever a follow-up, deferral, or idea should outlive the current task, whether the user asks or you find it yourself; to close, consolidate, or prune entries; or to decide where one belongs. Not for an open question of an active draft or plan, session memory, a visitor-facing CHANGELOG (changelog-writing), or a visitor-facing ROADMAP (repo-community-docs)."
license: MIT
metadata:
  author: Joonas Onatsu
---

# Repository Work Tracking

Work-tracking documents, or ledgers, record work rather than describe a subject: the TODO, backlog, roadmap,
changelog, and plan status. An item held only in a task list, the conversation, or agent memory is lost when the
session ends, so it goes into a ledger now. This skill decides what each ledger holds and where it lives, adds
entries, and closes and prunes them.

- Someone asks to note, park, or add something: follow "Add an Entry".
- You find a follow-up, deferral, or idea yourself: first propose its fix with its cost, and do it now when it fits the
  current task's scope. Record it only if it must outlive the current task. Keep an open
  question of an active draft or plan in that document. In read-only work, report it instead. Otherwise follow "Add an
  Entry", and commit at the work's next checkpoint rather than interrupting it.
- Someone asks to consolidate, prune, or close items, or your work closes one: follow "Close and Prune".
- A ledger must be created or placed: read "The Ledgers".

## The Ledgers

Keep the fewest ledgers the work needs, each in a durable, shared place, never in scratch space. In a repository
that place is a tracked file at the root, and elsewhere, such as in a wiki or a shared drive, it is a page beside
the work it tracks, with the same jobs and exits. The homes in the table are defaults: where a project keeps none of
these ledgers yet, propose the place and agree it with the user before creating the first one.

| Ledger | Holds | Lives | An entry leaves when |
| -- | -- | -- | -- |
| TODO | Open work needed soon. Each entry stands alone: what, why, what is known, and what closes it | `TODO.md` at the root | It is done, handled elsewhere, or stale. What a later reader needs moves to its durable home first |
| Backlog | Wanted work nothing depends on yet | A section of `TODO.md`, then `BACKLOG.md` at the root once deferrals crowd the TODO | As for TODO |
| Roadmap | Goals and direction a user can see, never tasks | `ROADMAP.md` at the root, only with outside users or a committed direction | It ships, and the changelog records it |
| Changelog | Changes that reach users or the main branch, newest first | `CHANGELOG.md` at the root, only when the project has releases or consumers, or commit messages stop carrying history | Never |
| Plan status | Where a plan stands and its next move | A short banner at the top of the plan | The plan is archived |

Group a TODO's entries by whether they can start: those free to proceed, in the order they are taken up, and those
waiting on something else, such as an outside input, another repository or another fix, each opening with what it
waits on. Name each entry by its title, never by a number.

When the project keeps open work in an issue tracker, the tracker replaces the TODO and backlog, and a document
cites "issue #N". A file ledger then holds only what the tracker cannot, such as the maintainer's private review
items.

A ledger never keeps closed decisions. A decision closed on evidence moves into the document it shapes, with its
rejected alternatives. A decision no document owns, such as a declined third-party source, goes to the project's
declined or decided list where one exists, never to the TODO.

When multi-session work has no working notes, a short checkpoint at the top of the TODO says where the work
stands and what comes next. `changelog-writing` owns the format of a CHANGELOG, and `repo-community-docs`
that of a ROADMAP written for visitors.

## Add an Entry

Recording takes a minute, so it preempts the current work: an item left for the next natural break is lost when
the break never comes. The request is the text after the invocation, the user's words asking to note something
for later, or the item you found yourself. It may hold several items; split them and route each on its own.

### 1. Read the Destination Override

An item may start with a prefix naming its destination:

- a type: `todo:`, `bug:`, `backlog:`, `roadmap:`, or `idea:`; or
- a ledger path, such as `skills/TODO.md:`.

A prefix settles the destination, so skip step 2 for that item. When the named ledger does not exist, say so and
ask where it goes, since the user chose a place that is not there.

### 2. Classify the Item

Without a prefix, infer the type from the user's wording and the item itself:

- **TODO:** open work needed soon, such as a bug, a dated recheck, or work the user asked for.
- **Backlog:** wanted work that nothing depends on yet, with reasoning worth keeping.
- **Roadmap:** planned direction or a milestone for a product or stack.
- **Plan follow-up:** a step, open question, or deviation that belongs to an active plan or design document.
  The plan owns it, so it goes there rather than into a general ledger.
- **Idea or source to evaluate:** a tool, repository, or article to assess later.

Decide without asking. A question interrupts the work this branch exists to protect, and the confirmation in step
6 lets the user move a misplaced item with one reply.

### 3. Find the Ledger

Read the project's always-loaded instruction file, the `AGENTS.md` or `CLAUDE.md` an agent loads in every session,
and the header of each candidate ledger. A ledger's header usually states what
belongs in it, and that rule outranks the type list above.

Choose the most specific ledger in scope: a subtree's own `TODO.md` or roadmap beats the root one for work inside
that subtree. An idea to evaluate goes to a ledger's candidate list when one exists, and otherwise to the backlog.

When the project has no ledger for the type, propose the TODO or backlog as "The Ledgers" says. Show the entry and
the file's short header, which states what belongs there and that an entry leaves once it is done, handled
elsewhere, or stale. Create the file once the user agrees. A roadmap item in a project without a roadmap goes to the
backlog, and the confirmation says so.

### 4. Check for a Duplicate

Search the chosen ledger, and its neighbours, for an entry on the same subject. When one exists, add the new
information to it rather than writing a second entry, following step 5, and say that you updated it.

When that entry is already done, handled elsewhere, or stale, it leaves the ledger instead. Move anything a later
reader needs to its durable home, delete the entry, and say so in the confirmation. When the new item is still open
work that no other ledger or tracker holds, write it as a new entry in step 5; otherwise add its details to the
record that holds it. A closed decision follows the rule in "The Ledgers".

### 5. Write the Entry

Match the format of the entries already in the ledger: its heading level, bullet or checkbox style, bold lead, and
section. Put the entry in the section it belongs to, near related entries.

Write for a reader who was not in this session. The entry holds:

- what the work is, in one clear lead sentence;
- why it matters, or what goes wrong without it;
- what is already known: findings, decisions made, paths ruled out;
- what closes it: the result that marks the work done;
- every link, path, URL, command, and error text the user gave or the session established, verbatim, with secrets
  left out; and
- the date, from a time source rather than memory, and the condition for picking it up again when one exists.

Take every detail from the user or the session. Where something the reader will need is unknown, write that it is
unknown; a plausible guess in a ledger reads later as a fact.

Keep the entry proportionate: one or two sentences for a simple item, a short paragraph or two for one that
carries context.

An entry holds only what is still open. When a step finishes, delete its text from the entry, and keep only the
findings the open work still needs. Record the step's proof in its commit message, or, where there is no commit,
in the change note of the page it changes. Record any lasting fact in the document it changes.

### 6. Commit and Confirm

Commit each entry on its own, naming only the ledger file in the commit's pathspec, so it never mixes with work in
progress, and in the repository's commit convention. When the ledger file already has changes that are not yours,
leave the entry uncommitted and say so instead. Push only when the user authorizes it. When the project keeps open
work in an issue tracker, draft the issue instead of a file entry, and ask before creating it, because creating it
publishes the item. Outside a repository, save the page and give its location.

Then confirm in one line per item: what was recorded, the ledger and section, and the commit. Resume the
interrupted work in the same turn.

## Close and Prune

1. Read the whole ledger. Check each entry against current state: the Git history for the files and subject it
   names, the code, and the tracker. An entry is done, handled elsewhere, or stale only when that evidence shows
   it.
2. Before deleting a closing entry, move what a later reader needs to its durable home: the document the work
   changed, the commit message, or the changelog. Keep no list of done items in the ledger.
3. Merge duplicates into one entry that carries the facts of both.
4. Keep the ledger's order and format.
5. When your own work closes an item, delete its entry in the same commit as the work. Commit a pruning pass on its
   own, naming what closed and where its content went.
6. Report each closed entry with its evidence and where its content went, each merge, and each entry you could not
   settle, with the check that would settle it. Leave unsettled entries in place.
