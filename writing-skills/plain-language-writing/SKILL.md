---
name: plain-language-writing
description: "Write, edit, shorten, or review prose a person reads, at the sentence and paragraph level in any language, keeping every claim and the author's voice and removing AI-writing artifacts. Use before writing or finishing documentation, specs, design documents, reports, READMEs, issues, pull request bodies, commit messages, or user-facing errors; for plain-language (ISO 24495-1), readability, or de-bloat passes; and when text reads as AI-generated. Not for document structure or type (writing-documentation), agent instruction files (writing-for-agents), or fiction, poetry, marketing, or chat."
license: MIT AND CC-BY-4.0
metadata:
  author: Joonas Onatsu
---

# Plain Language Writing

This skill owns the sentence and the paragraph: whether each sentence adds something the reader needs, and
whether the reader can take it in on the first pass. `writing-documentation` owns the document around them: its
type, what belongs in it, and where each concept is explained. A spec, PRD, or design document needs both
skills, and the skill that owns its content as well.

Plain language, as ISO 24495-1:2023 defines it, is wording, structure, and design so clear that the intended
readers can do three things. They can easily find what they need, understand what they find, and use that
information. The standard groups its guidelines under four principles: relevant, findable, understandable, and
usable. This skill applies the understandable principle to each sentence and paragraph. It applies the other
three at the scale of a passage: the deletion test keeps it relevant, leading with the point keeps it findable,
and the **reader-ready** pass is the first step of usable.

Write in the language the request, the surrounding text, or the audience establishes, and default to English.
The rules are language-general unless marked as an English convention. In another language, that language's
own conventions govern typography, punctuation, capitalization, heading style, and register.

## Guardrails

These bind every draft, edit, and review, and every other rule yields to them.

**Preserve every claim.** When editing supplied prose, keep every supported claim, distinction, number,
condition, exception, qualification, scope limit, and normative requirement. Invent no fact, actor, date,
number, cause, citation, opinion, or personality. Flag an unsupported assertion or an ambiguity rather than
resolving it silently. A gap stays a gap: "the sources do not say" is a complete sentence, and a plausible guess
written after it is a fabrication.

**Do the requested task only.** A review reports and does not rewrite. Shortening removes text that carries
nothing, but never a condition or a citation. Polishing does not restructure. When the requested depth is
unclear, make the smallest edit that answers the request.

**Write the relation the source supports.** Where the evidence shows only sequence or co-occurrence, write
"coincided with" or "was followed by", never "caused". Where the source is specific, write the specific
relation: "the timeout bounds the retry", never "the timeout is related to the retry". Keep vague wording only
where the source itself is vague.

**Keep quotations exact.** Keep each quotation visibly quoted and separate. Never repair one silently or use an
ellipsis to change what the speaker claimed.

**Edit prose only.** Leave these as they are unless the user includes them in scope: code blocks, inline code,
frontmatter, link targets, table syntax, identifiers, commands, and quotations. Confirmed AI-writing artifacts
are the exception, below.

**Write inclusively.** Use "they" for a person whose pronouns the text does not state, and never infer pronouns
from a name. Use a gendered term only where the subject requires it.

## Style and Voice

The default style is this skill plus the repository's own conventions. It applies whenever nothing else is
established, which is most of the time.

When you edit someone else's prose, keep their register and terminology and add no personality the source lacks.
That limits your edits, but it doesn't protect a defect. A plain-language request asks for the everyday register that
"Write the Way People Talk" describes. Address that reader as "you" where the
text tells them what happens to them or what to do. Keep only the terms whose defined meaning matters.
A message to a person, such as an email or a review comment, keeps its greeting, first person, and warmth where the
relationship calls for them.

Voice matching overrides the default only with an explicit request and at least one sample. If the sample is
missing, ask for one. Match the sample's formality, person, terminology, and degree of personality. AI-writing
artifacts are never voice, so removing them outranks matching.

## Write for a Reader Who Was Not There

Your reader saw none of the session that produced the text: not the conversation, the notes, or the files you
read. A label you coined, a constraint you worked under, or a step you remember means nothing to them. You can't
spot such a label by looking for terms, because to the person who coined it, it reads as plain language.

