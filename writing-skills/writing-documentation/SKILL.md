---
name: writing-documentation
description: "Design, draft, review, or restructure documentation so its reader understands or acts on the first pass. Use for tutorials, how-to guides, references, explanations, and sorting content by Diátaxis type; specs, PRDs, SRSs, and design documents alongside the skill owning their content; decision records, ADRs, release notes, runbooks, onboarding, issue and pull or merge request descriptions, and matching a docs set's house style. Not for READMEs, quickstarts, docs landing pages, or files such as CONTRIBUTING or CHANGELOG (repo-landing-docs), or sentence-level editing (writing-for-humans)."
license: MIT
compatibility: Requires the writing-for-humans skill, which owns the sentences of every document this skill shapes.
metadata:
  author: Joonas Onatsu
---

# Writing Documentation

This skill owns the document: its reader, type, and content, where each concept is explained, which sources govern its
claims, and how a reader reaches it. `writing-for-humans` owns the sentences and paragraphs. Load it before drafting or
reviewing prose, and finish with its reader-ready pass as well as this skill's review. `repo-landing-docs` owns a
project's front door and its other landing documents. A document is done when its intended reader understands the
subject or completes the task on the first pass.

Of ISO 24495-1:2023's four plain-language principles, this skill applies three to the document: relevance in choosing
the reader and content, findability in structure and headings, and usability in review and reader testing.
`writing-for-humans` applies the fourth, understandability.

The guidance is general. Where it names commands or interfaces, apply the rule to whatever the document's
subject actually is.

## Establish the Reader and Outcome

Derive the reader from the request, the repository, and the document. Documentation serves operators, support
staff, newcomers, and end users as often as developers. A wrongly assumed reader is the costliest error this
skill can make. Unless something establishes otherwise, write for a capable reader who is new to this subject,
system, and domain.

The reader knows only what the document tells them, so explain each non-obvious concept where they meet it, as
"Explain Concepts Where the Reader Meets Them" describes.

Identify:

- the reader's existing knowledge;
- the reading context, such as time pressure, a small screen, a screen reader, or a second language;
- the question they need answered or the task they need completed;
- the correct outcome, visible result, or decision; and
- the facts, interfaces, rules, and constraints that need verification.

When a document has several audiences, name the primary one and let its needs settle every conflict. A runbook
serves the engineer running it at night before the manager who audits it later. Give the secondary reader what
they need without reshaping the main path around them.

Ask a focused question when a missing reader, outcome, or product fact would change the document's form or
claims. Flag unsupported assertions, ambiguity, missing prerequisites, and factual gaps; never remove them
silently or fill them with a plausible invention.

## Build the Authority Map

An **authority map** records which source governs each consequential class of claim. Build it before drafting:

1. List the claims whose accuracy affects the reader's understanding or action.
2. Name the governing source for each class of claim.
3. Classify what you hold as confirmed, assumed, unknown, or conflicting.
4. Resolve material unknowns and conflicts, or carry them visibly into the delivery.

Unless the project establishes otherwise, current implementation and schemas govern current behavior, accepted
requirements and decisions govern intended behavior, and released artifacts govern shipped behavior. Existing
documentation establishes terminology and house style, not that a changed behavior is still current.

Check a claim about an upstream mechanism against its pinned source, never against memory or a summary. A
reference that describes upstream behavior names that source and its version, and the source wins where the two
disagree.

When plausible sources conflict, state the conflict and continue the work that does not depend on it. Keep
working notes out of the reader-facing document. The map is complete when every consequential claim is either
supported by its governing source or reported as unresolved.

## Choose the Document Type

Classify content by the reader's need, using the four types of the Diátaxis framework. Two questions place any
piece of content:

- Does it inform **action** (what to do) or **understanding** (what is so and why)?
- Does it serve the reader's **study** (acquiring a skill) or their **work** (applying one)?

