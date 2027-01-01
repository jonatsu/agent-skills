# Commands for clean sessions

These commands start a session of Claude Code or Codex that writes or reviews a skill, without personal instructions and
without installed skills. They are not for test runs. `skill-writing` says how to test a skill.

Both commands ran on 2027-01-01 for a review, with Claude Code 2.1.358 and Codex 0.180.0. The logs showed no personal
instructions and no skills, and the sessions changed nothing.

## Prepare the folder of the session

1. Make a folder `<work>` outside this repository, with only the files that the task needs, and a list of them. From a
   folder inside it, Codex read other files of the repository, and the record's open work could be among them.
2. Both commands hide all skills. So copy the skills that the task needs into `<work>`, and name them in the brief by
   path.
3. Copy the record without its section "Open work".
4. Keep the brief, the log, and the reply outside `<work>`.

Run each command inside `<work>`. Replace each placeholder together with its angle brackets, such as `<brief>` with the
path of the brief. Always set the model and the effort, because the clean home of Codex does not have the user's usual
settings.

## Claude Code

```bash
claude -p --safe-mode --disable-slash-commands --strict-mcp-config --no-session-persistence \
  --model <model> --effort high --tools "Read" \
  --verbose --output-format stream-json < <brief> > <log>
jq -r 'select(.type == "result") | .result' <log> > <reply>
```

This session can only read. To let it write files, replace `--tools "Read"` with
`--tools "Read,Write,Edit" --permission-mode acceptEdits`. It still has no shell and no access to the web.

## Codex

```bash
CODEX_HOME=~/.codex-clean codex exec --ephemeral --skip-git-repo-check -s read-only \
  --no-read-memories --no-subagents -c project_doc_max_bytes=0 -c skills.include_instructions=false \
  -m <model> --effort high --json -o <reply> - < <brief> > <log>
```

`~/.codex-clean` is a separate home with its own login, because Codex otherwise loads the user's global `AGENTS.md`. If
it is missing, ask the user to log in once:

```bash
mkdir -p ~/.codex-clean && CODEX_HOME=~/.codex-clean codex login
```

This session can only read. To let it write files, `-s workspace-write` exists in place of `-s read-only`. Nobody has
tried it for this work yet.

## After the session

- **Check the log.** In the Claude log, the line with `"subtype":"init"` lists the tools and skills of the session. A
  file that the session read shows as a `Read` call in the Claude log, and as a command in the Codex log.
- **After a session that wrote files,** compare the files in `<work>` with the draft before you copy them back. Never
  copy the record back, because the copy in `<work>` has no section "Open work".