Find it with a **cold read**: reread the text as someone who has only the text and ordinary knowledge of the
field. Wherever that reader would ask "what?" or "which one?", name the thing the way they already name it, or
explain it in one plain sentence. Look for:

- a label the session coined, such as "the bench board" or "the three sticks";
- your working constraint used as a description, such as "work that needs no board" in a commit or branch name;
- a word whose object is missing, such as "signs it directly" (how?) or "uses a provider" (which one?);
- a pointer where the reader needs the content, such as a status line or "see the design".

Short text passes the cold read when it carries its own context. A text too short for its reader to remember
the point three days later fails as surely as a padded one.

## Write the Way People Talk

Correct grammar isn't the goal. Formal written English, the language of textbooks and official documents, is
hard to read for most people, native speakers included, and harder still for the many readers who have English
as a second language. Test each sentence two ways:

- Would a colleague say it like this, out loud, explaining it to you at your desk?
- Would a reader with English as a second language understand it on the first pass, without effort?

When either answer is no, rewrite the sentence the way that colleague would say it. The usual causes are:

- a noun where people use a verb: "fix the conflict first", not "resolution of the conflict takes precedence";
- a word from formal writing, such as "obtain", "subsequent", or "whereby", or an everyday word in an unusual
  sense, such as "reading" for an interpretation;
- two or three ideas packed into one sentence with nested clauses; and
- an impersonal sentence that hides who acts.

Choose the everyday word even where an educated reader would know the rarer one, because most native speakers don't
use it either. Keep a technical term the reader's field uses, and explain it on first use. Join ideas with the words
people use for it: "so", "but", "because", "then", and "also" for an added item. Introduce a thing with "a" and
refer back to it with "the". Contractions such as "don't" and "it's" are fine. Write full forms only where the
repository or a formal genre, such as a contract or a standard, requires them.

Don't fix stiff prose by adding narration. Scene-setting openers, editorial transitions, and words chosen to
sound engaging read like a brochure. Fix the sentence boundaries and the words, and keep every sentence carrying
a fact.

## Classify the Passage

Every passage is procedural or descriptive, and the class sets its sentence limit. Classify the passage in front
of you, not the document: a how-to guide contains explanation, and a commit message contains instructions.

|           | Procedural                   | Descriptive                        |
| --------- | ---------------------------- | ---------------------------------- |
| Job       | Tells the reader what to do  | Explains what something is or does |
| Verb form | Imperative                   | Simple present, past, or future    |
| Limit     | **20 words per sentence**    | **25 words per sentence**          |
| Unit      | One instruction per sentence | One topic per paragraph            |

The limits are ceilings, and they bind commit bodies and error messages too. Split a sentence over its limit
unless splitting makes it less clear. A tighter external limit, such as a 72-character commit subject, governs
where one exists. Never edit verbatim text to fit. The limits are this skill's proxies, adapted from ASD-STE100.
ISO 24495-1 judges a text by how well its readers use it, not by readability formulas.

Count a code span, identifier, quotation, heading, or title as one word. In a vertical list, the lead-in and each
item carry their own limit, because the colon closes the lead-in as a period would. Keep procedural and
descriptive items in separate lists.

## Cut Noise

**Noise** is any statement that gives the reader nothing new or useful at the point where they meet it. Judge a sentence
in its context, never in isolation: ask what it adds for a reader who has read everything before it and reads for this
text's purpose, and, in a commit or review, has read the diff or code it describes. Apply the deletion test. Remove the
sentence, and if the reader loses nothing they need there, it was noise. A true, well-formed sentence is still noise
when its context already carries it.

Five forms recur in drafted prose:

- **Restated context:** a fact the text already established, such as repeating the version or scope its opening
  set. State scope once, where the text opens.
- **Process residue:** how the writer checked the text, such as "verified against U-Boot v2026.01", "as
  confirmed in the source", or "checked on the target". Write the checked fact. Where the reader needs the
  source, name it once, in a source line or a citation.
- **A self-cancelling claim:** a statement followed in the same sentence by its retraction, or by a hedge that
  empties it. Write the claim at the strength the evidence supports, with its real limit stated as a condition.
- **A distinction the whole set shares:** marking one item by a property every item has, such as "the export is
  not built yet" when nothing in the design is built. State what sets the item apart, or nothing.
