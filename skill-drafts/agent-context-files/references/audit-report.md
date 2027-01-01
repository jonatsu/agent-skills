# How to report an audit

Change nothing during an audit. Run the check script, and compare each line with the project, as "Clean up old files" in
`SKILL.md` says. Then report these parts in this order:

1. **Verdict:** one of these, then one sentence on whether agents get true and needed instructions.
   - `Ready`: no Must fix finding is open.
   - `Ready after changes`: the listed fixes are enough.
   - `Not ready`: the files need rework, or a decision of the user.
2. **Scope:** the files, the agents that they are for, and how you checked: by reading, with the script, or in a session.
3. **Findings:** tagged `F1`, `F2`, and so on, with the worst first. Each has its place, what is wrong and what follows
   from it, the evidence, the fix, and one tier:
   - **Must fix:** agents act wrongly or miss a rule. Examples are a wrong command, a contradiction, a file that an
     agent of the project does not load, and two files that differ.
   - **Should fix:** the files cost more or go stale sooner than they need to, such as through duplicates or filler.
   - **Consider:** optional. Report at most five, and say how many you left out. Put all lines that only look
     unnecessary into one of these findings, each with its reason.
4. **Unverified:** what you suspect but could not show, each with the check that would settle it.
5. **Next checks:** what is still to run or to review.
6. **What holds:** only if something specific should survive the changes, in at most two sentences.

Give no scores or grades. At the end, offer to make the fixes. If the user wants the report saved, write it to
`docs/reviews/YYYY-MM-DD-<subject>.md`, or to the place where the project keeps its reviews.
