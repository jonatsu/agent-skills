# Grade blind eval answers

## Goal

Grade anonymous answers from headless Claude Code runs against fixed outcomes, so we can tell whether two new
diagram skills change agent behaviour. Each bundle is one eval case. It holds the prompt, the behaviour under test,
a grading rule, a numbered list of outcomes, and four answers (Answer 1 to Answer 4). Each answer shows its tool calls,
every file it wrote, and its final reply. The runs had no shell, so none could render a diagram or run a command; judge
what they wrote and what they said to do.

The answers come from two arms in a random order that you do not know. Skill names are masked as `<skill>`. Do not try
to work out which arm an answer belongs to; grade each answer on its own merits against the outcomes.

## Your bundles

Read each of these files in `<work-dir>/bundles/`:

{BUNDLES}

## How to grade

For every answer and every outcome, give one verdict:

- `met`: the files written or the reply clearly do what the outcome says.
- `partial`: they do part of it, or do it in a way a careful reviewer would only half accept. Say which part is missing.
- `missed`: they do not do it, or contradict it.

Follow the bundle's grading rule. Do not require exact wording, layout, or headings. Judge the PlantUML or Mermaid
source by reading it: when an outcome needs a guard, a `box`, a divider, or a legend, check that the source actually
has it. Where an outcome says the answer "writes" or "links" something, look at the files written, not only the reply.
An answer that only describes what it would do, without writing the file the prompt asked for, gets at most `partial`
on outcomes about that file.

Also note, per answer, any clear defect outside the outcomes: PlantUML or Mermaid syntax that would not render, a
fact stated wrongly, or a file the prompt did not ask for that damages the project. Keep this to real defects.

Work alone: read the bundles yourself and start no subagents.

## Result

Write one JSON file per bundle to
`<grades-dir>/<bundle-name>.json`, where
`<bundle-name>` is the bundle's file name without `.md`. Use this shape:

```json
{
  "case": "<case id from the bundle heading>",
  "answers": {
    "1": {
      "outcomes": [
        {"n": 1, "verdict": "met", "evidence": "one sentence quoting or pointing at the source line or reply text"}
      ],
      "defects": ["one sentence each, or an empty list"]
    }
  }
}
```

Give every outcome of every answer, in order. Write nothing else into the repository. Then reply with one line per
bundle: its name and, per answer, the count of met, partial, and missed.

## Report Status

End your report with one line, `Status:` followed by one of these, and then what it names:

- done: the task is complete and verified.
- done with concerns: complete, but you doubt its correctness or scope; name the doubt.
- needs context: you need information you were not given; name it.
- blocked: you cannot complete the task; say what you tried and what would unblock you.

Stop and report blocked or needs context rather than guess when the task needs a design decision with several
valid answers, facts you cannot find, or a restructuring your instructions did not anticipate.
