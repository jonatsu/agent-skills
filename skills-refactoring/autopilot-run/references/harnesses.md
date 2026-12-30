# Unattended Runs by Harness

How each harness arms a goal loop, judges and ends it, and handles a prompt or question nobody answers. Find your
harness by the tools you hold and your system prompt, then read its section. This reference covers Claude Code 2.1.358,
Codex CLI 0.180.0, and Oh-My-Pi 19.8.14, checked on 2026-12-30 by reading source, bundle, or documentation. No program
was run. "Not settled" marks what the check could not decide, with what to do in either case. Confirm a detail that
matters with the harness's `--help` or changelog, because these features change between releases.

In the inputs below, replace `<condition>` with the whole condition on one line, and keep everything else as it is. In a
shell command, keep the single quotes, and write the condition without the character `'`. Inside double quotes, the
shell would run the text between backticks as a command.

## Contents

- Claude Code
- Codex CLI
- Oh-My-Pi
- A harness with no goal loop

## Claude Code

- **Arm:** hand the user `/goal <condition>`, up to 4,000 characters. The changelog names a higher limit than the
  documentation, so stay within 4,000. A goal does not change the permission mode, so an unattended run also needs auto
  mode, or allow rules for its commands, before the user leaves. `claude -p '/goal <condition>' --permission-mode auto`
  runs the whole loop in one invocation. Without a mode, `-p` starts in Manual, where a call that needs approval is
  denied. Leave `--bare` off a goal run. Not settled: whether `/goal` works with it.
- **Set it yourself:** use `SetGoal` only if it is in your tool list. It takes at most 500 characters. If the condition
  is longer, do not cut it, and hand over `/goal <condition>` instead. Call `SetGoal` while the user is there, because
  they are asked first unless their own words stated the goal. `GetGoal` returns the condition and the reason of the
  last "not met". Not settled: in which sessions these tools exist, such as under `-p` or in the background. If one is
  missing, hand over `/goal <condition>`, and read the condition in the run ledger.
- **Active goal:** a new goal replaces the active one. If you have no `GetGoal` to look for one, say above the input that
  it replaces a goal that is still active. `/goal clear` and `/clear` remove the goal. There is no `edit` or `resume`, so
  a changed condition needs a new `/goal <condition>`.
- **Judge:** a small model with no tools reads the conversation after every main-thread turn. When the conversation is
  too long, its earlier part is left out, so the closing evidence has to be recent. A rejection comes back as
  `Stop hook feedback` quoting the condition and the missing evidence. After 8 rejections in a row with no tool call in
  between, the goal pauses, still set. `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` changes that number. Turns without tool use also
  end the goal, so answer a rejection with work or with the missing evidence, not with a status line. The judge accepts
  a stop clause it can read in the condition. A fully parked run then ends, reported as "ended by its own stop rule".
- **Pause:** `PauseGoal` stops the loop until the user's next message. Park the blocker and continue instead.
- **Errors and limits:** an error that stays until somebody fixes it clears the goal, such as an expired login, no
  credit, or a model that is not available. Ask the user to check these before they leave. After an overloaded server or
  a dropped connection, there are three automatic retries, then the goal pauses. A rate or usage limit pauses it. If the
  session waits for a usage limit to reset, it continues then. A goal that is still active comes back when the session
  is resumed, with its counters at zero. After a cleared goal, the user enters `/goal <condition>` again.
- **Background work:** a running subagent or background shell defers the judge. Check-ins come after 30 minutes, then
  after 1 hour, then every 2 hours, and at most three idle check-ins fire between user prompts. A run left waiting only
  on a stalled lane can sit until the user returns. In an unattended session, a background command is stopped after 30
  minutes by default, and after 2 hours at most. Under `-p` with a text prompt, the default is 10 minutes. Split a command
  that needs longer. Under `-p`, background subagents are stopped 10 minutes after the last turn, so wait for their
  results before you end a turn. `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` changes that time.
- **Questions:** `AskUserQuestion` waits until answered unless the user set `askUserQuestionTimeout` (60s, 5m or 10m).
  The timeout never starts in a background session, under Remote Control, or in screen reader mode. It does not count
  down while the terminal reports that its window is focused.
