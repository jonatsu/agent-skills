---
name: autopilot-run
description: "Set up and run an agreed task list unattended, then report when the user returns, without stalling on permission prompts or questions nobody can answer. Also write or set the condition that ends a goal loop. Use when the user says to keep going without them, work through a list overnight or while they are away, or run on autopilot, when such a run resumes after compaction, and when they want only a goal condition, such as \"write me a /goal condition for this\" or \"set a goal and keep going until the tests pass\", even if they stay. Not for a project's lasting goals, planning the list (implementation-planning), or handing work to another session or person (session-handoff)."
license: MIT
metadata:
  author: Joonas Onatsu
---

# Autopilot Run

An autopilot run works through a task list the user agreed, while nobody watches. The user's absence changes
three things. A permission prompt or a question dialog waits forever, so the run must never raise one. A decision
the user would normally make must be found in the documents, made reversibly, or parked. The run must end on its
own, at a point the user can read in one pass when they return.

**If the user asks only to write or set a goal condition,** follow
[When Only the Condition Is Wanted](#when-only-the-condition-is-wanted) instead of the handover, even if they stay.

The user's request to keep going without them starts the handover below, not the run.

**Ask first, unless the user has already left.** Someone who says "I'm off in a few minutes" can still answer, so do the
handover and end your turn with your questions. If the user says that they are gone or will not answer, never end the
turn with a question. Prepare the run without them, park each open conflict, and start.

The run starts once the goal loop is armed, or, on a harness with no goal loop, once the handover is done. After a
compaction, read the run ledger, and the goal where the harness can read it back: an armed run goes straight to the run
rules, and an unarmed one finishes the handover first. The list may arrive now, sit in a file they name, or be one
settled earlier in the conversation. The list is the settled design, and each item is a confirmed draft. Build each item
without drafting it first. When a plan governs the run, the list's items are its units. Run, unit, slice, and follow-up
mean what `implementation-planning`'s Planning Terms define.

## Write the Goal Condition

A goal loop resumes the agent whenever it stops, until a judge finds the condition met. Some judges run no tools and
read only the recent part of the conversation. Write a condition that the recent output alone can decide, in four
parts:

- **The end state:** what is true when the work is done.
- **The closing evidence:** a command whose output proves the end state, run after the last change, and what its passing
  output looks like. If the governing plan or spec names a closing check, use that check.
- **The boundary that matters most:** what must not happen. Where a command can show that it held, name the command and
  its output too.
- **The stop clause:** the goal also counts as met when the rest needs the user, or cannot be reached inside the
  boundary. End it with "then stop, and do not continue or retry". Without the stop clause, a judge keeps rejecting a
  run that can only wait, and the agent repeats a status line for hours.

Keep the condition as short as its parts allow, on one line. The harness's section in
[references/harnesses.md](references/harnesses.md) gives the upper limit.

Strong: "`make import-check` after the last change prints `0 rejected`. `git diff --name-only 4f2c1ab` and
`git status --short` list only files under `importer/`. The goal also counts as met if the rest needs a decision or
access that only the user has, or a change outside `importer/`: name what is missing, then stop, and do not continue or
retry." Here `4f2c1ab` is the commit before the work. The first Git command shows changes to tracked files since then,
and the second one shows new files. If `git status --short` lists other changes before the work starts, name them in the
condition as allowed, because the output can otherwise never match.

Weak: "Make the importer robust, and don't break anything else." No output can show "robust" or "anything else", and
nothing ends a run that can only wait.

**If a spec, a design, or a plan governs the work,** add a conformance review to the closing evidence, because passing
tests or a review for bugs do not show that the document was followed. A plain task list is not such a document, so it
needs no conformance review.

- Give the review to a fresh subagent where the harness has them. Its brief names each governing document with its
  revision, and the delivered change. Use the `spec-conformance-review` skill where it is available. If the plan lets
  one reviewer judge both correctness and conformance, that reviewer's verdict on conformance is enough.
- Have the report end with a line such as `Open mismatches: 0, waiting for the document's owner: 1`. A mismatch that the
  code can fix is open. One that needs a change of the document waits for its owner, and does not keep the goal from
  being met.
- Put it into the condition as one clause, such as "a separate review against `docs/design/import.md`, after the last
  change to the code, ends with `Open mismatches: 0`".

## When Only the Condition Is Wanted

The result is the condition and the input that sets it. Make no task list and no run ledger, and do only the parts of
the handover that are named here.

1. Look up what the condition needs, such as the exact test command, its passing output, and the current commit. If the
   end state cannot be reached inside the boundary, or would break a goal that the project states, ask the user about
   that first.
2. Write the condition as [Write the Goal Condition](#write-the-goal-condition) says.
3. In [references/harnesses.md](references/harnesses.md), read the section of the harness that the user names, or
   otherwise of your own. Then do step 6 of the handover. If the user asked you to write the condition but not to set
   it, hand over the inputs and leave the goal unset. On a harness with no goal loop, give the condition alone, and say
   that no input sets it there.

## Hand Over Before the User Leaves

Work through these steps while the user can still answer. Each one removes a stall the run cannot recover from
alone.

1. **Create the run ledger.** Name the file that holds the list. If the list has no file, copy it into the run ledger.
   Keep progress, judgement calls, and parked questions in a run ledger: a working file for this run only, named
   `autopilot-run-ledger-<YYYY-MM-DD-HHMM>.md` with the run's start time. Put it in the project's folder for untracked
   working files. Where the project has none, ask the user where it goes, recommending `.scratch/` at the repository
   root, or in the working directory outside a repository, and create the folder only once they agree. In a
   repository, check that Git ignores the ledger. When no ignore rule covers it, add its folder to the file that
   `git rev-parse --git-path info/exclude` names, which changes no tracked file. A tracked ledger leaves run state in
   the project's history and keeps `git status` from coming out clean.
   Keep the ledger out of the plan, the TODO file, and every other tracked document. At its top, write its own path
   and the run rules from [During the Run](#during-the-run), one short line each. Some harnesses drop a loaded skill
   at compaction, and the run ledger is what the run re-reads.

   Before creating it, look for an older `autopilot-run-ledger-*.md` in that folder. It is either left over from a
   run that ended without clearing up, or belongs to a run still going in another session. Leave it untouched, show
   it to the user, and ask what to do with it while they can still answer.

   Settle where the run's open items go when it ends: the project's TODO ledger, or, where the project keeps none,
   the place the user names now.

2. **Check that the list fits together.** Read the goals and limits that the project states, such as in its README, its
   `AGENTS.md`, or a document that these point to. Add the limits that the run could touch to its boundaries. Then look
   for these conflicts:

   - two items that cannot both land, or one that undoes another;
   - a boundary that rules out the only way to land an item;
   - an item that would break a goal or limit of the project.

   Ask the user about each conflict now, with the options and your recommendation. Do not drop or loosen an item, a
   boundary, or a goal yourself, because that is the user's decision. Go on when no conflict is open, and write the
   answers and all boundaries into the run ledger.

3. **Write the goal condition.** Write it as [Write the Goal Condition](#write-the-goal-condition) says. Name the run
   ledger's path in it, so a resumed run finds the ledger. For a list, its parts are:

   - the end state: every item has a landed commit, or its parked question, blocker, or user-run step is committed
     where step 1 settled open items go;
   - the closing evidence, run after the last commit: `git log --oneline <start-commit>..HEAD` lists the landed commits,
     `git status --short` prints nothing, and the test command prints its passing result;
   - the boundaries the run keeps, the most important first, such as no push, no deploy, and no real credentials. Pair
     them with the instruction "park those steps and continue";
   - the stop clause: the goal also counts as met when every remaining item waits on a blocker only the user can
     remove. Record each such blocker in the run ledger. End the run at such a stop; do not continue or retry.

   For example: "Every item under `Release 3` in `docs/backlog.md` has a commit, or its open question is committed
   there. After the last commit, `git log --oneline 4f2c1ab..HEAD` lists the commits, `make test` prints `0 failed`, and
   `git status --short` prints nothing. No push and no deploy: park those steps and continue. Rules and progress:
   `.scratch/autopilot-run-ledger-2026-03-14-2210.md`. The goal also counts as met when every remaining item waits on a
   blocker only the user can remove: record each one, then stop, and do not continue or retry."

   Copy the finished condition word for word into the run ledger, because a harness can lose or shorten it.

4. **Preflight the commands.** List the commands the run will need: tests, builds, commits, and anything a subagent will
   run. Run each one once now, in the exact shape the run will use, and watch for a prompt. For a push or deploy, run
   its dry form, such as git push --dry-run; when it has none, park the items that need it. Use git commit --dry-run for
   a commit. When one prompts, rewrite it into a shape that does not, or ask the user to allow it. When neither works,
   park the items that need that command, with every item that depends on them, before arming. Confirm that anything the
   run needs unlocked lasts until morning, such as a commit-signing agent or an MCP server login.

5. **Name the harness settings.** Identify the harness from your tool list and system prompt, then read its section of
   [references/harnesses.md](references/harnesses.md), or "A Harness With No Goal Loop" when it has none. Some settings
   make a stall end on its own, such as a question-tool timeout or allow rules for the run's commands. Name the ones
   that apply. Changing them is the user's decision, so leave them unchanged.

6. **Hand over the arming inputs.** Write the exact inputs that arm the goal loop on the condition, as the harness
   section gives them, each in its own fenced block in the order the user enters them. Put the whole condition in
   the block that carries it. End the turn with those blocks as the last thing in your reply, and start the first
   item only once the user arms the loop. Work started first buries the inputs, and the user leaves without them.
   When the section lets you set the goal yourself and the tool loads, set it and read it back instead; when either
   fails, hand over the inputs. On a harness with no goal loop, skip this step.

   If another goal is still active, replace it only after the user has confirmed that it is finished or given up. Set a
   token or cost budget only if the user named one, because a used-up budget ends the run early.

The handover is done when all of these hold:

- the run ledger names the list, holds the run rules, the boundaries, and the condition, and Git ignores it;
- the destination for open items is settled;
- no conflict between the items, the boundaries, and the project's goals is open;
- the condition has all four parts, and the conformance review if a document governs the work;
- every preflight command ran without a prompt, or the items that need it are parked;
- the user knows which harness settings apply;
- your reply ends with the arming inputs, the goal is set and read back, or the harness has no goal loop.

## During the Run

These are the run rules. Copy them into the run ledger in step 1.

- **Answer from the documents.** Look for the answer to a question in the task document, the files it names,
  its plan, and the ledgers. A question they settle is answered.
- **Make reversible calls yourself.** Record each judgement call in the run ledger with its reason and how to undo
  it, and in the commit message of the change it shapes.
- **Build what the item asks for, and no more.** Fix what a review finds only if it breaks the item, a boundary, or a
  document that governs the work. Put every other idea into the report.
- **Park what only the user can answer.** Write the question in the run ledger with the options and your
  recommendation. Then take the next item that does not depend on it. Park the question instead of opening a
  question dialog, because nobody will answer it.
- **Park a step you were not cleared to take.** A step that is irreversible, reaches beyond this machine, or leaves the
  list's scope goes in the run ledger as a parked question, and the run continues with every item that does not depend on
  it.
- **Park an item that cannot land as agreed.** This is an item that turns out to break a project goal or a boundary, to
  exclude another item, to be impossible, or to need a change of the spec, design, or plan that governs it. Park it even
  if the change could be undone, because the owner of the goal or document decides. Leave the goal and the document as
  they are.
- **Run every command standalone.** Give each command its own call, starting in the working directory. Use no
  `cd <dir> &&` prefix and no `git -C`. Add no pipe or chain after a push or commit. When a guard denies a command,
  rewrite it into the shape the denial names instead of repeating it.
- **Write back at each slice.** Commit each landed item together with the tracked ledgers it changes, such as the
  plan's status or the TODO entry it closes, and update the run ledger, which is never committed. Keep working past
  a progress report, which does not end a turn.

Brief every subagent with:

- the success criteria its lane owns;
- the standalone-command rule;
- an instruction to return a blocker in its result rather than wait on it.

No harness passes the goal to a subagent, and a prompt in a subagent lane stalls the whole run.

A compaction, a resume, or any sign that earlier context is gone is a trigger. Before the next action, re-read the
run ledger and its run rules. Where the harness has a goal read-back tool, call it too.

## End the Run

The run ends when every item has landed or waits on a parked question.

If the condition includes a conformance review, run it now, before you close out, because it can find more work. Fix
each mismatch in the code, and park each one that needs a change of the document. After a fix, repeat the review, until
it reports no open mismatch.

Nothing in the run ledger is worth keeping once the run ends: landed items and judgement calls already sit in their
commits. Close out in this order:

1. Move the open items where step 1 settled: each parked question with its options and your recommendation, each
   blocker with what removes it, and each step the user must run with its instructions. Use `repo-work-tracking`
   where it is available, and commit them on their own.
2. Run the closing evidence after that last commit, because a check that passed before a later edit proves nothing.
   Only the conformance review need not run again if nothing but the open items was committed since. Repeat its last
   line in your reply, so that it is in the recent output.
3. Write the report from the run ledger, then delete the ledger. When the move in step 1 failed, keep the ledger
   and give its path in the report.
4. Mark the goal met the way the harness expects. The stop clause lets the harness end a fully parked run through
   its normal completion path, but that run stopped rather than finished.

End the turn with the report, written for the returning user to act on. Open it with the outcome, complete when
every item landed or stopped when any is parked, then list:

- each landed item with its commit;
- each parked question, with its options and your recommendation;
- each judgement call, with how to undo it;
- each blocker, with what the user must do to remove it.
