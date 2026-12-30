# Wording for several models

Find the problem that you see in the first column of a table. A report holds for the models that it names, not for
their whole family. "Low", "medium", `xhigh`, and `max` are effort levels, the setting for how much a model thinks.

The vendors describe one model at a time. So the advice on wording here is judgement, unless the text names a source for
it. Test it on the models that the user has. This file goes out of date with each new model. If the
vendor's official documentation says something else, follow the documentation.

**Contents:** What matters for today's mid-range models; Wording for models with opposite problems; What to do when no
wording suits all models; Other differences between models; Before you change the wording; Instructions that a model can
refuse; Models of other vendors; How to find the newest guide for a model; Sources.

## What matters for today's mid-range models

A skill has to work well on the models that people use for everyday work, without holding a stronger one back. On
2026-12-29, examples are Claude Sonnet 5.6 and 5.5, GPT-6.2 Sol, and GPT-6.1 Terra. What matters for them:

- **Claude Sonnet 5.6:** the rows on finishing, progress updates, missing lists, the final report, and time limits, and
  the section on refusals.
- **Claude Sonnet 5.5:** the rows on checking, finishing, and answers from memory, and the section on refusals.
- **GPT-6.2 Sol:** the rows on finishing, detail, length, and skipped rules. OpenAI's guide describes GPT-6.2 Astra,
  but says that its examples address both Astra and Sol ([source][gpt-62]). How much detail Sol needs is open. In a
  small test of our own, it passed every check with one short skill, in full and in compressed wording (three runs
  per version). This says nothing about long skills.
- **GPT-6.1 Terra:** the row on skipped rules. Also test it, because OpenAI's pages say almost nothing about how it
  behaves.

## Wording for models with opposite problems

| Subject | Some models | Other models | Wording to try for both |
| -- | -- | -- | -- |
| Checking the work | **Too much:** Claude Opus 5 after general instructions such as "include a final verification step" ([guide][opus-5]). GPT-6 Astra on small tasks ([guide][astra]). Opus 5.6 ([blog][opus-blog]). Sonnet 5.5 at `xhigh` and `max` ([guide][sonnet-55]) | **Too little:** Claude Haiku 5.5 at low and medium ([guide][haiku-55]). Sonnet 5.5 at low ([guide][sonnet-55]) | Name one check at the step that needs it, and what does not count: "After your last edit, run `make check-migrations`. If the command does not start, the migration is still unchecked." Leave out "double-check your work" |
| Finishing the task | **Stops early or asks too much:** GPT-6 Astra ([guide][astra]), GPT-6.2 ([guide][gpt-62]), Claude Fable 5.1 and 5.2 ([5.1][fable-51], [5.2][fable-52]), Opus 5.5 when nobody watches ([guide][opus-55]), Sonnet 5.5 at low and medium ([guide][sonnet-55]), Sonnet 5.6 ([guide][sonnet-56]), Haiku 5.5 at low with a long prompt ([guide][haiku-55]) | **Does more than asked:** Claude Opus 5 ([guide][opus-5]), Fable 5 and 5.1 ([5][fable-5], [5.1][fable-51]), Sonnet 5.5 and 5.6 ([5.5][sonnet-55], [5.6][sonnet-56]) | "Do the whole request. Pause for a question in only two cases: the next step is one of `<named_actions>`, or the work is blocked until the user answers. If you notice something else to improve, leave it as it is, and propose it in your final reply." Anthropic's text for Sonnet 5.5 and Haiku 5.5 joins both halves like this. With similar text, Sonnet 5.6 sometimes skipped small fixes that the user wanted |
| Asking for approval | **Too careful:** Claude Fable 5.2, which held back about half of its routine messages to colleagues under a broad rule, in simulated tasks ([guide][fable-52]). GPT-6 Astra ([post][astra-post]). Opus 5.6 ([guide][opus-56]). GPT-5.6 when "ask first" is repeated ([guide][gpt-56]) | **Too free:** Claude Opus 4.6 can take actions that are hard to undo if nothing tells it to ask ([best practices][claude-best]) | Say once which exact actions need approval and which need none: "Ask before you push or delete a branch. Edit files and run the tests without asking." |
| Amount of detail | **Exact steps can hurt:** GPT-6 Astra ([post][astra-post]), GPT-5.5 ([guide][gpt-55]), Claude Fable 5 with skills for older models ([guide][fable-5]) | **May need more:** Claude Haiku compared with Opus ([skill guide][skill-best]). GPT Sol and Luna compared with Astra ([post][astra-post]) | Give the goal, the facts, and the finished state. Write exact steps only where the order matters or a mistake is costly. If that is not enough, see the next section |
| Reach of a rule | **Too narrow:** Claude Opus 4.8 and Sonnet 5, mostly at lower effort, do not carry a rule from one item to the next ([Opus][opus-48], [Sonnet][sonnet-5]) | **Too wide:** Claude Fable 5.2 treats "never" as absolute ([guide][fable-52]). Claude Code's team reports that Claude applies rules in capitals too widely ([blog][cc-blog]) | Write the reach and the exceptions into the rule: "in every section", "only in public functions", "ask before you delete a file" instead of "never delete files" |
| Length of replies | **Long:** Claude Opus 5 ([guide][opus-5]), GPT-6 Astra ([guide][astra]) | **Short:** GPT-5.6 ([guide][gpt-56]), GPT-6.2 ([guide][gpt-62]), Claude Opus 5.6 ([guide][opus-56]) | Instead of "be brief", name what the reply must contain and what it can leave out. OpenAI's guide for GPT-5.6 advises this too |
| Use of subagents | **Often:** Claude Opus 4.6 ([best practices][claude-best]), Opus 5 ([guide][opus-5]), Fable 5 ([guide][fable-5]), Fable 5.2 if the prompts invite it ([guide][fable-52]) | **Rarely:** Claude Opus 4.8 ([guide][opus-48]), GPT-6 Astra ([guide][astra]) | Name the work to hand over and the highest number of subagents. Say that the agent does the rest itself |
| Progress updates | **Many:** Claude Opus 5 ([guide][opus-5]) | **Few:** Claude Fable 5.1 and 5.2 ([5.1][fable-51], [5.2][fable-52]), Sonnet 5.6 ([guide][sonnet-56]) | Leave them to the agent's own settings. If the skill needs them, name the moments: at the start, when the plan changes, and at the end |

