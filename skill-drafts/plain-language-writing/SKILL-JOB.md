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

## Open work

- **Next step:** I read the fifth version and say whether it is finished. Then follows the switch described below.

- **The last 3 runs,** with the fifth version on Sonnet: a request comes once and after its reasons, and empty praise goes
  from an open edit. Known flaws, in spite of two repairs: no run asked what an unexplained phrase from the notes means,
  an incident still stood without its rule, and only some runs name a danger that the notes leave out.

- **The two reviews are done,** both of the same version. They call the main idea sound. One repair took in what would
  change a fact or mislead an agent: pairs in the table that changed a duty or a deadline, points that disappear from a
  new text without a word, rules made up from an incident, praise cut from a text that was only to be polished, a warning
  far from its step, and overlapping verdicts in a review report.

- **Not taken from the reviews:** an argument that is badly ordered itself still keeps its order, and the agent tells me.
  A missing fact does not stop the delivery of a text, because the agent reports it first.

- **I accepted the three texts of the third version:** each is good enough to work on. A small repair after them, and the
  one after the reviews, have not run in a test yet. No runs are left. The small one:

  - A request no longer stands in the opening, before its reasons.
  - Empty praise goes, also in an edit. A claim that somebody could check stays, and the agent asks.
  - The rule comes before the incident, with an example that shows both.
  - The agent goes through the names, people, and phrases of the source one by one.
  - Something that the reader must find quickly gets an item of its own. I missed this where the place of a fire
    extinguisher hung on another rule.

- **Sources are complete:** I asked to work the two articles below into the draft, and a clean session did that together
  with all my comments. The draft now has pairs of worse and better, a part on messages that ask for something, and one
  on missing facts.

- **Second round, 9 runs:** a guide from loose notes with a missing fact that can do harm, a request with scattered
  reasons, and a tiring page for a reception, each on Sonnet with the old skill and the new one. The first two also run
  on Terra, and a request only to polish sentences runs on Haiku.

- **What the second round showed,** without the pairs that I compare: all 9 runs finished. Terra put a reason after the
  request that it supports, and stated as a cause what the notes only put side by side. Haiku left the order alone and
  offered to regroup, but a new "them" narrowed a rule about all tools to the motor tools.

- **My choice, without knowing the versions:** the new skill won for the regrouped page, and the old one for the help page
  and the email.

- **What the first round showed:** all 12 runs finished, and the new skill lost no fact. Terra grouped both pages well.
  Haiku polished only the sentences, left the order alone, and offered to split the badly grouped part. On Sonnet, the
  texts of all three versions are good, so the tasks may be too easy to show a clear difference.

- **Done:** the job, this record, and the first version by a clean session. It covers each part of the job.

- **First round, 12 runs:** a help page and an email from loose notes, and a badly grouped page that should become easier
  to read, each on Sonnet with no skill, the old one, and the new one. The help page and the regrouped page also run on
  Terra with the new skill. On Haiku, a request only to polish sentences shows whether the skill leaves the order alone.

- **Test runs left:** 0 of 24 after the three texts, in Claude Code and Codex, each with an everyday and a weaker
  model. I pick the best text without knowing which version wrote it.

- **Reviews:** one by Claude and one by Codex, both done.

- **Repair rounds used:** 1 of 2. The change from my comments and sources came before the reviews, so it
  does not count.

- **Comments of the user,** all of them in the third version. From the second version:

  - Every limitation or constraint has to stand out, not only one that costs the reader something.
  - Say each fact once. My email names the church hall twice, but that is one example, and I did not think it through. A
    second mention with a slightly different job rarely bothers anybody, but the skill should steer away from it. It
    easily leads to needless repetition, or scatters the important facts, figures, and reasons.

  From the second choice, on a page about laser cutters. Only the general point behind these belongs in the skill: a text
  can hold every fact of its source and still leave its reader with a question or in danger.

  - "The evening with Ruth" came from the notes, and no text says what it is. Nobody noticed.
  - The text says that PVC harms the machine, but not that its fumes harm people.
  - "Ask Ruth" does not say who Ruth is, or whom to ask when Ruth is away.
  - I overlooked the rule never to leave a laser alone, and the place of the fire extinguisher, where they stood in the
    middle of the page. What protects people comes first.
  - The text tells that a member had to pay 740 euros last year, but not the rule behind it: whoever breaks a machine
    because they ignore the instructions pays for the repair. The incident is only the example.

  From my first choice:

  - A limit that costs the reader something if they miss it has to stand out, for example in bold. I overlooked "files
    over 5 GB are left out" in the middle of a paragraph, although the text had it.
  - The facts that support a request come right before it, so that the reader knows why it matters before they are asked.
    In the email, I overlooked them after the deadline. My own version runs: event, problem, why the other way out is
    not good enough, request, second request, deadline.
  - Say how a second request depends on the first: "If the heating issue can be sorted out, we would also need …".
  - A page says at the start what it is about. A heading right under the title, or for a few sentences that belong to the
    introduction, is needless.
  - Bold on plain labels such as "Database" is pointless.
  - In the email that I chose, each step has a short paragraph, and the two questions are numbered.
  - Rules and instructions speak to the reader, briefly: "Don't smoke in the car", and "Sign up with Ines" instead of "and
    you sign up for it with Ines". A page that tells people what they may and must do needs this most.
  - Ask how somebody who reads quickly could get it wrong. Two cars had names, and the third was only "a van", so a reader
    could take one of the named cars for the van. Name things of one kind in the same way.
  - Ask what the reader could do wrong because a fact is missing. Nothing said which fuel the cars use. The agent must not
    invent it, but has to report it, and put the gap with the worst result first.

  I also send more sources. From
  [the prose guidelines of David Randall](https://www.nas.org/blogs/article/twenty-five-guidelines-for-writing-prose/):

  - Paragraphs of an explanation or an argument that can change places without harm have no thread.
  - Keep the same subject through a sentence, and end it on the concrete word that matters.
  - Name who does what, and show a quality with a fact instead of an adjective.
  - A text delivers what its title and opening promise.

  From [WebAIM's guidelines](https://webaim.org/techniques/writing/), which I find especially good because of their
  concrete pairs of worse and better. Their text is under copyright, so the examples have to be our own:

  - Show rules for sentences with short pairs of worse and better too, not only the grouping with long ones.
  - A short example can show two subjects that take turns sentence by sentence, and then stand apart.
  - Tell the reader directly what to do, and after a problem, what they can do about it.
  - Short is not the same as clear. Keep the detail that the reader needs.
  - Say things positively, or with one "not". Give items in a row the same form.
  - The passive is right if the thing concerned is the news.
  - Cut a hedge that says nothing, and keep a real doubt.
  - If many small edits have made a passage choppy, write it anew.

- **When the new version replaces the old one:**

  - The sentence limits also stand in `documentation-architecture` and `session-handoff`, and
    `tests/test_writing_sentence_limits.py` keeps them in step. They become a guide there too.
  - `documentation-writing` and `repo-community-docs` cannot work without this skill, so check that it still gives them
    what they need.
  - Other skills name parts of this one: "the reader-ready pass" in many of them, its "sentence rules" in
    `documentation-writing`, and the "deletion test" in `git-commits-and-recovery`. Check each of these names.
  - My global writing rules repeat many of the old rules. Changing those is separate work.
