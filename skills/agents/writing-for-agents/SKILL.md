---
name: writing-for-agents
description: "Writes and changes standing instructions for agents: AGENTS.md, CLAUDE.md, rule files, subagent definitions, and system prompts. Use when adding, rewording, moving, or shortening such text, when the user wants agents to do something differently from now on, or when agents keep missing or misreading an instruction. Not for skills, prompts for a single task, or deciding which facts about a repository belong in its AGENTS.md and whether they are still true."
license: MIT
metadata:
  author: Joonas Onatsu
---

# Write instructions for agents

This skill is for text that agents get again in many sessions. Below, "the agent" is the one that will read your text.
It has not seen this conversation, and it does not know what went wrong before.

The skill covers how each instruction is worded, where it stands, and what to leave out. It does not cover skills,
prompts for one task, or which facts belong in a repository's `AGENTS.md`, where that file goes, and whether it is still
true. If you have a skill for such a part, use it for that part.

Follow the advice here unless the task needs something else. Then change only that part, and tell the user.

**Write only what the user decided or a source shows,** because later sessions follow every line as the user's decision.
Put your own ideas for more rules into your reply, not into the text. If the user leaves the content to you, as in
"write a system prompt for our help desk", write what the job needs, and list in your reply the rules that you chose.

## Before you write

1. **Read the whole text that you will change,** and the other instructions that the same agent gets, as far as you can
   open them. If one of them already covers the subject, change it there instead of adding a second rule, unless the
   user named another file or means agents that do not get this one. Then use the named file, or one that they all get.
   If some would get it twice, keep the copy with more readers, and say so. If two contradict each other and the request
   does not settle it, ask the user which one holds. If nobody can answer, leave both as they are, and report them.
2. **Settle three things for each instruction:** the situation, what the agent does then, and which cases are exempt.
   Ask if a fact is missing that only the user knows, such as an amount or a permission. If nobody can answer, keep the
   user's own words at that place, and propose a value in your reply.
3. **If the request comes from one incident, write for the situation behind it.** For example, an assistant told a guest
   from memory that the lentil soup has no gluten, and it does:
   - Too narrow: "Do not say that the lentil soup is free of gluten."
   - Too wide: "Never answer questions about ingredients."
   - Right: "Answer questions about allergens only from `allergens.csv`. If a dish is not in it, say that you do not
     know, and offer to ask the kitchen."

**For a subagent definition or a system prompt,** also read `references/subagents-and-system-prompts.md` now. It lists
what such a text must settle, with an example of each.

## Decide what to leave out

Ask about each sentence that you add: "What would the agent do wrong without it?" If you have no answer, leave it out,
because it takes attention from the others. This is usually too much:

- **What agents do anyway,** unless the user asked for it: "Write friendly and correct answers."
- **What the agent finds where it looks anyway,** such as a list of all files or commands. Keep what nobody can look
  up: the reason for a choice, an unwritten agreement, or a trap without an error message, such as "The export skips
  members without a postcode and does not report it."
- **History:** "Since the mix-up in March, we no longer use the old price list." Write how things are: "Take prices from
  `prices.csv`."
- **A second copy of a rule for the same readers,** even a shorter one. The copies drift apart, and a summary loses
  the exceptions.
- **Passwords and keys.** Name the place where they are stored.

If something must hold every time, such as a spending limit, propose a check, a permission, or a block in the tool,
because an agent can miss any instruction. Let the message of the block name the right way.

## Word each instruction

The limits and file names in the examples stand for facts from the user. Do not invent such facts to make a vague rule
exact.

**Name a situation that the agent can see, and an action.** Words such as "carefully" or "if appropriate" name neither.

- Weak: "Be careful with large refunds."
- Better: "If a refund is over 200 euros, prepare it and leave it to the accountant. Send smaller refunds yourself."

**Keep a rule about behavior general,** not a list of cases. Name what the agent can notice in itself or the
conversation, what it does then, and where that stops.

- Weak: "Be patient." Each agent thinks that it is.
- Better: "If you are about to repeat an explanation, ask which step is unclear instead. If the learner wants only the
  solution, give it."

**Limit a ban to the exact action.** Say why, what is still allowed, and what to do instead. Agents can take a bare
"never" further than you mean, and the reason helps them with cases that you did not name.

- Weak: "Never touch the photo archive."
- Better: "Do not edit or delete scans in `archive/`, because they are the only copies. You may add new scans. Write
  corrections into `archive/notes.csv`."

**Say whether a number is a limit or a guide,** because an agent can read any number as a limit. For a limit, say what
gives way.

- Weak: "Exhibit labels: three sentences."
- Better, as a guide: "Write about three sentences for an exhibit label. Use more if visitors would otherwise
  misunderstand the object."
- Better, as a limit: "Write at most 60 words, because the printed label holds no more. If the text is too long, cut the
  history of the object first."