- **Permission prompts:** an interactive prompt waits until answered, with one exception. Auto mode resumes prompting
  after 3 consecutive or 20 total classifier blocks, and the prompt after 3 consecutive ones waits two minutes, then
  blocks the action, and you go on. Under `-p`, a call that needs approval is denied, and `--permission-prompts none` also
  tells the model nobody can approve and removes `AskUserQuestion`. With that option or
  `permissions.denyInsteadOfPrompting`, the turn ends after 20 blocked or refused calls in a row, so park a step that
  keeps being denied.
- **Persistence:** after compaction, the project `CLAUDE.md` is re-read from disk. Invoked skill bodies are re-injected,
  most recent first, up to 5,000 tokens each and 25,000 in total. The condition returns only in the next judge feedback.
  Not settled: whether it is cut to 500 characters there. The run ledger has the whole condition in either case.
- **Subagents:** they never see the goal, and the judge never runs for them. A fork inherits the history that holds the
  kickoff message.
- **Settings to name:** `askUserQuestionTimeout`, allow rules for the run's commands, auto permission mode, and
  `permissions.denyInsteadOfPrompting` or `--permission-prompts none` for a `-p` run.

## Codex CLI

- **Arm:** there are two kinds of clients, and the input of one kind sets nothing in the other. You often cannot see
  which kind the user has, and goal tools in your tool list are no sign of either. The user can read it in the slash
  menu. Unless they have told you, hand over both forms, as in this example. Keep its wording and order:

  ````markdown
  Type `/goal` without sending it, and read its description in the slash menu.

  If it says "use persistent mode for long-running tasks", send these two messages, one after the other:

  ```text
  /goal
  ```

  ```text
  <condition>
  ```

  If it says "set or view the goal for a long-running task", send only this message:

  ```text
  /goal <condition>
  ```
  ````

  In the first kind, `/goal` alone turns persistent mode on, and `/goal` otherwise takes only `clear`, `edit`, `pause`,
  and `resume`. In the second kind, `/goal` alone only opens the goal menu, and the condition has up to 4,000
  characters. Stay within that limit, because the same condition has to work in both. If the condition then reaches you
  as a message on its own, without `/goal`, the user has used the first form, and the run is armed.

- **Wrong form used:** if an ordinary message reaches you that starts with `/goal` and carries the condition, no goal is
  set. If you have the goal tools, that message asks for a goal, so set it as the next point says. If not, send a progress
  message with the two inputs of the first kind. In either case, start the run, and keep working in the same turn until
  the condition or its stop clause holds.

- **Set it yourself:** call `create_goal` only when the user explicitly asks you to create the goal, after `get_goal`
  shows no unfinished goal. It fails while there is one. Then ask the user whether to remove that goal with
  `/goal clear`. The goal tools need a saved session. A budget that the user named goes into `token_budget`.

- **Where a goal continues:** turns in Plan mode do not continue a goal, so the user leaves Plan mode before arming.
  `codex exec` keeps running across an active goal's turns, except for runs with `--output-schema`, a resumed run in Plan
  mode, remote runs, and reviews. It can also fail with "Timed out waiting for the next goal turn to start.", so
  recommend an interactive session for a run overnight.

- **Judge:** you. If `get_goal` shows a goal, call `update_goal` with `complete` once every criterion has its closing
  evidence. Under the stop clause, a fully parked list counts as complete. `blocked` is for a blocker that has repeated
  for three consecutive goal turns, never for work that is merely hard or would benefit from clarification. Pause the
  goal only when the user asks. In persistent mode without a goal, treat the condition and its stop clause as your
  stopping condition. There, a final answer ends the turn, and a message in between goes through a tool. Give the report
  as the final answer, and only when the condition or its stop clause holds. Not settled: what the server does after
  that. If you are called again, say that the run has ended, and start no new work.

- **Other ends:** the runtime sets `blocked` after three empty automatic turns, after three turns whose `exec` commands
  all failed, and after an error that cannot be retried. A usage limit marks the goal as limited by usage, and a used-up
  budget ends the run. Interrupting in the terminal pauses the goal, and the user continues it with `/goal resume`.

- **Questions:** `request_user_input` exists in Plan mode, and in Default mode only behind an experimental feature. A
  question written as plain text ends the turn, and nobody answers it. Put the question in the run ledger and
  keep working.

