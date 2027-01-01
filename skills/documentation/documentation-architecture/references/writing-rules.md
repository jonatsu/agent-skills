# Writing Rules for Agent-Facing Documents

How to write any document in the context system so a cold-started agent can use it. Most rules here are
mechanically checkable; the checker enforces the subset it can, and an audit applies the rest by reading.

## Write for the Cold-Start Reader

The test for every sentence: does it work for an agent with zero session history? No debugging narratives, no
"as discussed", no state-as-it-was. State the configuration or fact as it stands; provenance belongs to the
changelog and git history. If understanding requires knowing what some earlier session did, the document has
leaked session state and fails the test.

## Plain Language, and Detail Sized to Consequence

Write in plain language as ISO 24495-1:2023 defines it: wording, structure, and design so clear that the
intended readers can easily find what they need, understand what they find, and use that information. An agent
reads like a person in this respect, and the document must work for whichever agent or model loads it next, not
only for the one that wrote it.

Use ordinary words and precise terms, and prefer the specific noun to the general one. Give each concept one term, and
define a project term or abbreviation where it first appears, because the next agent does not share the writer's
vocabulary. Write complete sentences that keep their articles, subjects, and verbs: shorthand saves tokens and costs
the next reader the meaning. Give each instruction its own imperative sentence, with any condition before its command.
About 20 words for an instruction and 25 for an explanation is a guide, adapted from ASD-STE100, and not a limit; the
test is whether a cold-started agent acts correctly. State how sentences relate, such as cause, condition, or
exception, in words.

Cut filler, repetition, hedging, and praise for the project or its tools: a document that admires its subject
spends the reader's attention proving nothing. Every sentence carries a fact, a constraint, a consequence, or an
action.

Length is not the target: the cost of being wrong is. These documents are read deliberately, by someone who followed a
route to get here, so they owe more detail than the always-loaded instruction file (the `AGENTS.md` or `CLAUDE.md` an
agent loads in every session) does: the reader came for exactly what that file could not afford to carry, and arriving
at a summary of it is a wasted trip. Write what the reader must not get wrong in as much detail as getting it wrong
would cost, and leave out what would merely be nice to know. Shorten by deleting a passage that changes nobody's
decision, never by thinning a qualifier inside one that does.

## Index Entries Let a Reader Load or Skip

Every routing entry, document header, and skill description lets its reader decide whether to load the document
now. "Verification gates" fails; "which gate proves what, and when to run each" routes. A description of what the
document holds is enough when the task makes the reason to read it plain; add the trigger condition, as in "read
before gating a change", when it does not. Front-load the discriminating words. Cover each distinct trigger once; add an
exclusion only when it prevents likely misrouting. One owner per trigger across the whole system: when two
descriptions claim the same phrase, move the trigger to the document that carries the full treatment and cut
it from the other.

## Separate Structural Routes From References

A list item that links a document is the default structural route. Every Markdown document link in a list item
routes, so write each entry the way its reader looks for it: lead with the link and say what the document holds, or
lead with the task and end on the link. Group the items under headings that name the tasks they serve.

```markdown
- [<document>](<path>.md): <what it holds>.
- <the reader's task> with [<document>](<path>.md).
```

A trigger-keyed list item suits an entry whose description does not show when to read it, and the checker reports
one whose condition is empty. Start its first line with one of the phrases below, and put the Markdown link
immediately after the colon separating the condition from the destination. Any list item's text may wrap onto
indented continuation lines within the same list paragraph. Indent continuations to the list item's content
column; Markdown hard-break backslashes are accepted.
A blank line, a new Markdown block, or an unindented line ends the route.
Use one of these exhaustive leading phrases:

```markdown
- Read when <condition>: [<document>](<path>.md) <purpose>.
- Read before <condition>: [<document>](<path>.md) <purpose>.
- If you <condition>: [<document>](<path>.md) <purpose>.
- Symptom <condition>: [<document>](<path>.md) <purpose>.
```

The list form keeps each route independently editable. Adding or widening one entry does not reformat its
neighbors.

Trigger-keyed tables remain structural routes when a compact matrix is worth coupled formatting. A target
column must be named `File` or `Read`; a trigger column must start with `Read when`, `Symptom`, `Read before`,
or `If you`. **That vocabulary is exhaustive, and a table outside it routes nothing while looking perfectly
serviceable.** A readable `Item | Where` table is invisible to the checker and to an agent scanning for the
pattern. Rename the columns rather than inventing a synonym.

Outside the trigger-keyed forms, use a Markdown link alone on its line
when the current document should act as a parent index for the target. Put the load condition or relationship
immediately before that link, so the parent explains why the child belongs in this context. The same child may
have more than one parent when each route serves a distinct task.

