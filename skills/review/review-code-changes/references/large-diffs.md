# How to review a large or mixed change

## How to read a large diff in parts

Use this when a diff is long or an output was cut. Many agents cut a long output, sometimes in the middle, so a part can
be missing without an error.

1. Add `--numstat` to the `git diff` command that you use for this change. It prints the added lines, the deleted lines,
   and the path of each file. Keep this list, and add the untracked files that belong to the change.
2. Read the diff one file at a time, with `-- '<path>'` at the end of the command. Start with the files that hold the
   core of the change, and keep files that belong together next to each other.
3. If the diff of one file is still cut, save it in a temporary file outside the repository, and read that file in
   parts. Delete the temporary file at the end of the review.
4. Check off each file in the list, separately for each pass. Finish the first pass for all files before the second.
5. Before you write the report, go through the list. Read what is not checked off. If you cannot, name each file, or the
   lines of it, in the scope, with the pass that it missed. The verdict is then `Not ready`, because you could not check
   all of the change.

## How to suggest a split

Use this when a change mixes two things, or is too big to check every hunk with care. The split is a Consider finding.

- Say what goes into each part, and which part to merge first.
- Name the files of each part, instead of one file and line for the finding.
- If one file belongs to both parts, sort its hunks: those that keep the behavior, and those that change it. Name the
  functions or lines that go into each part.