## What to do when no wording suits all models

- **A mid-range model needs steps that hold a stronger one back.** Run it without the steps, and add only the step that
  it got wrong. Then run the stronger model, and compare the result and the tokens. If either got worse, put the step
  behind a condition that the agent can see, such as "If the check fails twice, read `references/repair.md`".
- **Review by a subagent.** The guide for Claude Fable 5 recommends separate subagents that check long work
  ([source][fable-5]). The guide for Opus 5 says to remove such instructions ([source][opus-5]). Leave the review out
  unless the user wants one. If they do, test on each model whether it finds errors that the named check misses.

## Other differences between models

| What you see | Models and source | Change to try |
| -- | -- | -- |
| A skill or tool is used too often | Claude Opus 4.5 and 4.6 after wording such as "CRITICAL: You MUST use this tool" ([best practices][claude-best]). OpenAI warns about descriptions that over-emphasize when to use a skill ([post][astra-post]) | Write "Use when", without pressure words |
| The model pauses, and you do not know why | GPT-6 Astra, when a skill is unclear or contradicts other instructions ([guide][astra]) | Ask it to quote the line of the skill that made it pause. Keep one rule for each subject, and say which rules the user can override |
| A warning from another agent or an old note stops the work | Claude Opus 5.6 ([guide][opus-56]), Fable 5.2 ([guide][fable-52]) | If the skill uses several agents or notes, say that these are things to check, not rules. State the real limits in the skill |
| Duplicate code stays, or shared code is restructured without being asked | Claude Fable 5.2. It restructures much more when told that it owns the code, and a rule against extra changes did not reliably stop that ([guide][fable-52]) | Say that the agent owns the code only if you want it restructured |
| Whole files are rewritten for a small change | Claude Fable 5.1 ([guide][fable-51]) | "Edit only the parts that change" |
| A review reports too little | Claude Opus 4.8, Opus 5, and Sonnet 5 after "only report high-severity issues" ([4.8][opus-48], [5][opus-5], [Sonnet][sonnet-5]) | Ask for every finding with its severity, or name an exact limit, such as "leave out pure style" |
| The model answers from memory instead of looking it up | Claude Fable 5.1 and Haiku 5.5, mostly at low ([5.1][fable-51], [Haiku][haiku-55]). Sonnet 5.5 outside coding ([guide][sonnet-55]) | Name the facts to look up, and where. A rule to search for every current fact made Haiku 5.5 search on half of the prompts that needed no search |
| Lists are missing, or the text is choppy | Claude Sonnet 5.6 and Fable 5.2 follow style rules very closely ([5.6][sonnet-56], [5.2][fable-52]). Fable 5.1 formats little by itself ([guide][fable-51]) | Delete old rules against lists and strict limits on sentence length. Say when a list is wanted |
| The final report leaves out changes or failures, or claims too much | Claude Sonnet 5.6 ([guide][sonnet-56]). Fable 5 on long runs ([guide][fable-5]) | "Report each change, each check that failed, and what you did not check" |
| The work ends early after a time limit | Claude Opus 5.6 in a few runs ([blog][opus-blog]). Sonnet 5.6 in research ([guide][sonnet-56]) | Leave time limits out, unless the task has a real one |
| A rule in the skill is skipped, although its wording is clear | GPT-6.2 Sol and GPT-6.1 Terra, when the rule stood inside a step (own test below this table) | If a miss does real harm, give the rule a paragraph of its own, as "How to write the skill prose" in `SKILL.md` says |

