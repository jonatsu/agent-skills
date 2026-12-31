# Making a skill shorter

Where no source is linked, the advice here is judgement. Section names in quotes are in `SKILL.md`.

This method is for the body, which is the text below the frontmatter. Leave `name` and `description` as they are unless
the user asks, because they decide when the skill loads.

**Contents:** Before you cut, Cut the skill body in this order, Drop what is implied, but carefully, Keep the full
wording where mistakes are costly, Test each cut, After the cuts, Examples of good and bad cuts.

## 1. Before you cut

- **Save a copy** of the whole skill folder where no agent looks for skills, including when the skill is a new draft.

- **Measure the body.** In a Unix shell, run this in the skill folder. It prints the lines, then the characters. It also
  works for a file with Windows line endings:

  ```sh
  tr -d '\r' < SKILL.md | sed '1,/^---[[:blank:]]*$/d' | wc -l -m
  ```

  In PowerShell, this does nearly the same (not tested). It counts some characters, such as emoji, as two:

  ```powershell
  $text = (Get-Content -Raw -Encoding utf8 SKILL.md) -replace "`r", ''
  $body = $text -replace '(?s)\A---[^\n]*\n.*?\n---[ \t]*\n', ''
  $body.Split("`n").Count - 1
  $body.Length
  ```

  If you cannot run a command, estimate, and say so.

- **Count the tokens.** The recommended number means the encoding `o200k_base`, which `skill-validator` uses when it
  reports token counts. If no tool can count, divide the characters by 4 ([OpenAI][openai-tokens]). That is only an
  estimate. A model can count differently. Claude 4.7 and later and Claude Mythos Preview use about 30% more tokens than
  earlier Claude models for the same text ([Anthropic][claude-tokens]). The recommended number stays the same.

- **Know the aim.** If the user names a length, that is the limit. Otherwise, it is the recommendation in "Decide what
  stays in `SKILL.md`". A short body is not a goal in itself, so do not move important content to a reference file only
  to save length. A body of up to 5,250 tokens, 5% over the recommendation, needs no cut.

## 2. Cut the skill body in this order

Check every cut against sections 3 to 5, and stop when you reach the aim. If the body is already within the
recommendation and the user names no length, make the safe cuts of kinds 1 to 5, and move nothing.

Do not cut examples first, because mid-range models follow them better than rules.

1. **Repetition.** Keep the rule once, at the step where the agent needs it, with every condition from both places.
2. **Wordy sentences.** Say the same in fewer plain words.
3. **Explanations that an example makes unnecessary.** Cut the explanation, and keep the example. Keep each condition,
   limit, and reason that the example does not show.
4. **What an instruction already implies.** See section 3.
5. **Examples that show the same thing twice.** Keep the clearer one. Keep both if they differ on purpose, so that a
   model does not copy one of them too literally.
6. **What few runs need.** Move it to a reference file if the agent will notice that it needs the file. Before you move
   anything, read and follow section "Decide what stays in `SKILL.md`". It says what must stay, and how to name the
   file.

**If the body stays above the recommendation after these cuts,** add a line near its top that says when to read the file
again, such as "If the conversation may have been shortened, read this file again before `<later_section>`." Some agents
keep only the start of a long skill when they shorten a conversation, so its last steps are lost first. Claude Code, for
example, keeps the first 5,000 tokens ([source][cc-skills]).

If no safe cut is left and the body is still too long, stop cutting and go on with section 6. Also tell the user what
you could cut next, and what the agent would lose.

## 3. Drop what is implied, but carefully

An instruction often implies more than it says: an obvious reason, a result, or the opposite of the rule. A capable
model works that out, so the short form has the same effect. Some models need it spelled out. So drop implied text only
where a misunderstanding costs little. That is the case for general advice, for style, and for steps whose mistakes show
up at once. Keep a reason that is not obvious.

## 4. Keep the full wording where mistakes are costly

Keep the full wording where a mistake is costly or goes unnoticed. This covers approvals, effects outside the task,
actions that must not happen twice, installations, secrets, what the skill needs from the environment, and when work
counts as done or accepted. You can remove a second copy of such a rule, but do not shorten the one that stays.

Never drop a condition, limit, or exception to save length, wherever it stands, because the agent can then do harm that
no error shows.

## 5. Test each cut

Ask: "Would a mid-range model, one that people use for everyday work, still do the same without this?" If you are not
sure, keep the text, or test the cut on the mid-range models that the user really uses. If the skill must also work on
a weaker model, test it there too. Agree on such a test with the user first, as "How to work on a skill step by step"
says.

## 6. After the cuts

1. Read and follow section "Check the skill draft". In its last step, compare the result with the saved copy rule by
   rule.
2. Tell the user the length before and after, and what you moved and where. List separately what you dropped as implied,
   so that the user can overrule it.
3. Test as "Retest the skill and decide when to stop" says, with the saved copy as the baseline. If a result gets worse,
   restore the text whose cut caused it. When you no longer need the copy, remove it, as "Clean up your temporary files
   and settings" says.

## Examples of good and bad cuts

| Cut | Before | After | Why |
| -- | -- | -- | -- |
| Good: implied text | Start the commit message with a verb in the imperative, such as `Add`. Do not use the past tense, such as `Added`. | Start the commit message with a verb in the imperative, such as `Add`. | The second sentence is only the opposite of the first, and a wrong verb is cheap and easy to see. |
| Good: wordy sentence | In the event that one or more of the tests should fail, take a look at the file `build/test.log` in order to find out what the cause of the failure was. | If a test fails, look for the cause in `build/test.log`. | The condition, the action, and the file name are all still there. |
| Good: explanation that the example shows | Start the file name with the date. Write the year first, then the month, then the day, with a hyphen between them. After another hyphen, add the name of the project in lowercase, such as `2026-03-28-harbor.md`. | Name the file with the date and the project, such as `2026-03-28-harbor.md`. | The example shows the order, the hyphens, and the lowercase letters. |
| Do not make this cut | Send each invoice once. If the request times out, send it again only if the service shows that the first try failed. | Send each invoice once. | After a timeout, an agent can assume that nothing was sent and try again. The customer then gets two invoices, and no error shows it. |

[cc-skills]: https://code.claude.com/docs/en/skills
[claude-tokens]: https://platform.claude.com/docs/en/build-with-claude/token-counting
[openai-tokens]: https://help.openai.com/en/articles/4936856-understanding-and-counting-tokens