| Type         | Informs       | Serves | The reader                              | What tends to leak in  |
| ------------ | ------------- | ------ | --------------------------------------- | ---------------------- |
| Tutorial     | Action        | Study  | A learner following a guided lesson     | Explanation            |
| How-to guide | Action        | Work   | A competent reader doing one real task  | Teaching, reference    |
| Reference    | Understanding | Work   | Someone looking one fact up mid-task    | Instruction, narrative |
| Explanation  | Understanding | Study  | Someone stepping back to understand why | Procedure, reference   |

Give each document one primary type, and keep content of another type off its main path. Where the set has a
document of that type, move the content there and link to it. Otherwise give it its own headed section. One
document that mixes types for one reader beats several thin files. Report a classification with its evidence,
the sentences or structure that place it.

- **Tutorial:** build toward a usable result with visible checkpoints. Explain only what keeps progress clear.
  Show file placement when it matters.
- **How-to guide:** address one task for a reader who already has the basics. Put prerequisites, decision forks,
  expected results, and recovery beside the step they affect. In a runbook, put the rule that decides the run,
  such as when to rebuild, where every reader sees it. Answer the questions the operator will ask in the guide
  itself. Give commands they can copy as written, with no placeholder such as `NNNN` left to fill in, except a
  secret or a value only the reader knows, which the prerequisites name with where to find it. Before writing
  or reviewing a how-to guide or runbook, read [references/procedures.md](references/procedures.md).
- **Reference:** mirror the structure of what it describes. Cover inputs, outputs, options, defaults, limits,
  and failure cases, each stated plainly enough to look up. Describe the contract a caller relies on, not the
  implementation behind it. Before writing or reviewing a reference to an interface, such as an API, a
  configuration schema, or a command's options, read
  [references/interface-reference.md](references/interface-reference.md).
- **Explanation:** answer one bounded "why" question: context, constraints, alternatives, and trade-offs.

Two further types fall outside the four. A **decision record** makes a decision reviewable after its conditions
change; see Decision and Evaluation Records below. A **change note** says what changed, who is affected, the
required action, compatibility effects, and migration or recovery. A maintained `CHANGELOG.md` file belongs to
`repo-landing-docs`. A **work item** is an issue, a pull or merge request description, or a question for someone
outside the project. Before writing one, read [references/work-items.md](references/work-items.md).

Lead a decision record, change note, runbook notice, or executive summary with the action, result, decision, or
state. Name the owner and deadline when they matter.

## Fit the Structure to the Place

Documentation lives in a repository's `docs/` tree, a wiki, a shared drive, or a single file handed to someone.
Fit its structure to that place and to its subject. A light scheme followed strictly keeps a set organized better
than an elaborate layout its readers find hard to use. Before adding a document, a section, or a link, check
whether the reader's task gets shorter. If it gets longer, fold the material into what exists or leave it out.

- Place a new document where the user says, then where the set's convention puts it.
- When no precedent exists, recommend a structure before creating it: the documents, where each lives, what each
  holds, and why. In a repository with no layout, start from `context-architecture`'s default layout and drop
  the genres the work does not use.
- Split a document only when its parts serve different readers, have different owners, or change at different
  rates. When one grows too long to navigate, consolidate and prune it before splitting what remains.
- Merge documents that cover the same subject before they drift apart. Delete a document once another holds all
  of its content.
- Treat a template as a starting point. Keep its consistency where that costs the reader nothing, and adapt its
  sections, headings, or order where readability gains.
- Create a document or directory when its first content exists, not in advance for completeness.

## Specs, PRDs, and Design Documents

A requirements specification, PRD, SRS, or technical design has its own content owner. `writing-specs` owns
intended behavior and acceptance; `technical-design` owns how a system realizes it. That skill decides what the
document must contain. This skill still governs how it reads: the authority map, concepts explained where first
relied on, document-level noise cut, and `writing-for-humans`' sentence rules and reader-ready pass.

`technical-design` sets the bar a design document must meet before its handoff.

## Match an Established House Style

A document that joins an existing set is judged against that set. Infer the set's conventions from
representative documents of the same type before drafting into it.

One exemplar supports voice matching; a repeatable convention needs two or more. Record a compact style profile
with these parts:

- the covered types and audience;
- the repeated structure, register, formatting, and terminology;
- the exemplar evidence for each convention; and
- what the profile does not govern.

