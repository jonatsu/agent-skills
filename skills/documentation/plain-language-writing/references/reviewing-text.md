# How to review a text for people

A review tells the author where a reader will have trouble, and why. It does not change the text. Show a better wording
inside a finding, and edit the text itself only if the user also asked for that.

Read the text once from start to end as its reader, and note where you had to stop, go back, or guess. Then read it
again with the six points of "The reader-ready pass" in `SKILL.md`. Look at the grouping before the sentences, because
one point in the wrong place often explains several weak sentences.

Report a problem only if a reader could misread the passage, lose the thread, or miss something they need. That can also
be a fact that the text lacks, if the reader could do something wrong without it. Name the gap, and do not fill it. A
wording that you would only have chosen differently is no finding. A mark of AI writing, such as an em dash, can be a
finding about the text, but it never shows who wrote it. A phrase that the text quotes or discusses is no finding
either.

## Form of the report

Write the report in this order, and leave out a part that has no content:

1. Verdict: "Ready", "Ready after changes", or "Not ready", and one sentence that says whether the intended reader can
   use the text. "Ready" means that no "Must fix" finding is open, even if other findings are. If a "Must fix"
   finding is open, the verdict is "Ready after changes" when fixing the findings is enough, and "Not ready" when the
   text needs rework, or a decision that only the author can make.
2. Scope: what you read, how, and for which reader you judged it.
3. Findings: the most serious first, numbered F1, F2, and so on. Each one names its level, the place, the problem and
   what it does to the reader, the words that show it, and a fix.
4. Unverified: what you suspect but cannot show from the text, such as a number that looks wrong, and how to check it.
5. Next checks: what is still to do, such as a question to the author or a trial with a real reader.
6. What holds: at most two sentences about something specific that a revision should keep, and where it is.

Give each finding one of three levels. "Must fix" means that the reader gets something wrong or cannot use the text.
"Should fix" means that the reader gets there with effort that the text could save them. "Consider" is an optional
improvement. Report at most five "Consider" findings, and say how many of these you left out. Report all findings of
the other two levels. Give no scores or grades, because nobody measured anything.

If the user wants the report saved, put it where the project keeps its reviews, or in
`docs/reviews/YYYY-MM-DD-<subject>.md` if it has no such place.

## Example of a finding

The place, the quotation, and the fix in this example are made up:

```text
F1 (Must fix), section "Returning equipment", second paragraph: The text says "Returns are free", but the fee for
returns after 30 days stands two sections later, under "Notes". A reader who stops here expects to pay nothing.
Fix: move the sentence about the fee right after "Returns are free".
```
