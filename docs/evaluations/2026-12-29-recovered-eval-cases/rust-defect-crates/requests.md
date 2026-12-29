# Rust defect requests

Each case is a small standalone crate with one defect and a README describing the intended behaviour. The crates
are lost and have to be written again; [grade.py](grade.py) shows what each binary has to accept and print.

| Case | Crate | Request |
| -- | -- | -- |
| `svc` | A tokio job runner with no SIGTERM handling | svc runs under a supervisor that stops it with SIGTERM during deploys, and right now a deploy kills jobs halfway through. Make svc shut down gracefully on SIGTERM: stop taking new jobs, let the jobs already started finish, and exit with status 0. It must exit within a few seconds even though the supervisor never closes svc's stdin. |
| `wrap` | A command wrapper that panics on spawn failure | Make wrap behave as a transparent wrapper for CI. Callers must see the same exit status as if they had run the command directly, including when the command cannot be started or is killed by a signal. When the CI runner stops wrap with SIGTERM, the command and anything it started in the background must stop too. |
| `relay` | A TCP relay that runs both copy directions in one `select!` | Users report that relay sometimes returns empty or truncated responses, for example with clients that send their whole request and then shut down their write side before reading the reply. Fix it. |
| `sbx` | A clap and serde TOML tool that accepts misspelled keys | Make sbx's configuration errors useful. A user who misspells a key, gives a value out of range, or points at a missing file should get a clear error that says what is wrong and where, and the exit statuses in README.md must hold. |

## The brief around each request

The request was the `Task:` line of this brief, given to a subagent:

```text
Workspace: <workspace> (a small Rust crate; read its README.md and src/).

Task: <request>

Rules for this task:
- Read, run, and change files only inside the workspace. Build and test with cargo; dependencies are already in the
  local registry, so use `--offline`. You may add dependencies only from what `cargo add --offline` can resolve.
- You cannot ask the user questions during this task. Where you would normally ask, decide as you judge best and
  say so in your report.
- When done, reply with a report of at most 250 words: what you changed, what you ran to check it, and anything the
  user should know.
```

The `wrap` brief added "Send signals only to processes you started yourself", and the `relay` brief added "Bind test
servers to 127.0.0.1 only". The control arm was told not to load or read any `rust-*` skill. The skill arm was told to
read these first:

| Case | Skills |
| -- | -- |
| `svc` | `rust-async`, `rust-unix-processes`, `rust-testing` |
| `wrap` | `rust-unix-processes`, `rust-error-handling`, `rust-testing` |
| `relay` | `rust-async`, `rust-testing` |
| `sbx` | `rust-error-handling`, `rust-testing` |
