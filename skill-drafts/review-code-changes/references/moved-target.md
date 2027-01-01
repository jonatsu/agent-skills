# How to check a change against a target that has moved on

Use this when the target has commits that came after the base. The diff of the change does not show them, but the merged
code contains both. `<base>` and `<remote>/<target>` are the same as in `SKILL.md`.

1. List each name that the change renames, removes, newly calls, or gives another behavior, such as a function, an
   option, or a column.
2. For each name, run `git diff -G'<name>' <base> <remote>/<target>`. It shows the files in which the target gained or
   lost a line with that name. The name is read as a regular expression, so write `\` before a character such as `.` or
   `(`.
3. Look for these in the result, and open the file with `git show <remote>/<target>:<path>` if the diff is not enough:
   - a new caller that uses the old name or relies on the old behavior;
   - a function that the change calls, and that the target has removed, renamed, or changed;
   - the same thing added on both sides, such as a second migration with the same number.
4. Report what breaks after the merge as a finding of this change. Cite the line in the change, and the file and commit
   of the target that it conflicts with.
