---
name: autopilot-run
description: Set up and run an agreed task list unattended, then report when the user returns, without stalling on permission prompts or questions nobody can answer. Use when the user says to keep going without them, work through a list overnight or while they are away, or run on autopilot, and when such a run resumes after compaction. Not for writing a goal condition alone (defining-goals), planning the list (implementation-planning), or handing work to another session or person (session-handoff).
license: MIT
metadata:
  author: Joonas Onatsu
---

# Autopilot Run

An autopilot run works through a task list the user agreed, while nobody watches. The user's absence changes
three things. A permission prompt or a question dialog waits forever, so the run must never raise one. A decision
the user would normally make must be found in the documents, made reversibly, or parked. The run must end on its
own, at a point the user can read in one pass when they return.

The user's request to keep going without them starts the handover below, not the run. The run starts once the goal
loop is armed, or, on a harness with no goal loop, once the handover is done. After a compaction, read the run ledger,
and the goal where the harness can read it back: an armed run goes straight to the run rules, and an unarmed one
finishes the handover first. The list may arrive now, sit in a file they name, or be one
settled earlier in the conversation. The list is the settled design, and each item is a
confirmed draft. Build each item without drafting it first. When a plan governs the run, the list's items are its
units. Run, unit, slice, and follow-up mean what `implementation-planning`'s Planning Terms define.

## Hand Over Before the User Leaves

Work through these steps while the user can still answer. Each one removes a stall the run cannot recover from
alone.

1. **Create the run ledger.** Name the file that holds the list. Keep progress, judgement calls, and parked
   questions in a run ledger: a working file for this run only, named `autopilot-run-ledger-<YYYY-MM-DD-HHMM>.md`
   with the run's start time. Put it in the project's folder for untracked working files. Where the project has
   none, ask the user where it goes, recommending `.scratch/` at the repository root, or in the working directory
   outside a repository, and create the folder only once they agree. In a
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

2. **Write the goal condition.** The `defining-goals` skill owns the condition's form; write it with that skill when it
   is available. Name the run ledger's path in it, so a resumed run finds the ledger, and give it three parts:

   - the end state: every item has a landed commit, or its parked question, blocker, or user-run step is committed
     where step 1 settled open items go;
   - the closing evidence: a command whose output proves the end state, run after the last commit. For example,
     `git status --short` prints nothing and the test command exits 0;
   - the stop clause: the goal also counts as met when every remaining item waits on a blocker only the user can
     remove. Record each such blocker in the run ledger. End the run at such a stop; do not continue or retry.

   Add the boundaries the run keeps, such as no push, no deploy, and no real credentials. Pair them with the
   instruction "park those steps and continue". Without the stop clause, a judge keeps rejecting a run that can
   only wait, and the agent repeats a status line for hours.

3. **Preflight the commands.** List the commands the run will need: tests, builds, commits, and anything a subagent will
   run. Run each one once now, in the exact shape the run will use, and watch for a prompt. For a push or deploy, run
   its dry form, such as git push --dry-run; when it has none, park the items that need it. Use git commit --dry-run for
   a commit. When one prompts, rewrite it into a shape that does not, or ask the user to allow it. When neither works,
   park the items that need that command, with every item that depends on them, before arming. Confirm that anything the
   run needs unlocked lasts until morning, such as a commit-signing agent or an MCP server login.

4. **Name the harness settings.** Identify the harness from your tool list and system prompt, then read its section of
   [references/harnesses.md](references/harnesses.md), or "A Harness With No Goal Loop" when it has none. Some settings
   make a stall end on its own, such as a question-tool timeout or allow rules for the run's commands. Name the ones
   that apply. Changing them is the user's decision, so leave them unchanged.

5. **Hand over the arming inputs.** Write the exact inputs that arm the goal loop on the condition, as the harness
   section gives them, each in its own fenced block in the order the user enters them. Put the whole condition in
   the block that carries it. End the turn with those blocks as the last thing in your reply, and start the first
   item only once the user arms the loop. Work started first buries the inputs, and the user leaves without them.
   When the section lets you set the goal yourself and the tool loads, set it and read it back instead; when either
   fails, hand over the inputs. On a harness with no goal loop, skip this step.

The handover is done when all of these hold:

- the run ledger names the list, holds the run rules, and Git ignores it;
- the destination for open items is settled;
- the condition has all three parts;
- every preflight command ran without a prompt, or the items that need it are parked;
- the user knows which harness settings apply;
- your reply ends with the arming inputs, the goal is set and read back, or the harness has no goal loop.

## During the Run

These are the run rules. Copy them into the run ledger in step 1.

- **Answer from the documents.** Look for the answer to a question in the task document, the files it names,
  its plan, and the ledgers. A question they settle is answered.
- **Make reversible calls yourself.** Record each judgement call in the run ledger with its reason and how to undo
  it, and in the commit message of the change it shapes.
- **Park what only the user can answer.** Write the question in the run ledger with the options and your
  recommendation. Then take the next item that does not depend on it. Park the question instead of opening a
  question dialog, because nobody will answer it.
- **Park a step you were not cleared to take.** A step that is irreversible, reaches beyond this machine, or leaves the
  list's scope goes in the run ledger as a parked question, and the run continues with every item that does not depend on
  it.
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

Nothing in the run ledger is worth keeping once the run ends: landed items and judgement calls already sit in their
commits. Close out in this order:

1. Move the open items where step 1 settled: each parked question with its options and your recommendation, each
   blocker with what removes it, and each step the user must run with its instructions. Use `work-tracking-docs`
   where it is available, and commit them on their own.
2. Run the closing evidence after that last commit, because a check that passed before a later edit proves nothing.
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
