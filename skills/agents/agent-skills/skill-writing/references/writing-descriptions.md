# Writing and improving a description

"Write the name and description" in `SKILL.md` has the rules for every description. This file has the method for one
that has to be good, such as in a large collection, and for improving one. "Judgement" marks advice that no source
states directly. All examples are made up.

**Contents:** What a description has to do, Find the cases that need the skill, Choose the words of the description, Set
the border to neighbouring skills, Judge the description before any test, Improve the name or description from failed
prompts, Examples of weak and better descriptions, Sources.

## What a description has to do

Where an agent shows descriptions to its model, the model decides from the name and description whether to load the
skill ([source][descriptions]). The text takes up space in every session, including those where nobody needs the skill
([source][pocock]). So name every separate case, and name each one only once.

Some agents show only names, and some shorten or drop descriptions when the list is long. The agent's file has the
details. Plan for that (judgement):

- Make the main job clear from the name alone.
- Put the main job and the main situation into the first words, because the rest can be cut without a warning.
- Do not count on a "Not for" sentence to correct a first sentence that is too wide. It stands at the end, so it is lost
  first.
- Keep the text short. Where all skills share a limited space, a short description leaves more of it for the others. In
  a large collection, look at the length of all descriptions together.

## 1. Find the cases that need the skill

A case is a situation in which a user needs this skill. Two requests belong to the same case if they differ only in
their words.

1. Collect requests that should load the skill: the real tasks you started from, earlier requests of the user, and one
   for each kind of task that the body or a reference file handles.
2. Group the requests by case. "Who is on call in June?" and "Make the June rota" are one case. "I can't do Friday
   night" is another, because a rota exists and has to change.
3. For each case, ask how the need shows when the user does not name the subject, for example through a goal, an error
   message, or a file ([source][descriptions]). If your words for the case do not cover that, add it.
4. Leave out a case that the body does not handle, or that agents already handle well without the skill (judgement).

If more than about five cases remain, some may be the same case, or the skill may cover too much (judgement). Then read
section "Signs that a skill does too much" in `references/scope-and-conflicts.md`.

## 2. Choose the words of the description

- **Start with a verb and an object that few other skills could claim.** "Plans on-call rotas" says more than "Helps
  with schedules". Verbs such as "handles", "manages", and "supports" say little (judgement).
- **Say what the user wants to achieve, not how the skill works inside** ([source][descriptions]).
- **Use one phrase for each case, without synonyms** ([source][pocock]). "Rota, roster, schedule, or shift plan" is one
  case written four times. Keep a second word only if a test shows that a model misses the case without it (judgement).
- **Prefer one situation that covers several requests** to a list of those requests, as long as no neighbouring job
  fits it too (judgement).
- **For a skill that reviews, hardens, or audits, name the situations that call for it,** such as "when asked for an
  audit" or "before a public release". Ordinary work on the same subject is not one of them (judgement).
- **Name indirect requests calmly,** as in "including when the user only asks whether a picture is okay to use".
  Descriptions that push too hard can load skills that do not help ([source][astra-post]). The [page on
  agentskills.io][descriptions] says to "err on the side of being pushy". Take over the useful half, which is to name
  more situations, and leave out the pressure (judgement).
- **Leave out what only the body needs** ([source][pocock]), such as steps, tools that the skill uses inside, and
  details of the output. Also leave out praise, such as "powerful" or "complete".

## 3. Set the border to neighbouring skills

Neighbouring skills are those that could load for the same requests. Except where a source is named, this section is
judgement. It covers only the wording. If you do not know yet which skills are neighbours, or which skill should get a
request, first read section "Find the conflicts between skills" in `references/scope-and-conflicts.md`.

1. In a large collection, read all descriptions as one list, because the agent sees them that way.
2. First make the situations in your own description more exact. If a mix-up is still likely, add the "Not for"
   sentence ([source][descriptions]). Keep it to the likely mix-ups, because it also brings the words of the other job
   into your description.
3. In that sentence, name the other job, not the other skill, because that skill can be missing on another computer. In
   a collection that is installed together, the name of the other skill may stand beside the job, as in "Not for
   reviewing a migration (`review-migration`)".
4. If the neighbour's description is the one that is too wide, write a more exact one for it. Section "Decide on the
   skill and its scope" in `SKILL.md` says when to ask before you change it. After the change, test the loading of both
   skills.

## 4. Judge the description before any test

Answer these questions with your list of cases and a few near misses, which are requests that share words with the
skill but need something else (judgement):

| Question | If the answer is no |
| -- | -- |
| Does a phrase lead to each case? | Add the case, or widen the phrase that is closest to it |
| Does every near miss stay outside? | Find the word that lets it in, and replace it with the situation that you mean |
| Is every phrase needed? Take out one at a time, and see whether a case is lost or a near miss gets in | Leave out the phrase that changes nothing |
| Is the main job clear from the first sentence alone? | Move the telling words there |
| Does the body do everything that the description promises? | Take the promise out, or tell the user what the body lacks |
| Would a user who has not seen the body understand every word? | Use the word that the user would type |

