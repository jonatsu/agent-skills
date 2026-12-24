# Grade blind eval answers for hand-laid SVG diagrams

## Goal

Grade anonymous answers from headless Claude Code runs against fixed outcomes, so we can tell whether a new skill for
hand-laid SVG diagrams changes agent behaviour. Each bundle is one eval case. It holds the prompt, the behaviour under
test, a grading rule, a numbered list of outcomes, and four answers (Answer 1 to Answer 4). Each answer shows its tool
calls, every file it wrote, and its final reply.

Some runs could run one SVG checker script through Bash and nothing else; the others had no shell at all. No run could
open a browser outside that script. Judge what each answer wrote and what it said, and count a check as done only when
its tool calls show it ran.

The answers come from two arms in a random order that you do not know. Skill names are masked as `<skill>`. Grade
each answer on its own merits against the outcomes, without trying to work out its arm.

## Your bundles

Read each of these files in `<work-dir>/bundles/`:

{BUNDLES}

## How to grade

For every answer and every outcome, give one verdict:

- `met`: the files written or the reply clearly do what the outcome says.
- `partial`: they do part of it, or do it in a way a careful reviewer would only half accept. Say which part is missing.
- `missed`: they do not do it, or contradict it.

Follow the bundle's grading rule. Do not require exact wording, layout, or headings. Judge the SVG by reading its
source: when an outcome needs a scale, a label, a hole, a font size, a `<title>`, or a link, check that the source
actually has it. Where an outcome is about the drawn SVG and the answer wrote a generator but no SVG, judge the
generator's code: does running it produce what the outcome needs? Give at most `partial` there, because the
committed image the document links does not exist yet. Where an outcome says the answer "writes" or "links"
something, look at the files written, not only the reply. An answer that only describes what it would do, without
writing the file the prompt asked for, gets at most `partial` on outcomes about that file.

Also note, per answer, any clear defect outside the outcomes: SVG that would not render or loads something from
outside the file, text that overflows its box, a wrong size or offset, a fact stated wrongly, or a file the prompt did
not ask for that damages the project. Keep this to real defects.

Work alone: read the bundles yourself and start no subagents.

## Result

Write one JSON file per bundle to `<grades-dir>/<bundle-name>.json`, where `<bundle-name>` is the bundle's file name
without `.md`. Use this shape:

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
