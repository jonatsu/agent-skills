# The job of `plain-language-writing`

## Agreed job

`plain-language-writing` helps an agent write text for people that is easy and pleasant to read, and improve text that is
not. It covers documents, commit messages, issues, and messages to people.

- It starts with the reader: who they are, what they know already, and what they should know or do afterwards.
- It groups before it polishes. A paragraph answers one question, and its first sentence says which. A rule, its reason,
  its example, and its limit stay together. A section holds what the reader needs for one purpose, in the order in which
  they need it.
- It makes the text flow. Each sentence builds on what the reader has just read.
- It sounds like a colleague who explains something: everyday words, complete sentences, no run-up, no bold starters.
- Somebody who was not there understands the text when they read it once.
- Nothing gets lost or invented, and an edit goes only as far as the user asked.

It does not decide which documents a project needs, and it does not cover instructions for agents.

## Decisions

- I want text that is easy to read and elegant. The old version has about 4,300 words, and nearly all of them repair
  single sentences. What it lacks is how ideas belong together.

- Prose for people has no bold starters, unless a specific emphasis is wanted. So the first sentence of a paragraph has
  to show what the paragraph is about.

- The limits of 20 and 25 words for a sentence become a guide. Texts that I find good go over them.

- The long lists of the marks of AI writing shrink to a short check at the end.

- The worked rewrites give way to a few good texts, and to pairs of before and after about grouping.

- These old jobs stay, most of them shorter:

  - writing, editing, shortening, and reviewing prose in any language
  - keeping every claim, number, condition, and quotation
  - doing only what was asked, so that a review reports and does not rewrite
  - reading the text as somebody who was not there
  - everyday words that a reader with English as a second language follows
  - cutting noise, and no em dash
  - matching a voice from a sample
  - "they" for a person whose pronouns are not known
  - the plain language standard ISO 24495-1 as the aim, without teaching the standard

- The skill covers the common core that lets an agent write a decent text to work on from there. Good writing depends
  heavily on its context, and no skill covers every case. What one kind of text needs, such as safety instructions, is
  handled separately.

- The tone is relaxed and matter-of-fact, the way an experienced person explains something to a colleague they respect.
  Formal texts keep their own tone. I took this over from my global writing rules, together with two smaller points: the
  meaning comes before an internal key, and a lasting text names a group instead of counting it.

- Every limit stands out, mostly by its place and a sentence of its own. Bold is for the few that do harm, because bold
  everywhere hides them. Bold on plain labels is pointless.

- A text states each fact once. Repeating one easily scatters the facts, figures, and reasons that belong together. Two
  exceptions came from the reviews: the summary of a long document, and a condition without which readers who open only
  one part would do something wrong.

- A message that asks for something gives its reasons first. Otherwise, the reader has to decide before they know the
  reason, and may miss it after the deadline.

- The agent does not fill a gap in the text, such as a danger that the notes leave out. It tells the user, the worst
  consequence first.

- The heading on words and tone names no tone, because "like a colleague" could make an agent too casual where a text has
  to be formal.

- I accepted these flaws, because two repairs did not change them, and somebody who reads the text notices them quickly.
  The agent rarely asks what an unexplained phrase from the notes means. An incident sometimes stands without the rule
  behind it. Only some runs name a danger that the notes leave out.

## What grouping means

Regrouping one long text made it much easier for me to read, although almost no sentence changed. It worked like this:

1. Ask for each paragraph what the reader should do or know because of it. Paragraphs with the same answer belong
   together.
2. Group by that purpose, not by topic or by when a point was added. A section called "General" or "Notes" is a sign that
   its points have no home yet.
3. Let the heading say what the group is for.
4. Put the groups in the order in which the reader needs them: the steps of a task for a guide, the most needed first for
   a page to look things up in.
5. Inside a group, put the main rule first, and special cases after it.
6. Compare the old and the new text, so that nothing gets lost.

A short text needs no headings, and each paragraph takes one question. An argument or a story has an order of its own,
and regrouping it can break the thread. Nobody has tested yet how well this works for other texts.

## Texts that I find good

- `docs/ACCOUNT_ROUTING.md` and `docs/user-response.md` in <https://github.com/1jehuang/jcode>, at commit
  `e7ddf9c8ffd89279740ca178559c07c2f5f3d3a5`. They are easy and natural to read. Their paragraphs are strong, but some
  sections hold what does not belong together.
- The section "How to choose the right kind of review" in `skill-review`, and "1. Settle what is wanted" in
  `prompt-writing`, both at commit `2f024f0`. They are instructions for agents, so their bold starters are no model here.