- **Permission prompts:** in a terminal session an approval prompt waits for a person. `codex exec` rejects every
  approval and question request, and the model sees an error. `-a never` stops the interactive session from asking.

- **Persistence:** `AGENTS.md` is re-rendered after compaction. A loaded skill body is a hidden fragment that local
  compaction drops. The objective reaches the model as a `goal_objective` item, sent again only when it changes. It is
  cut at 10,000 tokens, so one of 4,000 characters arrives whole. When it is missing, call `get_goal`. In persistent mode
  without a goal, read the condition in the run ledger.

- **Subagents:** a subagent has its own empty goal, and its tokens count against the parent's budget. Whether it gets the
  parent's history depends on the model: the newer `spawn_agent` copies it by default, and the older one does not. Put
  the criteria into the brief in either case.

- **Settings to name:** the approval policy (`-a`), the sandbox mode, and a `notify` command that runs when a turn
  completes.

## Oh-My-Pi

- **Arm:** hand the user `/goal set <condition>`. To start a fresh interactive session in goal mode instead, hand over
  `omp --goal '<condition>'`. That command cannot be combined with `--print`, `--mode`, `--no-tools`, a message or
  `@file` on the command line, input from a pipe, a start in plan mode, or resuming, continuing, or forking a session. It
  needs the setting `goal.enabled`, which is on by default. An unattended run needs an open terminal session, or an RPC
  host with `goal.continuationModes` including `"rpc"`. Goal mode and plan mode exclude each other.
- **Active goal:** if you have the `goal` tool, look for a goal with `op: "get"`. `/goal set` replaces an active goal, and
  refuses while one is paused. The user then resumes or drops the paused goal first, or uses `omp --goal` in a fresh
  session. The tool's `create` fails while a goal exists. A budget that the user named goes into `/goal budget <N>`, or
  into `token_budget` of the tool. `/goal budget off` removes it.
- **Judge:** you, with `goal` `op: "complete"`. No other model checks it. Under the stop clause, a fully parked list
  counts as complete. To end the objective, use `complete`. Never call `drop` to change or end it, because it removes
  the `goal` tool. Do not call `pause` in a run, because the goal then waits for the user. Pausing seems to remove the
  tool too. Not settled: whether `resume` works after that. Park the blocker and continue instead.
- **Loop stop:** continuation stops when an automatic turn makes no tool call, or repeats both the calls and the results
  of the turn before. The same call with another result does not stop it. Repeating a status line ends the loop without
  completing the goal, so finish with `complete` instead. A continuation waits while background subagents or jobs run,
  and never fires while the input box holds text, so the user should leave it empty.
- **Other ends:** an interrupt, a used-up budget, a drop, or a resumed session stops or pauses the goal, so the user
  leaves the session open. Not settled: what a failed request to the model does to the goal. If the user finds the goal
  paused, they resume it. If it is gone, they enter `/goal set <condition>` again. The run ledger shows where to go on.
- **Questions:** in the terminal interface, `ask` waits forever unless the user set `ask.timeout`. When that time is up,
  the preselected answers are sent. Such an answer is not the user's decision, so park the question. Headless sessions
  have no `ask` tool.
- **Permission prompts:** the default approval mode is `yolo`, but `tools.restrictedFolders` and any `tools.approval`
  rule set to prompt still ask, and a prompt with no interface fails.
- **Persistence:** the objective is re-sent before every prompt in a `<goal_context>` block. `AGENTS.md` and `RULES.md`
  sit in the rebuilt system prompt. A loaded skill body can be summarized away at compaction and is not re-injected. The
  run ledger's copy of the run rules is the one that survives.
- **Subagents:** they have no goal, and they drop every `AGENTS.md`. The `task` tool requires a `context` in its batch
  form, which is the default. Put the shared goal text there, or into the task itself in the other form. Put a rule a lane
  must follow in the same place or in `RULES.md`.
- **Settings to name:** `ask.timeout`, `tools.approvalMode`, and `--max-time` to bound the session.

## A Harness With No Goal Loop

Nothing resumes you when a turn ends. Keep working in the same turn until the end condition holds. Use the same run
ledger and run rules, and end with the same close-out and report.
