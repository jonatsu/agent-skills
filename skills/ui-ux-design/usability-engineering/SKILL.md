---
name: usability-engineering
description: Design, evaluate, and review the usability of any interface people operate, from GUIs, web and mobile apps to voice interfaces, device panels, and other human-machine interfaces, using established principles and methods such as heuristic evaluation and cognitive walkthroughs. Use when designing an interface, flow, or device panel so it is easy to learn and use from the start; when judging whether an existing one is; when finding usability problems in a design or change; or when planning a usability evaluation. Use cli-ux-design for command-line tools and accessibility-engineering for WCAG and other accessibility requirements.
license: MIT
metadata:
  author: Joonas Onatsu
---

# Usability Engineering

Judge and shape how easily people learn and use an interface to reach their goals. The interface may be a
screen, a web or mobile app, a voice dialogue, a device panel, or any other human-machine interface. ISO
9241-11:2018 defines usability as an outcome of use. It is how effectively, efficiently, and satisfactorily
specified users reach specified goals in a specified context. Every judgement therefore starts from users, tasks,
and context.

## Which Guidance Applies

When a skill exists for the medium, load it and follow it, because its conventions are more specific. For a
command-line tool or a project's task commands, that is `cli-ux-design`. Use this skill only for what such a skill
leaves open, and say which skill your report follows.

A usability review does not cover accessibility conformance, such as WCAG. Where the interface has public or
diverse users, recommend an accessibility review, which the `accessibility-engineering` skill carries out.

A safety-critical interface follows its own domain's standards and process, which this skill does not replace.
Examples are control rooms (ISO 11064), process-automation human-machine interfaces (ANSI/ISA-101), indicator
and actuator coding (IEC 60073), and medical devices (IEC 62366-1). Name a standard in your report only when you
can verify that it applies.

## Fit the Effort to the Job

Choose the depth before you start, from what the request or the project states. A guess about the audience is
not a statement of it.

- **Quick check.** Use a short report when the user asks for one, or when a few known people use the interface
  and mistakes have limited consequences. Investigate consequential actions with the relevant method below
  even when the report stays short. Write only this:

  1. The verdict first, with its scope, and what to fix first.
  2. One sentence covering assumptions and material limits.
  3. The few findings that matter most, each with its evidence, severity, consequence, and fix.
  4. One sentence naming the test that would confirm them.

  Keep the report short enough to read at a glance, without headings. It still names the medium's skill and the
  domain standard, each when one applies.

- **Full evaluation.** For other evaluation or review requests, use the method the mode below selects and the
  full report shape.

An explicit request for a walkthrough always uses the walkthrough, even when it says "quick".

## Inspect Within Scope

Before using a control, determine what it does and which environment it affects. Prefer static evidence or a
test environment with disposable state and synthetic inputs. Get authorization before any interaction that
could change live or shared state or contact real services or people. If you cannot establish that an
interaction is safe and in scope, use the evidence at hand and mark the live behaviour unverified.

Name the basis for each claim. Say what you observed while operating the interface or watching users, what
the supplied material depicts or specifies, and what you predict users will experience. For consequential
unknowns, name the check that would settle them.

## The Principles

Eight principles summarize where the established sets agree: Nielsen's heuristics, Shneiderman's golden rules,
Norman's design principles, and ISO 9241-110.

1. **Visible status and feedback.** People can see what state the system is in and what their action did.
2. **Match the user's world and conventions.** Words, order, and mappings follow what users already know.
3. **Prevent errors.** The design makes the wrong action hard, and the right one obvious.
4. **Help users recover.** Errors say what went wrong and how to fix it, and work is never lost.
5. **User control.** People can cancel, undo, or leave, and nothing changes without them.
6. **Recognition over recall.** Options, rules, and state are shown, not memorized.
7. **Learnable and efficient.** A first-time user succeeds, and a frequent one has shortcuts.
8. **Minimal.** Each screen, prompt, or display carries only what the current task needs.

Translate each principle into the medium through its interaction dimensions: words, visuals, physical objects
or space, time, and behaviour. Each medium carries a principle in the dimensions it has. A voice interface has no
visuals, so its status lives in words and timing. A washing machine dial carries its state in position and
markings.

Propose fixes that the medium can build. Flag any fix that needs a change to the hardware or platform.
[references/principles.md](references/principles.md) holds each principle's questions per dimension and the
sources behind them.

When users get something wrong, look for the design cause first: a missing signifier, a misleading mapping, or
absent feedback. A door that people push when it must be pulled has a design fault, not a user fault.

## Modes

