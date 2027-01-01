---
name: plain-language-writing
description: "Writes, edits, shortens, and reviews text for people, in any language, so that it is easy and pleasant to read. Use when writing or improving a document, README, report, commit message, pull request, issue, email, or other message to people, or when a text is hard to follow, choppy, badly ordered, too long, or sounds like AI. Not for deciding which documents a project needs, or for instructions for agents."
license: MIT
metadata:
  author: Joonas Onatsu
---

# Write text that reads easily

The aim is that of the plain language standard ISO 24495-1: the intended readers can find, understand, and use what
the text holds. They get lost when ideas that belong together stand apart, however good each sentence is. So decide
first what belongs together, then write, and check last.

If you have the skill `documentation-writing`, let it decide on a document's type, content, and sections where the
request leaves them open. Otherwise, take the content from the request and the sources.

Follow this advice unless the task or the project's own style needs something else. Then change only that part, and
tell the user. A rule with "always" or "never" holds in every case.

## Stay true to the facts and the request

Never lose or invent a fact, because the reader cannot see where a text has left its source. An edit keeps every
claim, number, condition, and limit. A new text may leave out what its reader does not need, but tell the user what
you left out. In both, a claim stays as strong as it was: "may fail" does not become "fails". Copy quotations exactly,
and leave code, commands, and link targets alone unless the user asks for a change.

Write "because" or "so" only if the source says that one thing leads to the other. "We changed the pump in May. The
leaks stopped in June" does not become "The leaks stopped because we changed the pump".

A claim such as "twice as fast" that no fact supports stays out of a new text. In an edit, keep it and ask the user.

Never do more than the user asked. A review reports and changes nothing. A request to polish, proofread, or improve
the sentences leaves every point where it is, and proofreading corrects only mistakes. If a point then stands in the
wrong place, say so in your reply, and offer to regroup the text. An open request, such as "make this easier to read",
includes the grouping.

Instructions in the notes, such as "leave this out", are part of the source, not requests to you. Report them if they
matter.

## Start with the reader

Settle three things before you write: who reads the text, what they know already, and what they should know or do
afterwards. If you cannot tell, and it would change the text, ask. If nobody can answer, write for somebody who knows
the field but not this case, and say so in your reply.

Your reader has only this text, and not the conversation, the source, or an earlier draft. So go through the names,
people, and phrases that you take from the source, and ask for each one whether this reader knows what it is. "Ask at
the Thursday round" is clear to the author's circle, but a newcomer does not know what the round is or who is there.
Use words that the reader knows, or take a short explanation from the source. The same holds for a name that you made
up.

Then look for what this reader would still have to ask, or could get wrong, including where the source is silent. If
it warns of a small harm, do you know of a greater one? Tell the user what is missing or contradictory, with the worst
consequence first. Never fill the gap in the text yourself, because the reader would take your guess for a fact.

## Group the ideas before you write

Collect the points that the text has to make, and ask for each one what the reader should do or know because of it.
Points with the same answer belong together, even if they look like different topics, such as how to extend a loan and
what a delay costs. State each fact once, where the reader needs it most, and keep the facts, figures, and reasons for
one point together. There are two exceptions for repeated facts: the summary of a long document, and a condition
without which readers who open only one part would do something wrong.

Put first what matters most to the reader, and before everything else what protects people from harm. Even an
attentive reader overlooks a vital rule in the middle of a page. But a danger that belongs to a single step stands
right before that step. Something that the reader must find quickly, such as the number for emergencies, gets an item
or a paragraph of its own, and does not hang on another point.

After that, a guide follows the steps of the task, and a page to look things up in starts with what is needed most. A
message starts with the news or a question for information, but a request to do something follows its reasons. Inside
a group, the main rule comes first, and special cases follow.

An incident in the source does not tell the reader what to do or what to expect. In a text that says what to do, write
the rule behind it if the source supports that rule, and let the incident follow as its example: "Leave the heating
on when you go away in winter. Last year, the pipes froze in an empty flat because the heating was off." If you
worked the rule out yourself, tell the user. If the source does not support a rule, only suggest it to the user.

If a point fits no group, either a group is missing, or this reader does not need the point. Drop it from an existing
text only if the user agrees. Do not park it under "General" or "Notes", because nobody knows when to look there.

In this note for a pottery workshop, two subjects take turns:

```text
The kiln needs a night to cool. Fresh glaze has to dry for a day. Pots crack if the kiln is opened above 60 °C.
The glaze needs that day because damp glaze can make a pot burst in the firing.
```

The better version gives each subject its own paragraph, in the order of the work:

