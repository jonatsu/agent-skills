# Unattended Runs by Harness

How each harness arms a goal loop, judges and ends it, and handles a prompt or question nobody answers. Find your
harness by the tools you hold and your system prompt, then read its section. This reference covers Claude Code 2.1.326,
checked on 2026-11-19, and Codex CLI 0.178.0 and Oh-My-Pi 19.2.1, checked on 2026-12-20, each by reading its source,
bundle, or documentation. Confirm a detail that matters with the harness's `--help` or changelog, because
these features change between releases.

## Contents

- Claude Code
- Codex CLI
- Oh-My-Pi
- A harness with no goal loop

## Claude Code

- **Arm:** hand the user `/goal <condition>`, up to 4,000 characters. `claude -p "/goal <condition>"` runs the whole
  loop in one invocation. The model-side `SetGoal`, `GetGoal` and `PauseGoal` tools exist only when a remote flag
  enables them, never under `-p`, in background sessions, or in subagents. Leave `--bare` off a goal run, because it
  skips the hooks the loop runs on.
- **Judge:** a small model with no tools reads the recent transcript after every main-thread turn. A rejection comes
  back as `Stop hook feedback` quoting the condition and the missing evidence. After 8 rejections in a row the goal
  pauses, still set. The judge accepts a stop clause it can read in the condition, so a fully parked run ends as met.
- **Background work:** a running subagent or background shell defers the judge. Check-ins start after 30 minutes, and at
  most three idle check-ins fire between user prompts. A run left waiting only on a stalled lane can sit until the user
  returns.
- **Questions:** `AskUserQuestion` waits until answered unless the user set `askUserQuestionTimeout` (60s, 5m or 10m).
  The timeout never starts in a background session or under Remote Control.
- **Permission prompts:** an interactive prompt never resolves on idle. Auto mode resumes prompting after 3 consecutive
  or 20 total classifier blocks. Under `-p`, a call that needs approval is denied, and `--permission-prompts none` also
  tells the model nobody can approve and removes `AskUserQuestion`.
- **Persistence:** after compaction, the project `CLAUDE.md` is re-read from disk. Invoked skill bodies are re-injected,
  most recent first, up to 5,000 tokens each and 25,000 in total. The condition returns only in the next judge feedback,
  cut to 500 characters when it already appears in the transcript.
- **Subagents:** they never see the goal, and the judge never runs for them. A fork inherits the history that holds the
  kickoff message.
- **Settings to name:** `askUserQuestionTimeout`, allow rules for the run's commands, auto permission mode for an
  interactive goal run, and `permissions.denyInsteadOfPrompting` or `--permission-prompts none` for a `-p` run.

## Codex CLI

- **Arm:** since 0.178.0 the inputs depend on the chat, and each form sets nothing in the other kind. A new interactive
  chat whose model list offers persistent mode starts with goals off, so tool search finds no goal tools. There, hand
  the user `/goal` on its own, which turns persistent mode on, then the condition as their next message;
  `/goal <objective>` would arrive as an ordinary prompt. When tool search finds the goal tools, hand
  `/goal <objective>`, up to 4,000 characters; there, `/goal` alone only opens the goal menu. When you cannot tell,
  give both, and say the first applies when the slash menu describes `/goal` as "use persistent mode for long-running
  tasks". The goal tools need a saved session. Call `create_goal` only when the user explicitly asks you to create the
  goal, after `get_goal` shows no unfinished goal. `codex exec` keeps running across an active goal's turns, except
  for Plan-mode resumes and runs with `--output-schema`.
- **Judge:** you. In persistent mode no goal object exists, and the session samples you again after each answer.
  Treat the condition and its stop clause as your stopping condition, and end with the report. With a goal object,
  call `update_goal` with `complete` once every criterion has its closing evidence. Under the stop clause, a fully
  parked list counts as complete. `blocked` is for a blocker that has repeated for three consecutive
  goal turns, never for work that is merely hard or would benefit from clarification. The runtime also sets `blocked`
  after three empty automatic turns, or three turns whose commands all failed.
- **Questions:** `request_user_input` exists in Plan mode, and in Default mode only behind an experimental feature. A
  question written as plain text ends the turn, and the loop starts another one. Put the question in the run ledger and
  keep working.
- **Permission prompts:** in a terminal session an approval prompt waits for a person. `codex exec` rejects every
  approval and question request, and the model sees an error. `-a never` stops the interactive session from asking.
- **Persistence:** `AGENTS.md` is re-rendered after compaction. A loaded skill body is a hidden fragment that local
  compaction drops. The objective reaches the model as a `goal_objective` item, cut at 1,000 tokens and sent again only
  when it changes. When it is missing or truncated, call `get_goal`.
- **Subagents:** a subagent has its own empty goal, and its tokens count against the parent's budget. The default
  `spawn_agent` copies the parent's history, so the child sees the goal text there but no goal state.
- **Settings to name:** the approval policy (`-a`), the sandbox mode, and a `notify` command that runs when a turn
  completes.

## Oh-My-Pi

- **Arm:** hand the user `/goal set <objective>`, or `omp --goal <objective>` to start a fresh interactive session in
  goal mode. A goal cannot run under `--print`. An unattended run needs an open terminal session, or an RPC host with
  `goal.continuationModes` including `"rpc"`. Goal mode and plan mode exclude each other.
- **Judge:** you, with `goal` `op: "complete"`. No other model checks it. Under the stop clause, a fully parked list
  counts as complete. To end the objective, use `complete`. Never call `drop` to change or end it, because it removes
  the `goal` tool.
- **Loop stop:** continuation stops when a turn repeats the previous turn's tool calls or makes no tool calls. Repeating
  a status line ends the loop without completing the goal, so finish with `complete` instead. A continuation waits
  while background subagents or jobs run, and never fires while the input box holds text, so the user should leave it
  empty.
- **Questions:** in the terminal interface, `ask` waits forever unless the user set `ask.timeout`. Headless sessions
  have no `ask` tool.
- **Permission prompts:** the default approval mode is `yolo`, but `tools.restrictedFolders` and any `tools.approval`
  rule set to prompt still ask, and a prompt with no interface fails.
- **Persistence:** the objective is re-sent before every prompt in a `<goal_context>` block. `AGENTS.md` and `RULES.md`
  sit in the rebuilt system prompt. A loaded skill body can be summarized away at compaction and is not re-injected. The
  run ledger's copy of the run rules is the one that survives.
- **Subagents:** they have no goal, and they drop every `AGENTS.md`. The `task` tool requires a `context` that carries
  the shared goal text. Put a rule a lane must follow in that context or in `RULES.md`.
- **Settings to name:** `ask.timeout`, `tools.approvalMode`, and `--max-time` to bound the session.

## A Harness With No Goal Loop

Nothing resumes you when a turn ends. Keep working in the same turn until the end condition holds. Use the same run
ledger and run rules, and end with the same close-out and report.
