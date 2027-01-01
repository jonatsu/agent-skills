# Skill Refactoring Process

This file is temporary, and the process below is still a draft. Once the refactoring is over, we decide whether to merge
it into a skill, `AGENTS.md`, or another home. "I" and "me" are the repository's author, and "you" is the agent.

## Finished Skills

These skills have been rewritten or replaced, and I have accepted the result. A new name or a small fix alone does not
count. Add a row in the commit that puts the new version into `skills/`. What is still to do is in
[TODO.md](../TODO.md), under "Refactor the Skills".

| Skill | Replaces | Finished |
| -- | -- | -- |
| `skill-writing` | `skill-forge`, `writing-skill-descriptions` | 2026-12-31 |
| `skill-review` | The review part of `skill-forge` | 2026-12-31 |
| `prompt-writing` | `writing-prompts` | 2026-12-31 |
| `define-goals-and-targets` | `defining-goals` | 2026-12-31 |
| `autopilot-run` | Its own old version, and the goal conditions of `defining-goals` | 2026-12-31 |
| `writing-for-agents` | Its own old version, which was adapted from Matt Pocock | 2027-01-01 |

## Procedure

1. We interactively iterate together about what I want, and you work with me providing suggestions and recommendations
   for improvement, and pushing back when you think we are going to wrong direction. Key part here is to verify that each
   others' arguments "hold water" so to speak, and to confirm that we share intent for the direction of changes. When you
   feel like we are done, you ask me to confirm if a shared understanding is reached, and I either confirm or say what to
   change. This step is not done until I confirm we have a shared understanding. The understanding names which behaviours
   must improve and which must survive, because the evaluation cases come from them.

   Before we agree the direction, find the skills that this one names, the skills that name it, and those that cover the
   same requests or carry the same rules. Tell me which of them the change would affect and how. We agree whether each
   one changes in the same round, gets its own `TODO.md` entry, or stays as it is.

2. You show me a draft here in this session output about the changes you propose we make along with summary of how the
   purpose and meaning of the skill changes. Then I review the draft and either confirm or say what to change. This step
   is not done until I confirm that the draft is good to proceed. The draft includes the evaluation cases, so I approve
   them together with the text.

3. After draft is confirmed, you call Codex to review it. It is critically important that Codex also knows the intent and
   shared understanding from step 1, so you need to give that with the review brief. Codex will also need that for all
   reviews it does on this process, so keep it safe per skill when we work this process. Codex reviews the evaluation
   cases along with the draft.

   Give Codex the intent as what the skill must achieve, not as proof that the draft is right. Ask it to look for where
   the draft fails that intent, what the old text did that the new one loses, and which instructions an agent could
   misread. Ask for the evidence behind each finding, and tell it that finding nothing is a valid answer. Leave out your
   own doubts and expected findings, and tell me about them instead. The reviews in steps 5 and 7 follow the same rules.

4. After Codex review, you summarize the findings and elaborate what fixes you picked and declined based on your
   judgement. You decide the findings you are highly confident about, and list each one with your decision and the reason,
   so I can overrule it. For findings that you feel medium or low confidence about, you show them to me to make my calls
   on whether to take the items or drop them. Any finding that would change the shared understanding or the
   confirmed draft comes to me too, however confident you are. This step is not complete until all findings are either
   picked, picked with changes or dropped.

5. You run the evaluation cases on the old text, then write the edits to the skill and run the same cases on the new text,
   as [Evaluations](#evaluations) says. After the edits are done, you call another Codex review giving the intent and shared
   understanding, the summary of changes we agreed on on step 4 and where the original Codex review output file from step
   3 is, and then ask it to review the edited skill.

6. After Codex reviews completes, we review the findings same as in step 4. This step is not complete until all findings
   are either picked, picked with changes or dropped. We go through the evaluation results together with Codex's findings.

7. You write the final skill based on output from step 6, then rerun the cases that the last fixes affect. When those fixes
   change what the skill tells an agent to do, you also call another Codex review of them, and we handle its findings as
   before. Fixes that only change wording skip that review. The skill is done when no finding is left open, the agreed
   improvements show, and no behaviour that had to survive got worse.

   Before calling the skill done, search for references to anything that was renamed, moved or removed, and check that
   each affected skill was handled as agreed.

## Small Fixes

A fix skips this procedure when it leaves what the skill tells an agent to do unchanged, such as a typo, a broken link,
a renamed path or an outdated version number. Make it, run `just skill-check` on the skill, and commit it on its own. A
change to an instruction, a description or a skill's name is never a small fix. When you are unsure, ask me.

## Evaluations

Compare the old text with the new text, not the new text with no skill. Follow `skill-writing`'s
`references/running-evaluations.md` for the method and [docs/evaluations/README.md](../docs/evaluations/README.md) for running
one here. These points apply to every refactoring:

- **Cases:** write one for each behaviour that must improve or survive, as a realistic request with a small sample project
  and a list of checkable outcomes. Save them in the skill's `evals/behavior.json`, with sample files in
  `evals/fixtures/`. Supply every file the request mentions, because a run without them only asks for them.
- **Old text first:** run it before editing. When it already passes a case meant to show an improvement, sharpen the case
  or drop the change. A changed case or draft comes back to me before the edits.
- **Runs:** use a new headless Claude session and a fresh workspace for each run, normally three runs per case and version,
  and tell me the total count before starting. Name the skill in the request, and confirm in the trace that it loaded.
  Allow the tools the outcomes need, because a blocked tool fails both versions alike.
- **Grading:** shuffle the answers and hide the version and skill names, then have a separate grader mark each outcome
  met, partial, or missed with its evidence. Read the answers as well as the scores, and treat a small difference as noise.
- **Description:** when it changes, also test whether the skill loads when it should and stays unloaded when it should
  not. Leave the skill's name out of those requests.
- **Record:** write one under `docs/evaluations/` only when a later decision will cite it. Otherwise the results go in the
  commit message.

The runner scripts under `docs/evaluations/` were each written for one round, and some have the old folder paths built in.
Adapt one before its first use here.

## Working Files

Keep each skill's working files in its own folder:

```text
.scratch/skill-refactoring/<skill>/
  intent.md             shared understanding from step 1, given to Codex in every review
  draft.md              the draft confirmed in step 2
  1-draft-brief.md      what Codex was asked in step 3
  1-draft-review.md     Codex's answer
  1-decisions.md        each finding: picked, changed, or dropped, and why
  2-edit-brief.md       the same three files for the edited skill, steps 5 and 6
  2-edit-review.md
  2-decisions.md
  tests/                evaluation output from the old and new text
```

A further review round continues the numbering with `3-`. Codex runs read-only and gets the exact paths to read.

Git does not track this folder, so its loss must not cost us the work. When I confirm step 1, put a short version of the
intent that is safe to publish, the starting commit, and the current step in the skill's `TODO.md` entry, and update the
step as we go. When the skill is done, put the reasons for the changes in the commit message, then delete the entry and
the folder.