- **A clause the name already says:** "the build machine builds and signs releases" spends its verb on the name.
  Say what the subject does beyond what its name implies.

Hedges, clichés, empty promotion, prefabricated phrases, filler clauses, announcements, restating closers, and most
AI-writing artifacts below are noise too. Apply the test to each clause as well as each sentence.

## Sentences

**Lead with the information.** State the claim, action, or result first, and put new or important information
at the end of the sentence. Keep the subject near its verb and a modifier near what it modifies.

**Use the verb that carries the meaning.** Write "analyze the log", not "perform an analysis of the log". Use
"is", "are", and "has" where they are the true verb: "`config.py` validates configuration", not "`config.py`
serves as the validation layer". Keep "serves as" where the role is temporary or conditional: "the hall serves as
a shelter during floods" says less than "the hall is a shelter". Prefer active voice when the actor is known and
relevant.

**Name the mechanism.** "The security module releases the key only when the measurements match" beats "measured
boot seals the key release". Test each sentence by asking whether the reader could act on it.

**Name things the way their reader names them.** When a sentence states a rule between two mechanisms, name the
mechanisms: "the USB update path takes precedence over network updates", not "a USB medium takes precedence over
an open upload". Write a lead-in to a list or table as a plain phrase or a full sentence ("Limits set by the
library or by request checks:"), never as a fragment that packs a classification into it ("Its limits, each a
library option or a check in its handler:"). Put the object after its verb, not in front with a pronoun picking
it up again: "the service can rebuild everything it keeps in memory", not "everything the service keeps in
memory, it can rebuild". Prefer a plain phrase to a coined abstract noun: "where the key is unsealed", not "the
unseal locus".

**Keep every word the grammar needs.** Keep articles, "that", subjects, and verbs. "Rotary switch to INPUT" is
shorter and ambiguous. Meet a limit by splitting the sentence, never by compressing its grammar.

**Put a condition before its command.** Write "If the build fails, read the log", with a comma after the
condition. A reader who meets the condition after the instruction has already acted.

**Write one instruction per procedural sentence.** Two actions share a sentence only when they happen together,
or when the second is the immediate result of the first.

**Give each concept one term.** Define a term or abbreviation on first use, never rotate synonyms, and never
redefine an abbreviation. Prefer the precise technical term over shorthand, metaphor, or jargon. When a word has
several meanings in the reader's domain, such as slot, key, image, or partition, name the meaning on first use: "the
SoC's one-time-programmable key slot", not "the slot", which a reader may take for a card slot. Where readers
easily confuse two terms, such as deployment and provisioning, or template and image, define both where the text
first uses either, and say how they differ. A reader's question about a term shows that it needs this. When a
change replaces how something works, say in one sentence what goes, what replaces it, and what stays.

**Link clauses by their real relation.** Say how two ideas relate with the plain words for it ("because", "if",
"unless", "so"), or give each idea its own sentence. Give equal ideas parallel clauses. Most readers take a
semicolon as a pause, not as a link, so use one only between list items that contain commas. Use a colon only
where what follows explains or lists what came before.

**Prefer simple tenses.** Keep a compound tense where it carries information: "the job has finished" asserts a
current relevance that "the job finished" drops.