Where no set exists, or no convention has two exemplars, the default is this skill and the repository's own
writing rules. Never build a house style from a single document.

For a numbered series, such as decision records, check these:

- its location, file extension, and markup;
- its numbering and filename pattern; and
- its heading set.

Continue the sequence; surface a conflict between two schemes rather than picking one.

Repository requirements outrank the profile. The profile outranks this skill's defaults for whatever it covers with
evidence, because consistency across a set serves the reader more than one improved page. A template is not a
house style. When an evidenced convention makes a document harder to read, follow it and name the cost to the
user. A house style governs structure, register, and terminology; it never relaxes `writing-for-humans`' sentence
rules.

## Cut Document-Level Noise

Noise, as `writing-for-humans` defines it, gives the reader nothing new or useful where they meet it. At the document
level, it is content that another section, another document, or the document's type already covers, and a complex
subject makes it costlier. Cut:

- an announcement of what follows; state it instead.
- a narrated cross-reference ("as the overview describes"); the link alone does that job.
- a restatement of another section; link to the section that owns the point.
- text about the document itself.
- a record of work on it or its subject, such as repairs, reviews, investigations, and their dates.
- a record of what was checked and found irrelevant.
- a list of what the document leaves out, unless the reader would otherwise assume it is covered.
- a rule that governs every document of its kind; keep it once, in the repository's rules.
- an argument for the document's own legitimacy; state the facts and let them stand.
- history of how a choice was reached; the document describes the current state.

Any document that states a decision gives each rejected option directly, with the reason it lost: "Stopping the
boot instead would leave the device unrecoverable, because…", not "two alternatives were weighed".

## Dates, Stamps, and Pins

A date, hash, version, or count earns its place only when the reader acts on it. Each one can go stale, and a
reader cannot tell a stale one from a current one. History belongs in the changelog, the commit message, or Git.

- **Date a statement only where the date changes its meaning,** as in a revision history, a measurement, an
  evaluation true as of its run, or a log. Elsewhere state the status: "awaits the customer's review", not
  "proposed on 25.09.2026". Keep a note about the past only when it changes what the reader does now, such as an
  active workaround with the condition that ends it.
- **Write a date as dd.mm.yyyy and a time as dd.mm.yyyy HH:MM** in the reader's local time. In a filename, a sort
  key, or a format whose standard or tool requires it, use ISO `YYYY-MM-DD`. Leave a date in a quotation, an
  identifier, or upstream material as written.
- **Put a date in a filename only for a dated record or a log,** never for a living document. A filename names no
  milestone or plan phase either. A generated file or directory name says what it holds, and labels any hex ID.
- **State scope, versions, and sources once, where the document opens.** A reference names its upstream source
  and version there, not beside each fact. Stamp a non-obvious fact with what it was checked against, such as a
  release, a schema, or a test run. That identifier, not the date, decides when the fact goes stale. When a
  measured state has a commit or version, pin the measurement to that instead of the date.
- **Pin a source with an identifier that survives regeneration.** Use a release, tag, or commit, or the version
  or date the material carries. Never use the hash of a file rebuilt on each update. Keep the precision the
  evidence supports. When no pin was recorded, give the read date, because a commit derived afterwards claims an
  observation nobody made. A pin the reader will later update says why it is pinned, where it lives, and the
  command that updates it.
- **Name a moving target once.** When the document depends on something whose current value changes over time,
  define it once, with its current value, in the glossary or the opening. Examples are the latest stable
  release, the oldest supported version, the current API version, and a recommended setting. Refer to it by that
  name everywhere else, so a change touches only that definition and the pins.
- **Copy no value that changes in the system the document describes.** A guide never hard-codes a commit hash,
  artifact hash, signature, full build version, or a count that moves. A command reads the value from where it
  lives, such as a variable set from a tag, a checksum file, or a file an earlier step wrote. Describe a change
  by its subject and a setting by its role. Write "retention is tuned in the logging module", not "30-day
  retention". Values that never move may stay, such as a pinned third-party commit or a key fingerprint. A
  procedure that must record hashes says to record them in the release record at release time. Before
  committing, search the added lines for hex runs of seven or more characters, and confirm each one is fixed.
