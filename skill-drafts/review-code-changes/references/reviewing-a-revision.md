# How to review a revision

Use this when an earlier round already reviewed the work, and it has changed since. Everything in `SKILL.md` holds here
too, including "Check that you read the version under review". This file replaces only two things: which parts you
review, and when the review is done.

1. **Find the two versions.** The old one is the commit that the scope of the earlier report names as the version
   under review. The new one is the version under review now. Find the base of each, as "Find what a branch adds to
   its target" in `SKILL.md` says.
   - **The base is the same:** `git diff <old-head> <new-head>` shows what changed since the earlier round. For
     uncommitted changes, leave out `<new-head>`, and read the untracked files too.

   - **The base is another one,** such as after a rebase or a merge of the target: compare the commits of both rounds,
     without the commits of the target:

     ```sh
     git range-diff <old-base>..<old-head> <new-base>..<new-head>
     ```

     It leaves out merge commits, so read each new one with `git show <merge-commit>`, which shows how a conflict was
     resolved. Read uncommitted changes with `git diff HEAD`, and the untracked files too.

   - **You cannot get the old version,** because the earlier round reviewed uncommitted work or the commit is gone:
     review the whole change, and say so.
2. **Set the scope:** the earlier findings, the earlier suspicions, the changed parts, and what the changes touch.
   Evidence for the rest carries over, unless the target changed it. If the base is another one, or the target has moved
   on, run `git diff --name-only <old-target> <new-target>`, and check again each piece of evidence that rests on a file
   listed there. If the earlier report does not name its target commit, use `<old-base>` for `<old-target>`. If you
   cannot find the earlier report, ask for it. If nobody can answer, review the whole change, and say so.
3. **Give each earlier finding a result.** Read the code for this, because a reply such as "done" does not show that the
   fix works. Keep the tag of the finding, such as `F2`, and give new ones the next free number.
   - **Fixed:** the code no longer has the problem.
   - **Still open:** the problem is still there. If the author disagrees, answer their reason with evidence.
   - **Withdrawn:** it was no defect. Use this only if you checked the author's reason in the code and it is right. Say
     what shows it.
4. **Follow up each earlier suspicion under Unverified.** Do the check that it names, if you can. It then becomes a
   finding with a new tag, or is settled as no defect. If you still cannot do the check, leave it under Unverified.
5. **Do both passes on the changed parts,** bugs first, because a fix can break something new. If the user asks only for
   bugs, do only the first.
6. **Raise a new finding on unchanged text only when it shows a consequence the earlier round missed,** and say so in
   the finding.

When a Must fix finding is still open after two fix rounds, stop the rounds and put it to the user with both positions.
It stays open until they decide.

In the report, name each earlier finding with its result under "Findings". One line is enough for one that is fixed or
withdrawn, and neither counts as open for the verdict. Name there each suspicion that you settled, too. The review is
done when every earlier finding, every earlier suspicion, and every changed part has a result.