**Use "-ing" words as nouns, or for a stated effect.** A trailing "-ing" clause that comments ("…, making it easy
to configure") becomes its own sentence or goes. One that states a concrete effect of the main clause stays: "the
valve closes, stopping the flow". "Logging" and "the mounting bracket" are fine.

**Keep a noun cluster to three words.** Break a longer one with a preposition: "the timeout value for the
connection pool", not "the connection pool timeout configuration value".

**Backtick identifiers, not concepts.** Commands, file names, configuration symbols, and versions (`dm-verity`,
`v2026.01`) are code. Concepts (secure boot, initramfs) stay prose, and a codename beside a version stays bare.

**Lead with the meaning, then the key.** An internal identifier names a fact without carrying it. Write "Keep
cached values for five minutes (decision A-003)", not "A-003 is confirmed". A question restates the concrete
choice rather than its key. A commit hash comes with its subject, and a file reference with the claim it
supports. Omit a key the reader does not need.

**State claims directly.** Write the affirmative claim rather than "not X but Y" against a claim nobody made.

**Replace the em dash.** Write the version without it first: a full stop, a conjunction, a comma, or parentheses. Keep
the dash only when that version loses a distinction you can state in words. No standard keyboard has a key for the em
dash or en dash. Typing one takes a key combination, Unicode input, or a word processor's autocorrection, so people
rarely do it, and a reader who meets several in one section concludes that a person didn't write it. Use at most one per
section, and never a pair as parentheses. In someone else's prose, an existing dash is the author's: rewrite it only
when the passage shows it dodged a relation. Ranges and dashes a language requires grammatically fall outside this rule.

## Paragraphs, Lists, and Emphasis

**Give a paragraph one topic,** opened by the sentence that states it, and at most six sentences. Change
paragraphs when the topic, purpose, speaker, or argumentative stage changes. Vary sentence length. Keep tense
consistent unless the time relationship changes.

**Open sentences differently.** Two or more sentences in a paragraph never open with the same word, and none
opens with "Additionally", "Furthermore", "Moreover", or "In addition". Name the real relation instead, or none.

**Use prose for connected ideas and lists for discrete items.** Fold items that depend on each other into
sentences. Never write a run of very short bullets. Give list items parallel grammatical form.

**Count a list of three.** Three is the length a model reaches for when content has no length of its own. Check
that each item adds something the others do not. Then merge them, develop the strongest, or let the list be two
or four.

**Spend bold as a budget.** Bold reads as strong only against plain text around it. Bold the shortest span
carrying a decision, and prefer restructuring to a longer bold run. Never use bold as a lead-in or decoration,
and never give every list item a bold label. Use italics the same way: sparingly, for emphasis, never as
decoration. In someone else's prose, dense emphasis prompts inspection, not stripping. Emphasize with bold or
italics only: capitals are for acronyms and literal identifiers, and quotation marks are for quoting or mentioning
a phrase, never for distance from an ordinary word.

**Write a heading that predicts its section.** Where the section's message fits, state it: "Refunds take five
working days", not "Refund information".

**Open a section with new information.** A "Performance" heading followed by "Speed matters." spends a line on
the heading.

**Describe what the subject does now,** not what it replaced. Changelogs, release notes, migration guides, and
decision records are the exceptions, because change is their subject.

**Format for where the text is read.** A web form, a terminal, and a commit log show Markdown differently from a
chat or a preview. Give text the reader will paste elsewhere as plain text in a fenced block, with plain `- ` bullets
and no quote block, and keep its exact layout, such as a commit message's blank line and indented body. When that
text changes, give it again in full, not just the lines to add. Use straight quotes and apostrophes in text bound
for code, a terminal, or a plain-text field. Keep commands the reader runs in their own fence, apart from output,
file trees, and diagrams. Judge a table or diagram in the viewer its reader uses, not in your own preview.

**Follow the repository's heading and line-length conventions.** Where none exists, wrap at phrase or clause
boundaries and use title case for English headings. Other languages usually use sentence case.

**Support formal claims with evidence.** Cite a verifiable source, or label the claim as unverified and say so
at delivery.

## Shorten by Removing Noise

Shortening removes noise, as defined above. Readability is the target, never word count. A dense technical text
often shortens little, because most of its length is content. The remaining lever is structural, which is the
author's decision.

Besides the recurring forms, the usual noise is a filler clause ("is documented in", "as described above",
"it is worth noting"), a closer that restates its paragraph, or a sentence announcing the next one.

Split sentences while shortening, and never merge them. Merging short sentences into a semicolon chain saves
words and makes the text denser. Protect every word that carries a limit, condition, exception, or
qualification: a length target reaches for exactly those first.

## Remove AI-Writing Artifacts

Remove AI-writing artifacts wherever they appear. They are production residue, never the author's voice.

**One account covers most of them: the sentence signals that a point matters instead of adding to it.** That makes
it noise, and the deletion test finds it: cut the sentence whose only contribution is "emphasis".
Reach for this account when a passage reads wrong but matches nothing listed.

Act on one sighting of:

- chat residue, assistant-facing language, and meta-commentary announcing the text;
- empty promotion, canned transitions, manufactured revelations, concluding slogans, and a line that labels a
  conclusion instead of stating it ("the takeaway is simple:", "that distinction matters");
- a negative half nobody claimed ("not just X, but Y"), unless it corrects a belief the reader holds;
- an aphorism standing in for the claim ("at its core", "the real question is");
- a run-up announcing the point ("here's the thing"), a temporal runway ("in today's fast-paced world"), or an
  objection nobody raised ("to be clear");
- process residue reporting how the writer checked the text;
- false agency hiding an actor the source can name;
- unresolved placeholders ("TBD", "[insert source]") and leaked tool or citation tokens ("oaicite");
- vouching for the subject ("why you can trust X", "this is safe", "guaranteed"): say what it checks and where,
  and let the reader judge;
- the challenges arc ("despite challenges, the future looks bright"): state the problems and prospects the source
  gives;
- telling the reader how to feel about a fact, beyond the caveats and safety information they need; and
- invisible characters or metadata inserted to mark AI-generated text.

Rewrite the passage while keeping its claims, qualifications, normative force, and voice. Remove a confirmed
invisible mark without changing visible text, and keep legitimate accessibility, authorship, and application
metadata.

One dash, adverb, transition, rhetorical question, bold run, run of short fragments, word in scare quotes, word in
capitals for emphasis, stacked qualifier, repeated opening, or repeated "however" or "therefore" is a prompt to inspect
the passage, not a finding. Several sharing a passage are a finding. A phrase that is quoted, discussed, or given as an
example is mentioned, not used, and is never a finding. **Surface style is never evidence of authorship:** settle that
question from draft history, revision history, or disclosed AI use.

Outside English, diagnose by category and derive the signatures from the text. A model's tells in one language
are not translations of its tells in another.

Load [references/diagnostics.md](references/diagnostics.md) for a long draft, a difficult diagnosis, or the final
scan. Its categories apply to any language, and its examples are English. Load
[references/rewrites.md](references/rewrites.md) when the size of an edit is the question rather than its
target.

## Deliver a Reader-Ready Result

A result is **reader-ready** when one complete reading pass, as its intended reader, confirms that:

- the intended reader can say, after one reading, what the text wants them to know or do;
- each section and paragraph leads with the point the reader needs;
- explanations precede the terms, conclusions, and instructions that depend on them;
- relationships between claims are stated rather than left for the reader to rebuild;
- every sentence is within its limit, and none fails the deletion test;
- every unfamiliar term or identifier has its meaning at first use, and evidence names only the identifiers
  that change the conclusion, summarizing the rest;
- a cold read finds no label, constraint, or pointer the reader never saw;
- each sentence passes both tests in "Write the Way People Talk";
- every confirmed AI-writing artifact is gone; and
- every supported claim, number, condition, qualification, scope limit, and normative requirement survived.

The pass shows that the text should work, not that its readers can use it. Only testing with readers shows
that, so never present a reader-ready result as reader-tested.

When a condition fails, revise the passage and run the complete pass again, because a revision can introduce a
defect. **Check each replacement, not only the defect it removed:** a rewrite of a key-first opener can arrive
in the passive, and a merged triad can drop a number.

End the pass with one question: which passage would this reader most likely take as machine-written? Revise it,
or confirm that it carries content the reader needs.

Then search once more for the six marks that most often survive: a not-X-but-Y contrast, a restating closer, an
em dash, an unearned triad, a bold run, and a bold lead-in. A bold lead-in is a line or paragraph that opens
with a bold phrase ending in a full stop or colon. Name the most repeated visible move. Inspect it when it
appears three or more times or dominates two consecutive paragraphs. A repeated move that carries the argument
stays.

**Leave a working sentence alone.** A limit is a ceiling, not a quota of edits. Check for over-correction as
well: fabricated informality, variation for its own sake, and roughness added to look handmade.

For a rewrite, return the edited text or file change with no change summary, self-review, or confidence
statement unless asked. For a review, separate three groups: proposed prose edits,
issues that need the author's input, and passages left unchanged because their evidence or intended voice is
unclear. Name what to keep as well: specific detail that is hard to fabricate, a view the author leaves mixed or
unresolved, and a genuine aside. Report a wording finding only when a reader who knows the
subject could misread the passage. Polishing toward perfect wording is not a finding.

Clarity may override a stylistic default that would make the prose awkward, misleading, or less precise. The
guardrails always bind.