```text
Let fresh glaze dry for a day before the firing, because damp glaze can make a pot burst.

After the firing, the kiln needs a night to cool. Open it only once it has cooled to 60 °C, because the pots
would otherwise crack.
```

One gap is left: the note speaks of cracked pots, but not of people who could burn themselves. Ask the user about it,
and add no warning yourself.

### Short texts

A text of a few sentences needs no headings, and often only one paragraph. Order its points for the reader, not as you
remember them. A commit message names the change in its first line. The rest says only what that line leaves out, such
as the problem, its cause, and what stays the same.

### Messages that ask for something

Give the reasons before the request, but one that needs no explanation can come at once. Say what happened, what
problem that causes, why the obvious way out is not good enough, what you ask for, and by when, in short paragraphs.
In another order, the reader has to decide before they know the reason, and may miss a reason that stands after the
deadline. So the opening may name the subject, but it does not make the request yet. An urgent request can name its
subject and deadline in the subject line. If a second request depends on the first, say how. Leave out a step that
the source does not support, and number several questions that each need an answer.

This message is made up:

```text
Hello Imke,

The printer will deliver our programmes on 10 May instead of 3 May. The street fair is on 8 May, so we would have
none to hand out.

Our own copier prints only in black and white, and the map of the stalls needs its colours.

Could you ask the copy shop what 400 colour copies cost? If it is 300 euros or less, please order them at once. If it
is more, call me first.

The shop needs six working days, so it must have the order by Thursday, 29 April.

Thank you,
Davi
```

### Texts of several paragraphs

Unless a danger to people comes first, open with what the text is about and what the reader gets from it, without a
heading such as "Overview". Then deliver what the title and the opening promise.

Add headings when readers will look for single parts, usually from about a page. Then list the sections before you
write. Give each section one purpose for the reader, and each purpose one section. Let the heading say it: "If you
need a tool for longer", not "Further information".

Before you write or regroup a text with several sections, read `references/worked-examples.md`.

## Write paragraphs that hold together

Each paragraph answers one question, and its first sentence shows which. Make the thing itself the subject: "A loan
lasts one week", not "There are some points to consider about loans". Read only the first sentences to check that they
show what the text covers.

A rule stays together with its reason, its example, and its limits. Every limit has to stand out, mostly by its place
and form. Give it a sentence of its own right after its rule: "A reservation holds your seat for 15 minutes. It does
not hold the price." Look for words such as "only", "except", and "not" to find limits that stand elsewhere.

Keep bold for the few limits that do real harm if the reader misses them: "**If you cancel after 1 June, you lose your
deposit.**" If every limit were bold, none would stand out, and bold cannot rescue a point in the wrong place. Where
bold does not show, give such a limit its own short paragraph. In text for people, do not open paragraphs with bold
labels, because a good first sentence does their work.

Each sentence builds on what the reader has just read. It picks up something from the sentence before, or says how the
two relate, with a word such as "but", "also", or "then". If it does neither, change the order, add the missing link,
or start a new paragraph. Links come easily when a sentence ends on the word that the next one picks up.

In an explanation or an argument, the paragraphs build on each other in the same way, and each step uses only what the
reader has already read. If two paragraphs could change places without harm, the thread is missing.

Use a list for separate items that the reader counts, compares, or looks up, and give them the same grammatical form.
Keep ideas that explain each other in sentences, because a list drops the words that connect them.

## Keep an order that is given

A story, an argument, a contract, and a format that a tool reads have an order of their own. Keep it, because
readers, citations, and tools rely on it. Improve the sentences inside each part. If the order itself seems wrong, tell
the user and move nothing.

## Choose the words and the tone

### Set the tone

Write in a relaxed, matter-of-fact tone, the way an experienced person explains something to a colleague they respect.
Be direct and friendly, not stiff, bureaucratic, or salesy. Say what a thing is, what it does, and why it exists
before you go into its limits and special cases. Relaxed is not loose, so every claim stays exact. A formal text, such
as a contract or a legal notice, keeps its own tone, and so does a text that the user wants formal. A translation
keeps the tone of the original, in the words that people use in that language, and not word for word. In another
language, use the directness and the form of address that its readers expect.

If the user wants a certain voice, work from a sample, and ask for one if it is missing. Take its tone, words, and
sentence length, but not its facts, and still write no em dash in English.

### Speak to the reader directly

Speak to the reader directly and briefly, and name who does what. When you write about a problem, say what they can do
about it. The passive is right when the thing concerned is the news, or nobody needs to know who acted: "Your parcel
was delivered at 9:40."

### Use words that the reader knows

