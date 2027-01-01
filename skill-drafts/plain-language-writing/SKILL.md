---
name: plain-language-writing
description: "Writes, edits, shortens, and reviews text for people, in any language, so that it is easy and pleasant to read. Use when writing or improving a document, README, report, commit message, pull request, issue, email, or other message to people, or when a text is hard to follow, choppy, badly ordered, too long, or sounds like AI. Not for deciding which documents a project needs, or for instructions for agents."
license: MIT
metadata:
  author: Joonas Onatsu
---

# Write text that people read with ease

This skill helps you write text that is easy and pleasant to read, and improve text that is not. Its aim is that of the
plain language standard ISO 24495-1: the intended readers can find, understand, and use what the text holds.

Correct sentences are not enough for that. Readers get lost when ideas that belong together stand apart, however good
each sentence is. So decide first what belongs together, then write, and check last.

The skill `documentation-writing`, if you have it, decides on the type of a document, its content, and its sections.
This skill decides how the ideas are grouped and ordered within them, and how the text reads. Without the other skill,
take the content from the request and the sources, and plan the sections as described below.

Follow this advice unless the task or the project's own style needs something else. Then change only that part, and tell
the user. A rule with "always" or "never" holds in every case.

## Stay true to the facts and the request

**Never lose or invent a fact,** because the reader cannot see where a text has left its source. An edit keeps every
claim, number, condition, and limit. A new text may leave out what its reader does not need. In both, a claim stays as
strong as it was: "may fail" does not become "fails", and "after" does not become "because of". Copy quotations exactly,
and leave code, commands, and link targets alone unless the user asks for a change. If something is missing or
contradictory, tell the user, and do not fill the gap yourself.

**Never do more than the user asked.** A review reports and changes nothing. A request to polish, proofread, or improve
the sentences leaves every point where it is. If you notice during such an edit that the text is badly grouped, finish
the edit, say in your reply which parts belong together, and offer to regroup them. An open request, such as "make this
easier to read", includes the grouping.

## Start with the reader

Settle three things before you write: who reads the text, what they know already, and what they should know or do
afterwards. The place where the text appears tells you much of this. The reader of a commit message has the change in
front of them, and the reader of an email often has nothing but the email. If you cannot tell, and it would change the
text, ask. If nobody can answer, write for somebody who knows the field but not this case, and say so in your reply.

Your reader was not there. They have not seen the conversation, your notes, or an earlier draft. A name that you made up
during the work feels like an ordinary word to you, but it tells them nothing. Use the name that they know, or explain
the thing in one sentence.

## Group the ideas before you write

Collect the points that the text has to make, and ask for each one what the reader should do or know because of it.
Points with the same answer belong together, even if they came up at different times or look like different topics. The
fee for a late tool and the way to extend a loan are two topics, but both help a reader who needs the tool for longer.

Put the groups in the order in which the reader needs them. A guide follows the steps of the task, a page to look things
up in starts with what is needed most, and a message starts with the news or the question. Inside a group, the main rule
comes first, and special cases follow.

A point that fits no group tells you something. Either this reader does not need it, or a group is missing. Leave an
unneeded point out of a new text. In an existing text, drop it only if the user agrees. Do not park such points under a
heading such as "General" or "Notes", because nobody knows when to look there.

### What changes with the length

A text of a few sentences needs no outline, no headings, and often only one paragraph. Decide which question it answers,
and put its sentences in order. This commit message has its points in the order in which the writer remembered them:

```text
Fix export of orders

Rows are now written one at a time. The export failed for large shops. The limit for the file size is still
2 GB. Added a test with 50,000 orders. The server ran out of memory because it loaded all orders first.
```

The better version goes from the problem to its cause, the change, and what stays the same:

```text
Write order exports one row at a time

The export failed for large shops, because the server loaded all orders first and ran out of memory. It now
writes one row at a time, and a new test does this with 50,000 orders. The file size is still limited to 2 GB.
```

In a text of several paragraphs, each paragraph answers one question. Add headings when readers will look for single
parts, which is usual from about a page. Then list the sections before you write, each with the one purpose that it
serves for the reader. Merge two sections with the same purpose, and split a section that has two. Let the heading say
what the section is for, such as "If you need a tool for longer" instead of "Further information".

Before you write or regroup a text with several sections, read `references/worked-examples.md`. It shows a regrouped
page, an argument that keeps its order, and three good texts with different shapes.

### Example: the same sentences in better groups

Before:

```text
**Loans:** Members can borrow up to three tools for a week. The drill press stays in the workshop, because it is
too heavy to carry safely. Late tools cost 2 euros a day.

**Notes:** You can extend a loan once, by email. Return tools clean, because the next member may collect them the
same day. Hand tools such as hammers do not count towards the three. You pay nothing for a delay if you tell us
before the loan ends. An extension is not possible if another member is waiting for the tool.
```

After:

```text
Members can borrow up to three tools for a week. Hand tools such as hammers do not count towards the three. The
drill press stays in the workshop, because it is too heavy to carry safely.

If you need a tool for longer, you can extend the loan once, by email. An extension is not possible if another
member is waiting for the tool. Late tools cost 2 euros a day, but you pay nothing if you tell us about the delay
before the loan ends.

Return tools clean, because the next member may collect them the same day.
```

