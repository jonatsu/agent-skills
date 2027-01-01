# How to review a revision

Use this when an earlier round already reviewed the work, and it has changed since. Everything in `SKILL.md` holds here
too, except the scope and the rule for when the review is done.

1. **Set the scope:** the earlier findings, the changed parts, and what the changes touch. Evidence for the rest carries
   over. If you cannot find the earlier report, ask for it. If nobody can answer, review the whole change, and say so.
2. **Check each earlier finding** as fixed or still open. Read the code for this, because a reply such as "done" does
   not show that the fix works. Keep the tag of the finding, such as `F2`, and give new ones the next free number.
3. **Do both passes on the changed parts,** bugs first. A fix can break something new.
4. **Raise a new finding on unchanged text only when it shows a consequence the earlier round missed,** and say so in
   the finding.

When a Must fix finding is still open after two fix rounds, stop the rounds and put it to the user with both positions.
It stays open until they decide.

In the report, name each earlier finding with its result under "Findings". One line is enough for a fixed one. The
review is done when every earlier finding and every changed part has a result.