**Own test of a skipped rule** (2026-12-30): a skill told the agent to agree on a summary with the user before it writes
a new skill. The rule stood first inside a step, and then in a paragraph of its own. Each version had two requests with
three runs for each. The table shows in how many runs the agent waited for the user.

| Model | Inside a step | Own paragraph |
| -- | -- | -- |
| Claude Sonnet 5.6 | 6 of 6 | 6 of 6 |
| Claude Haiku 5.5 | 6 of 6 | 6 of 6 |
| GPT-6.2 Sol | 1 of 6 | 5 of 6 |
| GPT-6.1 Terra | 0 of 6 | 3 of 6 |

- **Longer wording:** a longer and clearer wording at the same place inside the step did not help Terra (0 of 3).
- **What weakens this test:** it had few runs and only one rule. The version with its own paragraph also asked the agent
  to look for a problem in the user's idea. So for one of the two requests, the form may not be the only cause.
- **Claude and GPT models together:** a skill made for both can use a paragraph of its own for such a rule, because this
  cost the Claude models nothing here.

## Before you change the wording

- **Look at the effort level.** Many of these problems appear mainly at low effort, or only at the highest levels. If
  the agreed number of runs allows it, first repeat the task at another level. Otherwise, say that you did not check
  this. An agent-agnostic skill cannot set the level, so tell the user what you found.
- **Take the idea from a vendor's sample text, not the whole text.** Most samples are for the system prompt of the
  reader's own application. The guide for Claude Opus 5.6 says that Claude Code does not need its samples. Several
  samples also had side effects in the vendor's own tests.
- **With a new model, run the unchanged skill first,** if the user agrees to the run. Then remove one old instruction at
  a time. The guides for
  [GPT-6.3][gpt-63], [Opus 5.6][opus-56], and [Sonnet 5.6][sonnet-56] also say to start from what you have. Look first
  at long step lists, pressure words, general orders to check, and requests for thoughts.

## Instructions that a model can refuse

Some Claude models can refuse a task because an instruction asks them to write out their reasoning. The instruction can
be in a skill, a system prompt, or the description of a tool. Anthropic [names these forms][refusals], which are sorted
here by what the instruction does:

- **It sets up a place for the reasoning.** One such place is a section ahead of the answer, as a scratchpad or in
  `<thinking>` or `<reasoning>` tags. Another is a field, in the input of a tool or in JSON output, with a name such as
  `trace`, `thinking`, or `reasoning`.
- **It asks for the reasoning itself:** all of it, its exact words, a log that the model keeps of it during the work, or
  the model's private notes.

An example with reasoning inside tags may have the same effect.

**Models:** Anthropic lists Claude Fable 5, 5.1, and 5.2, Mythos 5, 5.1, and 5.2, Opus 5, 5.5, and 5.6, Sonnet 5.5 and
5.6, and Haiku 5.5. The OpenAI pages linked here do not mention such refusals.

