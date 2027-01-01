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
and leave code, commands, and link targets alone unless the user asks for a change.

The source itself can fall short. A claim such as "much faster" or "robust" needs the fact behind it. If there is none,
leave the claim out of a new text. In an edit, keep it and ask the user. Look for gaps too, and ask what the reader
could do wrong because of them. A recall notice that does not say which years are affected can leave a dangerous heater
in use. Tell the user what is missing or contradictory, with the worst consequence first, and never fill the gap
yourself.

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
Points with the same answer belong together, even if they came up at different times or look like different topics. In
the rules for borrowing tools, the late fee and the way to extend a loan are two topics, but both help a reader who
needs a tool for longer.

Put the groups in the order in which the reader needs them. A guide follows the steps of the task, and a page to look
things up in starts with what is needed most. A message starts with the news or the question, but a request comes after
the facts that explain it. Inside a group, the main rule comes first, and special cases follow.

A point that fits no group tells you something. Either this reader does not need it, or a group is missing. Leave an
unneeded point out of a new text. In an existing text, drop it only if the user agrees. Do not park such points under a
heading such as "General" or "Notes", because nobody knows when to look there.

In this note for a pottery workshop, two subjects take turns, and the reader has to sort them:

```text
The kiln needs six hours to reach its full heat. Fresh glaze needs a day to dry. The kiln then cools until the next
morning. Damp glaze can make a pot burst in the kiln. Pots crack if the kiln is opened above 60 degrees.
```

The better version first says what to do before the firing, and then when to open the kiln:

```text
Let fresh glaze dry for a day before you fire a pot, because damp glaze can make the pot burst in the kiln.

The kiln needs six hours to reach its full heat, and then it cools until the next morning. Open it only once it has
cooled to 60 degrees, because the pots would otherwise crack.
```

Each rule now stands beside its reason. The first paragraph ends on the kiln, and the second picks it up from there.

### Short texts

A text of a few sentences needs no outline, no headings, and often only one paragraph. Decide which question it answers,
and put its sentences in order, not in the order in which you remember the points. This commit message goes from the
problem to its cause, the change, and what stays the same:

```text
Write order exports one row at a time

The export failed for large shops, because the server loaded all orders first and ran out of memory. It now
writes one row at a time, and a new test does this with 50,000 orders. The file size is still limited to 2 GB.
```

### Messages that ask for something

Let the reader know why a request matters before you make it. Say what happened, what problem that causes, why the
obvious way out is not good enough, what you ask for, and by when. If a second request depends on the first, say how.
Leave out a step that the source does not support. One paragraph with all of this is too dense, so give the steps short
paragraphs of their own. If you have several questions that each need an answer, number them.

```text
Hello Imke,

The printer will deliver our programmes on 10 May instead of 3 May. The street fair is on 8 May, so we would have
none to hand out.

Our own copier prints only in black and white, and the map of the stalls needs its colours.

Could you ask the copy shop what 400 colour copies cost? If it is less than 300 euros, please order them at once.

The shop needs the order by Thursday, 29 April, to finish before the fair.

Thank you,
Davi
```

### Texts of several paragraphs

Open with what the text is about and what the reader gets from it, and then deliver what the title and the opening
promise. The opening stands right under the title and needs no heading such as "Overview".

After that, each paragraph answers one question. Add headings when readers will look for single parts, which is usual
from about a page. Then list the sections before you write, each with the one purpose that it serves for the reader.
Merge two sections with the same purpose, and split a section that has two. Let the heading say what the section is for,
such as "If you need a tool for longer" instead of "Further information".

Before you write or regroup a text with several sections, read `references/worked-examples.md`. It shows two regrouped
pages, an argument that keeps its order, and three good texts with different shapes.

## Write paragraphs that hold together

The first sentence of a paragraph shows which question it answers. Make the thing itself the subject, and let it do
something: "A loan lasts one week", not "There are some points to consider about loans". To check this, read only the
first sentences of the text. If they do not show what it covers, rewrite them or move the points.

A rule stays together with its reason, its example, and its limit. Give the limit its own sentence right after the rule:
"A reservation holds your seat for 15 minutes. It does not hold the price." Look for words such as "only", "except", and
"not". If such a sentence limits a rule in another paragraph, move it there.

A limit that costs the reader something if they miss it, such as money or data, also has to stand out: "**If you cancel
after 1 June, you lose your deposit.**" Keep bold for an emphasis like this. Where bold does not show, give the limit a
short paragraph of its own. In text for people, do not open paragraphs with bold labels. A good first sentence does
their work, and too much bold hides the limit that matters.

Each sentence builds on what the reader has just read. Look at how it begins. It should pick up something from the
sentence before, or say how the two relate, with a word such as "so", "but", or "then". If it does neither, change the
order, add the missing link, or start a new paragraph. Write "because" only where the source supports it. Links come
more easily when a sentence keeps one subject and, where that sounds natural, ends on the concrete word that matters.
The next sentence can then pick up that word.

In an explanation or an argument, the paragraphs build on each other in the same way. Imagine that two of them change
places. If that does no harm, the thread is missing, so let each one start from what the last one has shown. This check
does not fit a page to look things up in, because its parts are read alone.

Use a list for separate items that the reader counts, compares, or looks up. Keep ideas that explain each other in
sentences, because a list drops the words that connect them. In both, give items in a row the same grammatical form. The
content decides the shape: a paragraph can have one sentence or seven, and a text needs no long introduction, summary,
or set of three points unless its reader does.

## Keep an order that is given

