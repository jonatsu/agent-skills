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
  repeats the text, and fixed numbers of lines for the size of a change.
- The review asks for the same things as `coding-standards`, so that code written by it passes the review. An interface
  to an outside service is no needless layer, bringing the rules of all kinds together for a new kind belongs to that
  change, and one more branch in a repeated condition or new code in a file that is already too long is a finding.
- Flaws that I accepted after the test runs: a weaker model can miss a bug that shows only when a function is called
  twice, and GPT-6.2 Sol reported a misspelled package in a lock file without a warning that it can be harmful.