**Ask for this instead:** a report on the work, not on the thoughts. The agent can sum up what it did, explain the
result briefly, or give the evidence for the result. For a planning step, ask for the decision, the evidence for it, and
the next action. It should suit all models (judgement).

- **Own test** (2026-11-17 and 18, Claude Opus 5.5 in Claude Code): a planning tool that asked for thoughts in a field
  named `thought` was refused in 7 of 9 runs. With the field and the description reworded to "a decision, the evidence
  for it, and the next action", the same work was refused in 0 of 10 runs. The tool kept its name in 6 of these 10
  runs, so the wording mattered. This was one task, so it is no general rate.
- **Own experience:** a brief for a subagent can cause a refusal too. Asking for the result and the evidence, and not
  for an account of the steps, made refusals rarer but did not end them. Some had no visible cause in the wording.

**After a refusal,** look for these forms in the skill, its examples, its tools, and its briefs for subagents, and
reword them. If you find none, and the agreed number of runs allows it, repeat the task in a fresh session before you
change the skill. Good wording lowers the risk, and one refusal does not prove that the skill is wrong.

Do not follow older advice to ask for `<thinking>` tags or to prefill the answer, as in Anthropic's
[article from November 2025][old-article], because its newer pages advise against both ([source][claude-best]).

## Models of other vendors

- **Kimi K3** (Moonshot, about July 2026): it may make unexpected decisions for the user when a request is unclear, and
  the vendor advises explicit limits ([source][kimi-k3]). The wording for "Finishing the task" above fits. The
  [page for the newer K3.1 Pro][kimi-k31] has no advice on wording.
- **Gemini 3 and 4** (Google, page without a date): asking for reasoning steps in the reply is generally not needed
  ([source][gemini]). Most other advice on that page is general or about Gemini 3.
- **GLM** (Z.ai): its [general page for coding agents][glm] adds nothing to `SKILL.md`, and names no model.

## How to find the newest guide for a model

- **Claude:**
  `https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-<model>-<version>`, such as
  `opus-5-6`. The [list of all pages][claude-list] shows which exist. Older models, such as Opus 4.6, have no page of
  their own, so use the [best practices][claude-best].
- **OpenAI:** [this address][openai-latest] showed the guide for the newest model, GPT-6.3 Astra, on 2026-12-29. Others
  are at `https://developers.openai.com/api/docs/guides/latest-model/<name>.md`. One page can cover several models:
  GPT-6.1 Sol is in `gpt-6-astra.md`, and GPT-6.2 Sol is in `gpt-6.2-astra.md`. The [list of all pages][openai-list] has
  the names.

## Sources

The pages linked above, as of 2026-12-29.

[opus-48]: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-4-8
[opus-5]: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5
[opus-55]: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5
[opus-56]: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6
[fable-5]: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5
[fable-51]: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-1
[fable-52]: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
[sonnet-5]: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5
[sonnet-55]: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5
[sonnet-56]: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-6
[haiku-55]: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5
[claude-best]: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
[skill-best]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
[refusals]: https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback/reference/categories#reasoning-extraction
[claude-list]: https://platform.claude.com/llms.txt
[opus-blog]: https://claude.dev/blog/getting-the-most-out-of-opus-5-6/
[cc-blog]: https://claude.dev/blog/rethinking-claude-code-best-practices/
[old-article]: https://claude.com/resources/articles/best-practices-for-prompt-engineering
[astra-post]: https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra
[astra]: https://developers.openai.com/api/docs/guides/latest-model/gpt-6-astra.md
[gpt-55]: https://developers.openai.com/api/docs/guides/latest-model/gpt-5.5.md
[gpt-56]: https://developers.openai.com/api/docs/guides/latest-model/gpt-5.6.md
[gpt-62]: https://developers.openai.com/api/docs/guides/latest-model/gpt-6.2-astra.md
[gpt-63]: https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md
[openai-latest]: https://developers.openai.com/api/docs/guides/latest-model.md
[openai-list]: https://developers.openai.com/api/docs/llms.txt
[kimi-k3]: https://www.kimi.com/en/blog/kimi-k3
[kimi-k31]: https://platform.kimi.ai/docs/guide/kimi-k3-1-pro-quickstart
[gemini]: https://aistudio.google.com/docs/prompting-strategies
[glm]: https://docs.z.ai/devpack/resources/best-practice