Hardly a sentence changed. Each paragraph now answers one question: what can I borrow, what if I need it for longer, and
how do I return it? Each limit follows its rule, and the first sentences do the work of the bold labels.

## Write paragraphs that hold together

The first sentence of a paragraph shows which question it answers. Make the thing itself the subject, and let it do
something: "A loan lasts one week", not "There are some points to consider about loans". To check this, read only the
first sentences of the text. If they do not show what it covers, rewrite them or move the points. A bold label is no
substitute in text for people. Keep bold for a specific emphasis, such as a warning.

A rule stays together with its reason, its example, and its limit. Give the limit its own sentence right after the rule:
"A reservation holds your seat for 15 minutes. It does not hold the price." Look for words such as "only", "except", and
"not". If such a sentence limits a rule in another paragraph, move it there.

Each sentence builds on what the reader has just read. Look at how it begins. It should pick up something from the
sentence before, or say how the two relate, with a word such as "so", "but", or "then". If it does neither, change the
order, add the missing link, or start a new paragraph. Write "because" only where the source supports it.

These sentences are all correct, but the reader has to connect them alone:

```text
Swifts nest in gaps under roofs. Renovations often close these gaps. Swifts return to the same nest every year.
Nest boxes are a replacement. The birds arrive in early May. Boxes should be up by the end of April. They must hang
at least five metres high. Swifts drop from the nest to start flying.
```

Here the writer, who knows how the facts relate, has connected them:

```text
Swifts nest in gaps under roofs, and they return to the same nest every year. Renovations often close these gaps,
but a nest box can replace them. Put it up by the end of April, because the birds arrive in early May. It must hang
at least five metres high, because swifts drop from the nest to start flying.
```

Use a list for separate items that the reader counts, compares, or looks up. Keep ideas that explain each other in
sentences, because a list drops the words that connect them. The content decides the shape: a paragraph can have one
sentence or seven, and a text needs no introduction, summary, or set of three points unless its reader does.

## Keep an order that is given

A story, an argument, a contract, and a format that a tool reads each have an order of their own. Keep it. The
conclusion of an argument rests on the steps before it, other documents may cite a clause by its number, and a tool may
expect its fields in one order. Improve the first sentences, links, and words within each part. If the order itself
seems wrong, tell the user and move nothing. In a new argument, let each step use only what the reader has already read.

## Sound like a colleague who explains something

Use the words that you would say to a colleague across the table, and that a reader with English as a second language
knows. Write "use", not "utilize", and "the office checks the form", not "verification of the form is carried out". Keep
a technical term that the field uses, and explain it once if this reader may not know it. Call one thing by one name,
because a second name looks like a second thing.

Write complete sentences, and let their length vary. About 20 words for an instruction and 25 for an explanation is a
guide, and good sentences can be longer. Split a sentence when it holds two separate ideas, not because of its length.
If a passage sounds choppy, join the sentences that belong together.

Start with the content, and cut noise. Noise is a statement that gives the reader nothing new where they meet it, such
as a sentence that announces the next one, repeats the heading, or tells how you checked a fact. To find it, ask what
the reader would miss without the sentence. The greeting and the warmth of a message to a person are not noise.

Use "they" for a person whose pronouns you do not know, and never guess them from a name.

Punctuation follows the language of the text. In English, write no em dash. Use a full stop, a comma, or the word that
names the relation. In another language, follow its own rules.

If the user wants a certain voice, work from a sample, and ask for one if it is missing. The sample then decides on
tone, words, and sentence length. Take its manner, not its facts, and still write no em dash in English.

## Improve an existing text

If the request includes the grouping, read the whole text first, and then group its points as described in "Group the
ideas before you write". Repair what the move has broken, such as an "it" or "as mentioned above" that now points
nowhere. Leave sentences that work as they are.

To shorten a text, cut the noise and say repeated points once. Never cut a condition, an exception, or a source to save
words, because the text is then wrong and not only shorter. If it is still too long, tell the user which content could
go, and let them choose.

After every edit, compare the old text with the new one, point by point, and put back what got lost.

If the user asks for a review, read and follow `references/reviewing-text.md`. It has the form of the report.

## The reader-ready pass

Read each finished text once from start to end, as the reader that you settled on. This is the reader-ready pass, and
even a commit message gets it. The text is ready when all of these are true:

1. After one reading, you can say what the reader should know or do.
2. Each paragraph keeps to the question that its first sentence opens.
3. Each limit stands with its rule, and no point sits among others that serve another purpose.
4. Every name, abbreviation, and "it" is clear to somebody who was not there.
5. Every fact matches the source, and an edit has lost none.
6. No mark of AI writing is left: an em dash in English, a bold label that opens a paragraph, a run-up such as "It is
   worth noting", a "not just X, but Y" that answers nobody, a third item added for rhythm, a last sentence that repeats
   the paragraph, or a leftover from the chat.

If a point fails, repair it, and read that paragraph again with its neighbours. In an edit, repair only what the request
covers, and report the rest. Then deliver the text. Add only what the user needs to know, such as a gap, an assumption,
or an offer to regroup.
