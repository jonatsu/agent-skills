# The job of `review-code-changes`

## Agreed job

`review-code-changes` checks a change to code before it is merged, such as a diff, a branch, or a pull request, and
reports what stands in the way. It is for everyone who wrote the change or has to approve it, and for the review
subagent.

It first asks whether the change works: bugs, broken project rules, missing tests, and what the change forgot. Then it
asks whether the next person can understand and change the code. Both end in one report with one verdict, the most
serious findings first. A remark about a name never stands above a bug.

It reports only what it can show in the code, and says which defects were there before. It changes nothing unless the
user asks for a fix.

It is useful because agents otherwise trust code that only looks right, miss callers that the change breaks, and fill
the report with matters of taste.

## Decisions

- One review and one reviewer instead of two. Both read the same change, and two reports with two verdicts let a
  problem fall between them or appear twice.
- The risk of one reviewer is that it buries a real bug under remarks about names. So it checks correctness first,
  then maintainability, and the serious findings stand on top.
- Every review covers maintainability, unless the user asks only for bugs. I want this done always, to keep the code
  lean. So the review also asks what the change could leave out or do more simply.
- Each finding shows how sure the agent is, in words. I wanted to keep the confidence in some form, but a number such
  as 83 looks measured, and nobody measured it:
  - High: the agent can show the case in which the code fails, or the rule that it breaks.
  - Medium: the code points clearly to a problem, but one named thing is unchecked.
  - Low: only a suspicion. It stands under "Unverified" with the check that would settle it, and only if it would be
    serious.
- The code itself has to check its input where it comes in, and handle the edge cases that can really happen. The
  review asks for this in every change. If such a guard is missing, the finding asks for the guard in the code, and a
  test alone does not settle it. Agents used to write a test for every case they could think of, however unlikely,
  while the code did nothing about the likely ones. So how likely a case is, and what it would cost, decides whether
  it needs a guard, a test, or nothing. Too many tests for unlikely cases are a finding too.
- The name `code-change-review` was unclear, because people ask "a change to what?". `code-review` is the name of a
  command in Claude Code.
- These old parts stay: the scope, reading the intent first, checking each changed part and what was left out, a fresh
  session if the agent wrote the change itself, checking a revision again, the report, and posting to a pull request
  only on request.
- The maintainability review of `coding-standards` moves here. The standards themselves stay there.
- The reviews for security, architecture, and conformance with a spec stay separate. This skill recommends them when a
  change needs one.
- New, from the skill `code-review-and-quality` in <https://github.com/addyosmani/agent-skills>, at commit
  `abeb209c43eb9fff62ab078d48c16d8d11d6257c`:
  - Defects that were there before are marked as such.
  - The agent checks that the files are the version under review before it takes evidence from them.
  - An upgrade of a dependency is reviewed as a change of code, with its changelog and the whole difference in the
    lock file.
  - A change that is too big or mixes two things gets a suggestion for splitting it.
- Not taken from there: response times, rules for disputes between people, the table of excuses, the checklist that
  repeats the text, and fixed numbers of lines.

## Open work

- **Next step:** the final review by me. When I call the skill finished: make the switch below, take out this section,
  and write down what the work taught.

- **Done:** a clean session wrote the first version. Both reviews are done, and round 1 repaired their findings,
  except that `git status` can refresh the index. Round 2 gave the needless tests their own section, and shortened and
  grouped `SKILL.md`. Both validators pass, and the Git commands work in a throwaway repository. The commands for a
  pull request are checked only against the help of `gh`.

- **Test runs left:** 0 of 12. The two after round 2 come on top. What the runs showed, each on a made-up change:

  - Garden change with planted mistakes: the old reviews and the new skill found all of them with Sonnet 5.6. Sol
    found all with the new skill. Haiku 5.5 missed that a plot can be offered twice. The new report has one verdict,
    the old one has two.
  - Library update, mixed with two other changes: Sonnet found everything. Sol did not say that the misspelled package
    could be harmful, and left the renamed file out of its split.
  - Small good change: Sonnet first called a short condition that stands in two places a Must fix. After a repair of
    that rule, the verdict was Ready.
  - Change without guards and with needless tests, after round 1: Sonnet, Haiku, Sol, and Terra all asked for the
    guard in the code, and found the commits although the request named no branch. Sonnet and Haiku named the needless
    tests, Sol only those that repeat each other, and Terra none.
  - The same change after round 2: Sol and Terra each named five needless tests, and still asked for the guards.

- **Untested:** a real pull request, and posting to one. Staged changes, a pasted patch, a second round, a migration,
  and a diff of thousands of lines. Whether the skill loads by itself.

- **Repair rounds used:** 2 of 2.

- **When the new skill replaces the old one:**

  - `code-change-review` goes, and its name changes in `implementation-planning`, `incremental-implementation`,
    `docs-code-sample-standards` with its evaluation cases, `docs/engineering-pipeline.md`, `TODO.md`, and the
    descriptions of `project-quality-review`, `architecture-review`, and `coding-standards`.
  - `skill-writing` uses `code-change-review` as an example of an unclear name. That stays true.
  - `references/maintainability-review.md` of `coding-standards` goes, with the line in its `SKILL.md` and the part of
    its description on reviewing a change.
  - In agent-setup, another session replaces the subagents `code-reviewer` and `clean-code-reviewer` with one, for
    Claude Code, Codex, and Oh My Pi. The test subagent, the hook's list of reviewers, the tests, and the README name
    the old one too. That session needs the finished skill first.
