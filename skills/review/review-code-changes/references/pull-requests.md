# How to get a pull request and post to it

The commands with `gh` are for GitHub and need a signed-in `gh`. Check that with `gh auth status`. If `gh` is missing,
or the project is on another host, ask the user for the description, the target, and the last commit. Instead of
posting, give the user the text to post.

## Get the commits and the current target

Do not use `gh pr checkout`, because it switches the branch in the folder.

1. Read the description, the target, and the last commit:

   ```sh
   gh pr view <number> --json title,body,author,baseRefName,headRefOid,url
   ```

   `baseRefName` is `<target>`, and `headRefOid` is `<head>`.

2. Find the remote of the repository that the pull request belongs to with `git remote -v`. In a clone of a fork, it is
   often `upstream` and not `origin`.

3. Fetch the commits. This leaves the files in the folder and the local branches alone:

   ```sh
   git fetch <remote> pull/<number>/head
   git rev-parse FETCH_HEAD
   ```

   The second command has to print `<head>`. If it prints another commit, someone may have pushed in between, so start
   again at step 1. On GitLab, fetch `merge-requests/<number>/head` instead.

4. Go on with "Find what a branch adds to its target" in `SKILL.md`, which also fetches the current target.

If you cannot fetch the commits, `gh pr diff <number>` prints the change. Review it like a pasted patch, with
`references/versions-not-on-disk.md`.

## Post the findings or set the review state

These are separate permissions. Do only what the user asked for:

| The user asked you to | Do this |
| -- | -- |
| Post the findings | `gh pr review <number> --comment --body-file <report>` |
| Approve it or request changes, depending on the result | `Ready`: `gh pr review <number> --approve --body-file <report>`. The other two verdicts: the same with `--request-changes` |
| Approve it if it is ready | Approve it only if the verdict is `Ready`. Otherwise set no state, and tell the user why |

- **Right before you post or set a state,** run `gh pr view <number> --json headRefOid` again. If there are new commits,
  do neither. Tell the user that the review does not cover them.
- **On the user's own pull request,** GitHub may refuse both states. Then tell the user, and do not try another account
  or another way. Post the findings with `--comment` only if the user also asked you to post them.
- **If you cannot tell whether a command worked,** look at the pull request before you repeat it, because the findings
  could otherwise stand there twice.