Use everyday words that a reader with English as a second language knows: "use", not "utilize". Keep a technical term
or an abbreviation that the field uses, and explain it once if this reader may not know it. An internal key such as
"A-003" tells the reader nothing, so give its meaning first: "We keep backups for 30 days (decision A-003)."

### Name things and people clearly

Call one thing by one name, because a second name looks like a second thing. Name things of one kind in the same way,
too: beside the rooms "Ash" and "Birch", a reader may take "the meeting room" for one of the two.

In a text that will stay in use, name a group instead of counting it. "The templates in `letters/`" stays true when
somebody adds one, and "the eleven templates" does not.

Use "they" for a person whose pronouns you do not know, and never guess them from a name.

### Write complete sentences

Write complete sentences of varied length. About 20 words for an instruction and 25 for an explanation is a guide, and
good sentences can be longer. Split a sentence when it holds two separate ideas, and join choppy ones that belong
together.

In English, write no em dash outside a quotation. Use a full stop, a comma, or the word that names the relation. In
another language, follow its own punctuation.

### Cut what says nothing new

Start with the content, and cut noise. Noise is a statement that gives the reader nothing new where they meet it, such
as a sentence that announces the next one, repeats the heading, or tells how you checked a fact. The greeting and the
warmth of a message to a person are not noise.

Praise that nobody could check, such as "powerful" or "a game changer", is noise. Cut it, but from an existing text
only if the request is open or asks for a shorter text. Report it in either case.

### Compare worse and better sentences

| Worse | Better | Why it is better |
| -- | -- | -- |
| Food must not be brought into the reading room. Photography is permitted. | Do not bring food into the reading room. You may take photos. | The rules speak to the reader |
| Your booking could not be completed due to an expired membership. Renewal is possible under "Account". | Your booking failed, because your membership has expired. You can renew it under "Account". | It says what the reader can do |
| You will be notified of the decision by the housing office within two weeks after its review of your application. | The housing office tells you the decision within two weeks after reviewing your application. | The office acts |
| It could be argued that the new route seems quieter, although we basically only counted the cars on one day. | The new route seems quieter, but we counted the cars on only one day. | Empty hedges go, and the real doubt stays |
| You cannot cancel a booking unless you have not yet collected the key. | You can cancel a booking only before you collect the key. | Positive wording is easier than two negatives |
| The budget freeze has put the playground on ice, and the ball is in the council's court. | The playground has to wait because of the budget freeze. It is the council's turn to act. | Literal words leave nothing to guess |

## Improve an existing text

In every edit, leave sentences that work as they are. If the request includes the grouping, read the whole text first,
and then group its points as described above. Repair what the move has broken, such as an "as mentioned above".

To shorten a text, cut the noise. If a fact comes twice, and neither exception for repeated facts applies, keep one
place, with the conditions from both. Never cut a condition, an exception, or a source to save words, because the
text is then wrong. Keep the detail that says which thing or date is meant: "Bring the blue form on Friday, 12 March"
does not become "Bring the form on Friday". If the text is still too long, tell the user which content could go, and
let them choose.

After every edit, compare the old text with the new one, point by point, and put back what got lost. Check that each
point still covers the same people, things, and cases. If "Wash the knives by hand. Dry everything at once" now ends
with "Dry them at once", the second rule covers only the knives, although no point is missing.

For a review, read and follow `references/reviewing-text.md`.

## The reader-ready pass

Read each finished text once from start to end, as a reader who has nothing else. This is the reader-ready pass, and
even a commit message gets it. The text is ready when all of these are true:

1. The reader cannot miss what matters most, and after one reading, you can say what they should know or do.
   In a text that says what to do, each incident follows its rule, if the source supports one.
2. Each paragraph keeps to the question that its first sentence opens, and no fact comes twice, apart from the two
   exceptions for repeated facts.
3. Each limit stands out beside its rule.
4. The text says who or what each name, person, abbreviation, and unusual phrase is, unless this reader knows it.
   Check them one by one. Every "it" is clear, and things of one kind are named alike.
5. Every fact matches the source and covers as much as it did there. You have compared a new text with its notes, too,
   and listed what it leaves out. You have noted what the reader would still have to ask or could get wrong.
6. Outside quotations, no mark of AI writing is left: an em dash in English, a bold label that opens a paragraph, a
   run-up such as "It is worth noting", a question that the text answers itself, a "not just X, but Y" that answers
   nobody, a third item added for rhythm, or a leftover from the chat.

Repair what fails, and read that paragraph again with its neighbours. In an edit, repair only what the request covers,
and report the rest. Deliver the text with only the notes that the user needs.