A Markdown link inside a prose paragraph cites related material; it does not make that material reachable from the
always-loaded file.
Likewise, a backticked `.md` path outside a routing-table target cell is only an identifier. This distinction
keeps incidental mentions from satisfying the reachability check and lets an index expose focused child
routes without copying their contents into the always-loaded file.

## Summary First, Fractally

Progressive disclosure applies inside documents, not only between them. A document's first paragraph answers
"should I keep reading"; a section's first sentence answers it for the section. The reader who stops early
should leave with a correct, if shallow, model, never a wrong one.

## Make Every Document Findable by Search

A route is one way in, and search is the other; a document must work through both. In the author's measured sessions
(2026-11), Claude Code reached 40% of the documents it found by searching, and Codex 28%. Both took a route straight
from the always-loaded file for under a tenth. Codex followed links between documents more often than Claude Code.
Routes stay for human readers and for link-following agents, so keep them, and write each document so a search for the
task's own words finds it:

- Name the file for its subject in the words a task would use: `restore-a-backup.md`, not `ops-notes-2.md`.
- Put the task's vocabulary and the literal identifiers in the title and first lines: the command, option,
  service, error, or file the reader will search for.
- Phrase each route's condition in that same vocabulary, so the route and the search meet on the same words.
- Quote error messages verbatim rather than paraphrasing them, and backtick every path, binary, option, and
  identifier. A symptom route that paraphrases its symptoms is invisible to the agent grepping the actual error.

An agent searches first and confirms with what it finds, so a document reachable only by its route is reachable
mostly in theory.

## Pointers in the Most Durable Form

Mechanism > stable identity > file path > never a line number. Point at the option, command, or anchor that survives
refactors; use a file path when nothing stabler exists; a line number is stale before it is read. A `file:line` inside a
fenced code block is quoted output, such as a log line or a stack trace, not a pointer, and the rule ignores it. Two
exemptions: frozen
records (evidence, and decision records marked superseded), where a line number is a dated snapshot coordinate; and a
living document that explicitly pins its source within its first 15 lines. A source pin uses the word "pinned" with a
backticked commit hash, or with `SHA-256` and a backticked full 64-digit hexadecimal digest of an immutable artifact.
The spelling `sha256` is also accepted. The algorithm and digest may span a normal wrap or Markdown hard break. Place
the declaration in prose, outside code examples, and identify the artifact and its retained source. The pin makes the
coordinates reproducible; revalidate them when the identified source changes. Point only at what a cold-start reader can
open: a private repository, a deleted file, or another session's scratch file is a dead pointer. State predicates, never
countable inventories: "every aspect gated on the desktop capability", not "the seven desktop aspects": a count is wrong
at the next addition and nothing flags it.

## Stamp What Facts Hold At

A non-obvious claim names the revision, schema version, or test run it holds at, stated once as a pin rather
than as a report of checking: a source line naming nixpkgs `af8ad534` ages honestly, and "checked recently"
does not. Stamp only what was recorded at the time. A revision derived afterwards, such as the last commit
before a read date, claims an observation nobody made, so give the read date instead. When re-verification
happens, move the stamp; when it cannot happen, add a dated unverified-since caveat.

## Declare Authority

A document that could be mistaken for outranking something must say it does not. Frozen records (evidence, superseded
decisions) state they are historical; findings state they are advisory and need re-verification; plans state that built
code supersedes them. The two global rules (the user's current instruction outranks stored guidance, and the repository
outranks its own documentation) hold everywhere and need not be restated per file, but nothing may contradict them.

## Memory Is Fact Plus Rationale, Never Bare Imperative

A stored note written as a command ("always delete X before Y") executes as an instruction in a later session
with none of its original context. Write the fact, the why, and the condition: "X caches Y; deleting X before
Y prevented Z on <date>; applies only when W." The reading agent decides; the note informs.

## Every Claim Is Verified, Generated, or Flagged

Confident prose from recall is the failure mode that fabricated configuration options and wrong defaults enter
by. A claim about external behavior cites what verified it; a claim derivable from code should be generated or
should point at the code; anything else is labelled unverified. When editing a document, the claims you did
not check keep their existing status; do not silently launder them into verified.

## Checkable Subset

The package checker enforces: every living load-at-need document reachable through structural routes from the routing
roots (dated records are reached by browsing their genre folder or by their dated name, and are exempt), trigger
conditions present and non-topical (heuristically: non-empty), and no line-number references in living unpinned
documents. It recognizes document links in list items, compatible routing-table rows, and standalone Markdown
inclusion links as structural, and requires a condition in a trigger-keyed list item. Links in prose paragraphs and
incidental backticked paths remain references. An audit
additionally reads for cold-start violations, unmarked genre mixing, missing stamps, missing authority lines, inventory
counts, paraphrased error messages, and documents whose name and first lines lack their task's search terms.