**Name the cases that need a question, and how the turn ends.** An agent that has misunderstood feels sure, so "if
unclear" does not stop it. "Only after approval" can also fail, because it does not say what to do until then.

- Weak: "Ask if a booking is unclear, and book only after approval."
- Better: "For a booking with outside guests or for more than one day, end your turn with the room, the dates, and the
  question whether to book. Make all other bookings without asking."

**Say when the work is done, for the whole amount.** Otherwise, the agent can stop after a part.

- Weak: "Adapt the recipes to the new oven."
- Better: "Adapt the baking time in the recipes in `recipes/`. You are done when each recipe is either changed or listed
  in your reply with the reason why it stayed the same."

**Show an example where words leave a choice open,** such as a format, a tone, or a judgement. Agents often follow
examples better than rules, but can copy a single one too closely. So give two that differ, and say what may vary.

- Weak: "Use meaningful names for the photos."
- Better: "Name each photo by place, subject, and time, such as `oslo-harbor-1962.jpg` or `unknown-wedding-1910s.jpg`.
  Write `unknown` for a missing part."

**Use complete sentences and ordinary words.** A few more words cost less than a misread instruction. Established terms
such as "root cause" are fine. Replace a term that you made up with what it means.

- Weak: "Contracts: two-pass rule, except renewals."
- Better: "Read each new contract twice, once for the dates and once for the amounts. For a renewal, read only the pages
  that changed."

**Leave out pressure,** such as capitals, "CRITICAL", or the same rule again in stronger words. It does not say what to
do, and an agent can then apply the rule where it does not fit.

## Put each instruction in the right place

- **Choose the text that the agent has when it needs the rule.** Text that loads in every session costs attention in
  every session, so keep it for what most sessions need or what prevents harm. Products differ in what they load and
  when. Look it up in the product's documentation, or tell the user that you did not check it.
- **Keep one subject together.** Put a limit or an exception directly after its rule, not into a section of its own.
- **Put a rule before the work that it governs.** If a miss does real harm, give the rule its own short paragraph before
  the steps, with its reason, because a rule inside a step is easy to miss. Do this for one or two rules in a text. More
  of them become one more list.
- **Move what only some cases need into another file.** Of a limit that prevents harm, move only the details, because
  other tasks can cause it without opening the file. The wording of the pointer decides whether the agent opens it, so
  name the case and what the file holds:
  - Weak: "See `substitutes.md` for more information."
  - Better: "Before you replace an ingredient, read `substitutes.md`. It lists the replacements that are unsafe for
    guests with allergies."

## Change existing text

- **Change only what the request needs.** Leave other lines as they are, even if you would word them differently. If one
  seems wrong or useless, tell the user, because it can have a reason that you do not see.
- **Write the new state only.** Leave out "now", "no longer", and "changed from".
- **Change every place that depends on the rule,** including examples and other files.
- **Compare the old and the new text line by line.** Each rule, condition, exception, and reason is still there, or your
  reply names it as dropped. Look closely at places where you shortened a rule or replaced it with a pointer, which is
  not enough for a limit that prevents harm. If you rewrote a whole section and can use a subagent, give it both
  versions, and ask which rules were lost or changed.

## Repair an instruction that agents miss

Do not start with stronger words, a repetition, or one more rule. First find the cause. Look at the record of a session
where it went wrong, if there is one, and answer these questions in order:

1. **Did the agent have the text at that moment?** If not, improve the pointer to it. If that fails or a miss does harm,
   move the rule into a text that the agent always has.
2. **Does another rule, an example, or the task say something else?** Settle which one holds, as "Before you write"
   says, and change the other.
3. **Can the text be read so that the agent did nothing wrong?** Reword that place, or add an example.
4. **Is it hard to notice?** Find a rule in the same text that agents do follow, and compare the two: place, length,
   situation, and action. Change what differs.
5. **Is none of this the cause?** Propose a check or a block that does not depend on the agent's attention.

Without a record, tell the user that the cause is a guess.

Example: a translation agent often ignores the glossary. The rule is the third point inside step 4, "Polish the text".

- Weak repair: "IMPORTANT: ALWAYS use the glossary!!!"
- Better repair: take the rule out of step 4, and write before the steps: "Before you translate a chapter, list the
  words in it that are in `glossary.csv`, and use the translations given there. Readers notice when a name changes
  between chapters."

The rule now comes before the work, names an action, and leaves a list that shows whether it was followed.

## Check the text and report

Read the finished text as an agent that has nothing else. For each instruction that you wrote, go through one ordinary
case and one case at its edge. Fix the text if the agent would have to guess, or would do something that the user does
not want. Check that each file, command, and tool that you name exists.

In your reply, give the new or changed text and its place, what you dropped, what you assumed, and your proposals. This
check finds unclear text, but only a trial in a fresh session shows whether agents follow it. Say that it is untried,
and offer a trial if a miss would be costly.