- **Design**: before the interface exists, or while it is built. Write the design in this order:

  1. The users, their tasks, and the context of use.
  2. The conventions of the medium and platform that the users already know.
  3. For each principle, how each dimension of the medium meets it, using the questions in
     [references/principles.md](references/principles.md).
  4. The open decisions, each with a recommendation.
  5. The evaluation plan from [Confirm With Users](#confirm-with-users).

  The design is done when each principle has an answer for each dimension the medium has, or an open decision with a
  recommendation, and the evaluation plan states how to confirm the design.

- **Plan a user study**: when asked how to test an interface with people, use
  [Confirm With Users](#confirm-with-users). Deliver a plan that names the decision it will inform and the
  evidence needed. A request for a plan authorizes preparation only.

- **Evaluate**: an existing interface, prototype, or specification. Choose the method by the question:

  - "Is it usable?" or "what should we fix?": a heuristic audit, by
    [references/heuristic-audit.md](references/heuristic-audit.md).
  - "Walk through how a new user would do X" or "where would they get stuck?": a cognitive walkthrough, by
    [references/cognitive-walkthrough.md](references/cognitive-walkthrough.md). Follow its per-action recipe;
    a list of findings ordered by severity is not a walkthrough.
  - "Is this a good experience overall?", beyond ease of use: a holistic review, by
    [references/holistic-review.md](references/holistic-review.md).

- **Review**: a proposed or recent change. Judge what changed and what it touches, with the questions in
  [references/principles.md](references/principles.md). Check that it keeps the interface's existing
  conventions, and that every principle the old version met still holds. Report in the full report shape, with
  findings only about the change. A review request authorizes inspection and reporting.

When a finding rests on a quantitative law, such as Fitts's law or the response-time limits, read
[references/laws.md](references/laws.md) first. Several such laws are commonly misquoted.

## Rate Severity by Consequence

Rate each finding on Nielsen's scale, from what the problem costs the user:

| Rating | Meaning |
| -- | -- |
| 0 | Not a usability problem |
| 1 | Cosmetic; fix if time allows |
| 2 | Minor; low priority |
| 3 | Major; high priority |
| 4 | Catastrophe; fix before release |

Judge three factors: frequency, impact, and persistence. Frequency is how often it occurs, impact is how badly it
hurts when it does, and persistence is whether users overcome it once they know.
Cite the source or assumption behind any frequency you report.

State that consequence in words beside the rating. An example: "every caller who asks for an agent is sent back
to the main menu". Order findings by tier, then by rating, worst first.

Report severity only in this form. Leave out overall ratings derived from the inspection and invented
success rates or task times. When citing measurements or specified timings, name their source.

## Report Shape

A full evaluation writes the report in this order; a quick check uses its own shape above.

1. **Verdict**: `Ready`, `Ready after changes`, or `Not ready`, then one sentence saying whether it is usable
   enough for its users and what to fix first. Any open Must fix finding rules out `Ready`; use `Not ready` when
   the interface needs redesign rather than local fixes. If material gaps prevent a readiness judgement,
   state what you can judge and what remains undetermined.

2. **Scope**: the users, tasks, and context you assumed; what you examined and in what form, such as a running
   build, a prototype, screenshots, or a specification; and the method and the skill it follows.

3. **Findings**, most consequential first, each tagged `F1`, `F2`, and so on:

   - its tier;
   - where it occurs;
   - what the user experiences;
   - what evidence supports the finding, including any prediction about users;
   - the principle it breaks;
   - the severity and consequence, with frequency stated as measured, estimated, or unknown;
   - a concrete fix that fits the medium.

   Give each finding one tier:

   - **Must fix**: users fail a main task, lose work, or come to harm, usually severity 3 or 4.
   - **Should fix**: users succeed only with effort or errors, usually severity 2.
   - **Consider**: an optional improvement, usually severity 1. Report at most five, and say how many you left
     out.

4. **Unverified**: behaviour the material cannot show, and patterns that may be required, each with the check
   that would settle it.

5. **Next checks**: the user test that would confirm the top findings, as
   [Confirm With Users](#confirm-with-users) describes, and the reviews to run next, such as an accessibility
   review. Every report has this part; in a quick check, one sentence fills it.

6. **What holds**, only when something specific should survive a redesign: at most two sentences, with its
   location.

When the report is saved in the repository, put it in `<reviews-folder>/YYYY-MM-DD-<subject>.md`, where
`<reviews-folder>` is the repository's own home for reviews (`docs/reviews/` when it has none), never with research
notes.

## Confirm With Users

Say that an expert review predicts where users may struggle. Name the user test that would confirm the top findings.
For a costly decision, consider how independent reviews and evidence from users would reduce uncertainty.

Plan a test this way:

- Name the decision the study will inform and what results would support each plausible choice.
- Specify whom to recruit, including differences in experience, access needs, or environment that affect the
  task. For qualitative problem discovery, about five people from one group is a starting point for a round
  (Nielsen, 2000). Choose a sample suited to the decision if estimating rates or comparing versions quantitatively.
- Give each participant a realistic goal, starting state, and prototype or test environment. Include conditions
  that matter to the task, such as background noise during a phone call. Keep the task wording free of hints.
- Define unaided success, success with help, and failure. Say when a moderator may intervene and what to record
  to inform the decision, such as outcomes, errors, recovery, prompts, and comments. Record time only when it
  serves the study question. Use think-aloud when you need to understand choices and confusion.
- Say what you would change and retest if the study exposes a problem.
- For a satisfaction measure, use the System Usability Scale (SUS). Its wording may need adapting for a
  device or a voice interface. Read a score against a comparison point, such as the previous version, not as a
  pass mark.

For hardware, test a paper, cardboard, or breadboard prototype before the design is frozen. Changing it
afterwards costs most.

## Attributions

See [ATTRIBUTIONS.md](ATTRIBUTIONS.md) for the sources this skill is based on.
