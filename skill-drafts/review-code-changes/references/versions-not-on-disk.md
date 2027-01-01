# How to review a version that is not in the folder

Use this for commits when the folder holds another version or has uncommitted changes, for staged changes only, and
for a pasted patch. Tests and the language server see the files in the folder, so use them only in a temporary copy,
as the last section says. If you make no copy, name each check that stays open under "Next checks".

## Commits

- **Read a file:** `git show <head>:<path>`, with the path from the top folder of the repository
- **Search:** `git grep -n '<name>' <head>`, in the top folder of the repository

If the reviewed branch is checked out here with uncommitted changes, say in the scope that you left them out.

## Staged changes only

The base is `HEAD`, and the version under review is what is staged. Files in the folder can have later changes that are
not staged, so do not take evidence from them.

- **Read the change:** `git diff --cached`
- **Read a whole file:** `git show :<path>`, with the path from the top folder of the repository
- **Search:** `git grep --cached -n '<name>'`, in the top folder of the repository

If a staged file uses something that exists only in an unstaged change or an untracked file, report it, because the
commit will not contain it. Say in the scope that you did not review the unstaged changes.

## A pasted patch

1. Save the patch, unchanged, in a new temporary folder outside the repository.
2. Take the commit that the user or the patch names as the base. If neither names one, take `HEAD`, and say so in the
   scope. Make a copy of that commit, as the next section says.
3. In the copy, run `git apply --index '<patch-file>'`, with the full path of the saved patch. If a part does not fit,
   the command changes nothing. If it works, the copy is the version under review: read, search, and test there. In
   the copy, `git diff --cached` shows the change.
4. If the patch does not fit, do not change it to make it fit. Ask for the base commit. If nobody can answer, or there
   is no repository, review the text of the patch, and say in the verdict sentence what you could not check, such as
   the callers.

## Make a temporary copy

Tests and installations run the code of the change. If it comes from someone outside the project, ask the user before
you run any, because the code could harm their computer.

1. Make a new folder outside the repository, such as with `mktemp -d`. `<copy>` is the full path of a folder inside it
   that does not exist yet.
2. Make the copy:
   - **Of a commit:** `git worktree add --detach '<copy>' <commit>`
   - **Of the staged version:** `git checkout-index --all --prefix='<copy>/'`, in the top folder of the repository. Keep
     the slash at the end. This copy is no Git repository.
3. Read, search, and run tests in the copy. If the language server cannot open it, use the text search alone, and say so
   in the scope.
4. The copy has no ignored files, such as installed packages and local settings. If a test needs packages, install
   them only inside the copy, at the versions in the lock file. A test that fails only because something is missing in
   the copy is no finding. Name it under "Next checks".

Remove the copy when the review is finished or stops halfway. For the copy of a commit, first run
`git worktree remove --force '<copy>'`. It needs `--force` if a patch or a test changed files there. Then delete the
temporary folder from step 1. Never remove another folder or worktree, because it can hold somebody's work.