- **Cite by stable identity or named section.** Use a key that survives reorganization, such as a requirement ID,
  or a document plus a section heading. Never cite a section number or a line number, because both change when
  someone edits the document.
- **Skip metadata ceremony.** Add no `date:`, `scope:`, or `status:` frontmatter unless a tool reads it or the
  set keeps it. When a living document needs a date, put it on its own line before the body.
- **Mark only the exceptions.** State known facts plainly. Mark only unverified or unknown items, inline, with no
  legend.
- **Bump a revision number only when the document goes out for review.** Fold internal drafts into the current
  revision's row. Fix a wrong path or a stale reference in the change that caused it, with no new row.
- **Record no request history.** State the need or the instruction itself, not who asked for it or when.

## Keep Open Work Out of the Text

A durable document, such as a design or a reference, describes its subject as complete, as currently understood.
It never says what is built, not built yet, or "TBD". Each open item has one home outside the document, such as
a ledger entry or a tracker issue. The document states the open point once, followed by that identifier: "the
retry limit is undecided (issue #42)". Test each sentence: will it still be true when the work is done? If not,
move the claim to the item's home and reword the sentence. When an item moves to another home, reword each
sentence that cites it so it stays true after the work lands, rather than repointing every citation. A marker the
set defines as a convention, such as a "TBD" acceptance criterion, stays.

A design comes before the build and guides it. Once the implementation exists, the implementation wins on
detail, and the design is updated where the two drift apart. Publish a reference once there is an implementation
to describe. A reference to a skeleton that the next change rewrites is wrong from the day it is published.

An overview, such as an architecture map or a product summary, holds nothing that a change to the implementation
could make wrong. It states structure and links to the documents that own the detail.

## Explain Concepts Where the Reader Meets Them

On first use of a technical concept in each document, write one or two plain sentences. State what it is and what
it does in this subject, then continue. For example: "IMA, the kernel's Integrity Measurement Architecture, hashes
each file its policy names into a TPM PCR before the file runs, so the PCR records which software ran; the
platform seals the disk key to that record." The last clause is what the concept does here. A glossary holds
the one-line definition, and the document adds why the concept matters here. Repeating the explanation later in
the same document is noise.

In a reference, say what a setting or feature is for before how it works. Give each one that a reader looks up by
name its own heading.

When one word carries two concepts, give each its own durable name and glossary entry. A word such as
"manifest" that means three different files in one project misleads every reader who meets it.

## Show Structure, Not Only Prose

- Explain what the variants of a subject share first, then give each variant its own heading. In the shared part,
  say where the variants diverge. A reader who meets "the differences between X and Y" before learning what X
  and Y are is lost.
- Show a layout as a table, a diagram, or a code block, such as a C struct, rather than describing it in a
  paragraph. Do this for every binary format, protocol frame, or repeated structure where field positions and
  sizes matter.
- Give every table a header row, so the reader can tell where its definitions are.

Add a diagram beside the text it explains when a design or plan covers:

- more than two components; or
- a flow whose order matters.

Use a flowchart for structure and decisions, a sequence diagram for ordered interactions, and a state diagram for
a lifecycle. In Markdown, use Mermaid unless the set follows another convention. Explain any diagram or
screenshot the reader must act on, and never rely on color alone. Give every image and diagram a text alternative
that states what the reader should take from it.

## Identifiers and Links

Write the document so its meaning survives when an identifier changes or disappears, as `writing-for-humans` describes
for each sentence. A table or status list may keep identifiers for lookup, provided
every row also states its meaning in plain language.

Keep identifiers the reader uses directly: API fields, configuration keys, error codes, and formal traceability
keys. Introduce each with its meaning. A numbered series may keep its key in a title that also states the
subject, as in `ADR-0014: Store rendered reports in object storage`.

Link every source the document names. A reader must reach every document they need by following links; one who
needs a text search to find it has hit a defect. Give every reference-link definition a use, and every label
the body uses a definition. An undefined label renders as plain text. `markdown-tools` checks both.

Use reference-style links, with their definitions sorted by label at the foot of the file, when a document links
one target three or more times, or links enough targets to crowd the prose. Link a target that appears once or
twice inline. Follow the set's own convention where it has one.

Link the page a human reader can open. When a page blocks automated readers, add a saved copy as a second link
and say that it is for agents.

Make claims verifiable with a Sources section, plus an inline link where one claim rests on one source, not with
a citation on every claim. Give unknowns, unverified claims, and limits one section of their own, such as Known
limitations, and link to it where they matter.

Cite only what the reader can open. A private repository, a deleted file, or a working note is no source for a
published document.

## Make the Content Findable and Actionable

- Write each heading so it predicts what follows. Where the section's message fits, state it: "Refunds take five
  working days", not "Refund information".
- Keep supplementary material, such as background, full data, and edge-case detail, apart from the main path.
  Place it in a later section, an appendix, or a linked document.
- Make the document work when read straight through as well as when skimmed. A listener or a reader in a second
  language cannot skim, so each passage must make sense without jumping ahead.
- Put prerequisites, irreversible effects, limits, and caveats before the reader meets them.
- For a failure, state the failed condition, its known cause, and the next action. Name the invalid value,
  required form, limit, or conflicting state when known.
- Use link text that names its target.
- Back any meaning carried by bold, color, or position with words.
- Group content by what it is, never by when or why it was gathered. Give each section a question its reader
  has.
- Summarize to the points the reader needs rather than listing every item. Name the kind of a change in a clause
  rather than listing each change. A change record, such as a merge request description, is the exception: it
  lists every change, grouped by area, because its reader checks the list against the diff.
- Put the fact a reader scans for, such as a license or version, first or in its own field.

### Examples and Commands

Use a realistic example where it settles a concept, decision, or task, and omit setup that does not affect it.

Build examples from reserved values: `example.com` for hosts and email addresses, `192.0.2.0/24`,
`198.51.100.0/24`, or `203.0.113.0/24` for IPv4, and `2001:db8::/32` for IPv6. Write a secret as a named
placeholder, such as `YOUR_API_KEY`, and never put a real credential, host, or person in an example.

Run every command and example the reader will run, in a sandbox or a throwaway copy, and read its output. Leave
a command that would change a real system unrun. Name in the delivery each one that ran and each one that did
not, with why. Where the set already tests its examples, such as with doctest, add each new one.

## Decision and Evaluation Records

By default, a decision lives in the document it shapes, such as its design, with each rejected alternative and
the reason it lost. Write a separate decision record only when the set already keeps a series of them, the user
asks for one, or no single document owns the decision. The same holds for an evaluation record, a dated record
of a review, trial, or measurement. Write one only where the set keeps them, the user asks for one, or a later
decision will cite evidence that costs real work to reproduce.

Before writing a decision record, read [references/decision-record.md](references/decision-record.md). It covers the
light and full forms, freezing and supersession, numbering and file conventions, and a worked example.

## Notes and Safety Instructions

A reader who misreads either one acts wrongly or gets hurt.

A note carries information only. An instruction, requirement, limit, tolerance, or step result belongs in the
step it governs. Verify by deleting every note: a reader must still complete the procedure correctly. Anything
that fails that test becomes a step.

Match the signal word to the risk. A warning signals a risk of injury or death; a caution, a risk of damage to
equipment, data, or systems. Where both apply, use a warning.

Order a safety instruction in three parts: signal word, command or condition, then consequence of ignoring it. A
reader who stops after the first line must still have the instruction. Put it before the step it protects.

## Improve an Existing Set in Place

Restructure a documentation set from the inside, one piece at a time. Pick one document or section and place it
with the two type questions. Make the single change that serves its reader best, and repeat. A new structure
emerges from these changes. Never split a mixed document into four files in one move.

Land a file move as its own commit before rewriting any moved file. Move with a tool that keeps history, such as
`git mv`, then search for links and backticked paths to the old location. A split, merge, deduplication, or prose
pass loses and changes facts silently. Snapshot the input first. After the pass, check the result against the
snapshot for dropped facts and against the governing source for changed facts. Confirm each finding against the
source before applying it. A move or merge that should preserve content is proven by comparing the words before
and after.

When you move a topic out of a document, search the result for that topic's own terms. The move is done when
they appear only where the document mentions the topic on purpose. A check that nothing was lost cannot show
this.

## Review and Finish

1. Settle the document's claims, type, examples, and organization.
2. Check it against the list below, and report structural defects before any prose edit.
3. Run `writing-for-humans`' reader-ready pass over the complete draft and resolve every defect it finds.
4. Repeat that pass after each material revision, because a revision can introduce a defect.

Check that:

- the type matches the reader's need, and no other type has leaked in;
- a document joining a set follows that set's evidenced conventions;
- the reader finds the outcome, prerequisites, constraints, and next action without prior knowledge beyond
  their own;
- every consequential claim is supported by its governing source or reported as unresolved;
- every concept is explained where first relied on, and every term names one concept;
- the document holds no noise, and each decision gives its rejected options with reasons;
- every example, step, interface detail, and failure path matches the subject as it is;
- the document reads correctly without resolving any internal identifier elsewhere;
- every named source is linked, and every needed document is reachable by links;
- every pin is one the evidence recorded, and every cited source is one the reader can open;
- the procedure still works with every note deleted, and each warning or caution matches its risk; and
- accessibility information and recovery guidance cover what the reader needs.

The reader-ready pass shows that the document should work, not that its readers can use it. ISO 24495-1
completes the usable principle by evaluating a document with its readers and in use. When a document guides
consequential action, recommend that test. Give a person from the intended readership, or a subagent holding
only the document, a real task. Record where they fail.

A subagent run is a proxy for reader testing, not a substitute. State in the delivery which evaluation the
document received.

When reviewing a high-stakes document, or delegating any review or readability pass to a subagent, read
[references/review-sequence.md](references/review-sequence.md) first.

The document is complete when it is reader-ready and every remaining evidence gap is visible in the delivery.

## Review Report

A review judges the document against the checks in "Review and Finish" and changes nothing. Report:

1. **Verdict**: `Ready`, `Ready after changes`, or `Not ready`, then one sentence saying whether the intended
   reader can understand or act on the document on the first pass. Any open Must fix finding rules out `Ready`;
   use `Not ready` when the document needs another type, another reader, or a restructure.
2. **Scope**: the document and its revision, the reader and outcome judged against, the governing sources
   checked, and how: reading, running its commands, or a reader test.
3. **Findings**, most consequential first and structural before prose within a tier, each tagged `F1`, `F2`, and
   so on. Give each its tier, the passage, what is wrong and what it costs the reader, the evidence, and the fix
   as a concrete change.
   - **Must fix**: a reader who follows the document fails, is misled, or comes to harm. Examples are a wrong
     command or claim, a step hidden in a note, a missing or late warning, caveat, or prerequisite, and a failure
     the reader will meet with no recovery.
   - **Should fix**: the reader succeeds only with effort. Examples are a leaked type, an unexplained term, a
     heading that predicts nothing, noise, a sentence that breaks `writing-for-humans`' rules, and an accessibility gap.
   - **Consider**: an optional improvement. Report at most five, and say how many you left out.
4. **Unverified**: each claim you could not check against its governing source, with the check that would settle
   it.
5. **Next checks**: the commands or reader tests still to run, and the reviews to run next.
6. **What holds**, only when something specific should survive a rewrite: at most two sentences, with its
   location.

A clean document gets the verdict, the scope, and the next checks.

## Response Modes

- **Draft:** produce the document in its selected type.
- **Review:** report as "Review Report" describes, before suggesting edits.
- **Condense:** remove noise and misplaced content, judging each passage by what it gives the reader rather
  than by its section's label. Keep reader-critical context, decisions, prerequisites, examples, caveats, and
  recovery.
- **Expand:** add confirmed context, examples, constraints, or recovery, never invented ones.

For an existing file, return text or a diff unless the user asked for an in-place edit.