A story, an argument, a contract, and a format that a tool reads each have an order of their own. Keep it. The
conclusion of an argument rests on the steps before it, other documents may cite a clause by its number, and a tool may
expect its fields in one order. Improve the first sentences, links, and words within each part. If the order itself
seems wrong, tell the user and move nothing. In a new argument, let each step use only what the reader has already read.

## Sound like a colleague who explains something

Speak to the reader directly and briefly, above all on a page that says what they may and must do. When you write about
a problem, say what they can do about it. Name who does what. The passive is right when the thing concerned is the news,
or when nobody needs to know who acted: "Your parcel was delivered at 9:40." In another language, use the directness and
the form of address that its readers expect.

| Worse | Better | Why it is better |
| -- | -- | -- |
| Food is not allowed in the reading room, and you need to put bags in a locker. Photography is permitted. | Do not bring food into the reading room, and put your bag in a locker. You may take photos. | The rules speak to the reader |
| Your booking could not be completed due to an expired membership (30 June). Renewal is possible under "Account". | Your booking failed, because your membership ended on 30 June. Renew it under "Account", and then book again. | It tells the reader what to do about the problem |
| Following review by the housing office, a decision on your application will be communicated within two weeks. | The housing office reviews your application and tells you its decision within two weeks. | The office acts, and stays the subject to the end |
| The new importer is much faster and more robust, and reads 10,000 rows in 4 seconds instead of 31. | The new importer reads 10,000 rows in 4 seconds. The old one took 31. | The numbers replace "much faster". Nothing supports "robust", so a new text leaves it out |
| It could be argued that the new route seems to be quieter, although we basically only counted the cars on one day. | The new route seems quieter, but we counted the cars on only one day. | Empty hedges go, and the real doubt stays |
| A booking cannot be cancelled unless the key has not yet been collected. | You can cancel a booking until you collect the key. | Positive wording, or one "not", is easier than two |
| The budget freeze has put the new playground on ice, and the ball is now in the council's court. | The new playground has to wait because of the budget freeze. The council has to act next. | Literal words leave nothing to guess |

Use the words that you would say to a colleague across the table, and that a reader with English as a second language
knows. Write "use", not "utilize", and avoid figurative phrases and clichés. Keep a technical term or an abbreviation
that the field uses, and explain it once if this reader may not know it.

Call one thing by one name, because a second name looks like a second thing. Name things of one kind in the same way,
too. If two rooms are called "Ash" and "Birch", and the third is only "the meeting room", a reader may take it for one
of the two. Use its name as well, and ask the user if the source does not give it.

Write complete sentences, and let their length vary. About 20 words for an instruction and 25 for an explanation is a
guide, and good sentences can be longer. Split a sentence when it holds two separate ideas, not because of its length.
If a passage sounds choppy, join the sentences that belong together.

Start with the content, and cut noise. Noise is a statement that gives the reader nothing new where they meet it, such
as a sentence that announces the next one, repeats the heading, or tells how you checked a fact. To find it, ask what
the reader would miss without the sentence. A fact that comes twice is not noise if it has a different job the second
time. In the message to Imke, the fair first causes the problem and then explains the deadline. The greeting and the
warmth of a message to a person are not noise either.

Use "they" for a person whose pronouns you do not know, and never guess them from a name.

Punctuation follows the language of the text. In English, write no em dash. Use a full stop, a comma, or the word that
names the relation. In another language, follow its own rules.

If the user wants a certain voice, work from a sample, and ask for one if it is missing. The sample then decides on
tone, words, and sentence length. Take its manner, not its facts, and still write no em dash in English.

## Improve an existing text

If the request includes the grouping, read the whole text first, and then group its points as described in "Group the
ideas before you write". Repair what the move has broken, such as an "it" or "as mentioned above" that now points
nowhere. Leave sentences that work as they are.

To shorten a text, cut the noise, and say a point once if its repetition has no job of its own. Never cut a condition,
an exception, or a source to save words, because the text is then wrong and not only shorter. Short is not the same as
clear either, so keep the detail that says which thing or which date is meant: "Bring the blue form on Friday, 12 March"
does not become "Bring the form on Friday". If the text is still too long, tell the user which content could go, and let
them choose.

Many small edits can leave a passage choppy and disjointed. Then write that passage anew from its points, as far as the
request allows. After every edit, compare the old text with the new one, point by point, and put back what got lost.

If the user asks for a review, read and follow `references/reviewing-text.md`. It has the form of the report.

## The reader-ready pass

Read each finished text once from start to end, as the reader that you settled on. This is the reader-ready pass, and
even a commit message gets it. The text is ready when all of these are true:

1. After one reading, you can say what the reader should know or do, and the text has kept what its title and opening
   promise.
2. Each paragraph keeps to the question that its first sentence opens.
3. Each limit stands with its rule, a costly one stands out, and no point sits among others that serve another purpose.
4. Every name, abbreviation, and "it" is clear to somebody who was not there, and things of one kind are named alike.
5. Every fact matches the source, an edit has lost none, and you have noted each gap that could lead the reader to a
   mistake.
6. No mark of AI writing is left: an em dash in English, a bold label that opens a paragraph, a run-up such as "It is
   worth noting", a question that the text answers itself, such as "The result?", a "not just X, but Y" that answers
   nobody, a third item added for rhythm, a last sentence that repeats the paragraph, or a leftover from the chat.

If a point fails, repair it, and read that paragraph again with its neighbours. In an edit, repair only what the request
covers, and report the rest. Then deliver the text. Add only what the user needs to know, such as a gap, an assumption,
or an offer to regroup.