This finds weak wording. Only a test shows whether the skill loads.

## 5. Improve the name or description from failed prompts

Use this section only if a prompt has failed, or if the user wants a loading test. It also holds for a new name. Agree
on the number of runs first. Without runs, stop after section 4, and say that loading is untested.

**To check one known gap (judgement),** a small check can be enough. Before you edit, set aside one new prompt that
needs the skill and one new near miss. After the edit, try the prompt that failed, a close near miss, and the two new
prompts. Report this as a small sample. Use the steps below if you have to fix several cases, choose between versions,
or confirm a result that is close to the bar.

1. Before you choose a new name or description, bring your prompts up to 10 of each kind: prompts that need the skill,
   and near misses. Set aside about 40% of each kind, and keep both groups fixed. Do not set aside a prompt whose
   failure you have already looked at. With fewer prompts, say in your report that the sample is small.
2. Use only the failures in the remaining prompts to decide what to change. Fix the general situation behind them, and
   do not copy their words. Do not look at the failed prompts that you set aside when you write a change.
   - **The skill was missed:** add the missing situation, or widen one that is too narrow.
   - **It loaded for the wrong task:** replace topics with situations, or add one "Not for" sentence.
   - **After each change:** take out what the new wording makes unnecessary, and count the characters again, because
     descriptions tend to grow in this work ([source][descriptions]).
3. Before you compare versions, set a loading bar that fits the small group set aside, such as at least 3 of 4 prompts
   that need the skill and none of the 4 that do not (judgement). Set one for the new prompts in step 4 too. Choose the
   simplest version that meets the first bar with every model and in every agent, such as Claude Code or Codex, that you
   can test. It may not be the last one. Report each agent that you could not test.
4. Run the chosen version once on 5 to 10 new prompts in total, with some of each kind. If it misses the bar for them,
   the wording is not accepted yet. Add them to the remaining prompts, go back to step 2, and write other new prompts
   for the next check at the end.

These steps only choose the wording. To accept the skill, use the bar, and read section "Read the test results" in
`SKILL.md`. All of these runs count toward the number that the user agreed to.

Stop when section "Retest the skill and decide when to stop" in `SKILL.md` tells you to, such as after two rounds in a
row without real improvement. Then check the test prompts, which can be too easy, too hard, or in the wrong group
([source][descriptions]). Tell the user what you found. Try a completely different wording only if they agree to more
rounds.

Before you change the name, read section "Write the name and description" in `SKILL.md`. It says what to read first when
a skill already has another name.

**Example of step 2.** The skill `plan-on-call-rota` has the description "Plans on-call rotas. Use when deciding who is
on call, or when two people want to swap shifts." It was missed for the prompt "Kim is at a conference in week 30, who
takes the pager?"

- **Fitted to the prompt:** add "or when someone is at a conference or asks about the pager". The next prompt, about
  someone who is ill, fails again.
- **Better:** replace the last part with "or when a planned shift has to change". This covers the conference, the
  illness, and the swap, and the text does not grow.

## Examples of weak and better descriptions

| Weak | Better | Why |
| -- | -- | -- |
| Helps with translations and languages. | Adds and updates translations of the app's interface texts. Use when a text in the app is new or has changed, or when a language is incomplete. Not for translating documents. | The weak one names a topic, so it fits any request about a language. The better one names two situations and the likely mix-up |
| Plans on-call rotas. Use when the user wants an on-call rota, roster, schedule, or shift plan. | Plans on-call rotas. Use when deciding who is on call, or when a planned shift has to change. | The weak one has four words for one case and lacks the second case |
| Runs a three-step Python pipeline that reads image metadata and writes `licenses.json`. | Checks whether images may be published, and under which license. Use when adding photos or graphics to a page, including when the user only asks whether a picture is okay to use. | The weak one describes the inside of the skill. No user would ask for that |
| ALWAYS use this for any change to the product. | Updates the help pages after a change that users can see. Use when the user asks for new or corrected help, or says that a help page no longer matches the product. | The weak one pushes and does not say what the skill does. It also adds work to every change. The better one names the requests that ask for this work, including an indirect one |

## Sources

- [Optimizing skill descriptions][descriptions] (agentskills.io, CC-BY-4.0), condensed and adapted: user goals, indirect
  requests, the border to other skills, and most of the steps for failed prompts.
- [`writing-for-agents`][pocock] by Matt Pocock (MIT), in other words: the cost in every session, the telling words
  first, one phrase for each case, and nothing that only the body needs.
- [Rethinking skills and prompts for GPT-6 Astra][astra-post] (OpenAI), for the effect of pushing too hard.

[astra-post]: https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra
[descriptions]: https://agentskills.io/skill-creation/optimizing-descriptions
[pocock]: https://github.com/mattpocock/skills/tree/main/skills/productivity/writing-for-agents
