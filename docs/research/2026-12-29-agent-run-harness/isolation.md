# Rootless Podman or microsandbox

Recommendation: rootless Podman. Tried on 2026-12-29 on Ubuntu 26.04.1 with Podman 5.7.0, microsandbox (`msb`)
0.7.13, Claude Code 2.1.358, and Codex 0.180.0. A local server played the model and every key was a dummy, so no
agent reached Anthropic or OpenAI.

## Results

| Point | Rootless Podman | microsandbox |
| -- | -- | -- |
| Agent over stdin and stdout, one shell tool call | Measured: Claude and Codex pass, and `codex app-server` answers `initialize`. One `podman run -i`. | Measured: both pass, but only as `create`, `exec --stream`, `rm`. `msb run` hands the command EOF instead of piped input, so Claude exits 0 with no output. |
| Project writable; home, Docker socket, and other projects hidden | Measured: yes. Host files keep their modes. | Measured: yes. New files reach the host as `0600` with no exec bit unless the mount has `host-perms=mirror`. |
| Start to finished tool call, 1 run | Measured: 0.46 s (`true`: 0.22 s) | Measured: 1.65 s (`true`: 0.69 s) |
| Six at once, all finished | Measured: 0.82 to 0.88 s | Measured: 1.6 to 2.2 s |
| Host memory (PSS), 1 and 6 held runs | Measured: 93 MiB and 323 MiB, plus about 23 MB once for the proxy | Measured: 306 MiB and 1520 MiB (VMs capped at 2 GiB and 2 vCPUs) |
| Only named hosts | Measured: an `--internal` network, a proxy container, and the 50-line `runner/proxy.py`. | Measured: flags only: `--net-default deny --net-rule allow@HOST:tcp:443 --tls-intercept` |
| Direct IP connection | Measured: no route. The proxy refuses an IP address, even the allowed host's. | Measured: refused (HTTP 403) with any other name. The allowed host's IP with its own name passes. |
| Limits of the network rule | The proxy does not read TLS, so it does not check a different SNI or `Host` inside an allowed tunnel. Credential replacement has no tunnel. | Without `--tls-intercept`, a hostname rule lets no HTTPS through at all. |
| Claude login kept outside | Measured with a dummy: the proxy replaces `x-api-key` or the OAuth bearer header, and the tool sees the dummy. | Measured: the guest holds `$MSB_...`. Substitution on the wire was not measured. |
| Codex ChatGPT login | Read: `auth.json` must be inside, readable by the agent. An API key can stay outside (measured with a dummy). | Read: the same. |
| Normal end, `TERM`, time limit | Measured: nothing left | Measured: nothing left (the launcher removes the sandbox) |
| `KILL` of the launcher | Measured: the container lives until the agent exits, then `--rm` removes it. | Measured: the VM keeps running until `--max-duration`, and a stopped record stays. It needs a sweeper. |
| What a new user installs | Read: the distribution's `podman` (with `catatonit` for `--init`) and subordinate UIDs. Native on Linux; macOS and Windows go through a Linux VM. | Read: `msb` (about 73 MB here) and access to `/dev/kvm`. Linux, Apple Silicon macOS, and Windows with WHP. Beta, "expect breaking changes". |

## The Scripts

The scripts in `runner/` come from the comparison. For this record, their paths became arguments or variables, the two
environment files were rewritten, and they were reformatted and linted. They have not been run in this form.

| Script | What it does |
| -- | -- |
| `in-podman.sh` | Runs the agent binary in Podman with the current directory as the only host folder |
| `in-msb.sh` | The same interface on microsandbox |
| `podman-net.sh` | Starts and stops the internal network, the stand-in model, and the proxy |
| `env-podman.sh`, `env-msb.sh` | Set the variables that each launcher needs for a Claude run, all with dummy keys |
| `stand_in.py` | Plays the model for Claude Code and Codex: one shell tool call that probes the sandbox, then "done" |
| `proxy.py` | Admits only named `host:port` pairs, and on another port replaces the caller's credential |
| `drive.py` | Talks to a launcher in stream-JSON as the Agent SDK does, and prints the times and the result |
| `codex-drive.sh` | One Codex run with one tool call against the stand-in |
| `measure.py` | Measures start time and host memory for one or several runs at once |
| `cleanend.py` | Lists what is left after `TERM`, `KILL`, or the time limit |
| `killwait.sh` | Kills a launcher, waits, and lists what is still there |
| `netprobe.py` | Tries the allowed host and then ways around the rule |
| `dnsprobe.py` | Sends DNS queries to two addresses over TCP and UDP |
| `stdin_probe.py` | Checks whether a command gets standard input line by line while it stays open |

## Commands

These commands worked on 2026-12-29 with the earlier form of the scripts. `WORK` is an empty folder outside any
repository, and `RUNNER` is the absolute path of this record's `runner/` folder. The current directory is the only
project that the sandbox sees.

```bash
mkdir -p "$WORK/podman" "$WORK/msb" "$WORK/other-project"
```

Podman:

```bash
cd "$WORK/podman"
"$RUNNER/podman-net.sh" up
. "$RUNNER/env-podman.sh"
timeout 90 python3 -I "$RUNNER/drive.py" probe "$RUNNER/in-podman.sh" < /dev/null
export RT_BIN=$(dirname "$(dirname "$(readlink -f "$(command -v codex)")")") RT_EXEC=/opt/agent/bin/codex \
  OPENAI_API_KEY=dummy RT_ENV="OPENAI_API_KEY HTTP_PROXY HTTPS_PROXY"
"$RUNNER/codex-drive.sh" http://runner-test-model:8000 "$RUNNER/in-podman.sh"
"$RUNNER/podman-net.sh" down
```

microsandbox:

```bash
cd "$WORK/msb"
HOST_HOME="$HOME" python3 -I -u "$RUNNER/stand_in.py" 127.0.0.1 18765 &  # stop it by its PID afterwards
. "$RUNNER/env-msb.sh"
timeout 90 python3 -I "$RUNNER/drive.py" probe "$RUNNER/in-msb.sh" < /dev/null
export RT_BIN=$(dirname "$(dirname "$(readlink -f "$(command -v codex)")")") RT_EXEC=/opt/agent/bin/codex \
  OPENAI_API_KEY=dummy RT_ENV=OPENAI_API_KEY
"$RUNNER/codex-drive.sh" http://host.microsandbox.internal:18765 "$RUNNER/in-msb.sh"
```

Other measurements, with the matching `env-*.sh` sourced in the same shell and `WORK` exported:

```bash
python3 -I "$RUNNER/measure.py" podman 6   # also 1, and msb
python3 -I "$RUNNER/cleanend.py" podman    # TERM, KILL, time limit
"$RUNNER/killwait.sh" podman 1800          # what is left 45 s after a KILL
```

`netprobe.py` ran inside `python:3-slim`, with `PROXY=runner-test-proxy:3128` for Podman. `dnsprobe.py` covered DNS.

The Codex package folder is mounted whole, because `codex-code-mode-host` sits beside the binary.

## Traps

- `msb run` gives the command EOF instead of piped input. The agent then exits 0 with no output, which looks like a
  success.
- Both tools need an image with `git` and `ca-certificates` for real runs, and `debian:trixie-slim` has neither.
- Mounting the host's `claude` or `codex` binary works only on a Linux host. Elsewhere the image must hold the agent.
- A killed launcher leaves a microsandbox VM running until `--max-duration`.
- A proxy that does not read TLS cannot see which name a client uses inside an allowed tunnel.

## What a Real Launcher Has to Add

The comparison did not try these. [`evaluations/agent_box/`](../../../evaluations/agent_box/agent_box.py) was built from
them.

- Mount the run's `CLAUDE_CONFIG_DIR`, `TMPDIR`, or `CODEX_HOME` beside the project, and pass a fixed list of
  environment variables.
- Turn the agents' own sandboxes off inside: drop Claude's `sandbox` settings and give Codex `danger-full-access`.
- Supply a login. Claude needs a `claude setup-token` token, because the host's stored login is not inside. Codex needs
  its `auth.json`, so decide how six parallel runs share one home while tokens refresh.
- Replace `proxy.py`, which is test code, with something fit for real traffic.

## Claude Code's Own Sandbox on Ubuntu 26.04

A probe ran one Bash command in Claude Code's sandbox against a stand-in model. Its permanent form is
[`test_sandbox.py`](../../../evaluations/tests/test_sandbox.py), and
[How a Run Is Kept Apart](../../../evaluations/README.md#how-a-run-is-kept-apart) explains the settings. The probe's
saved output does not record the Claude Code version.

- With its seccomp helper, every Bash call failed with this message:

  ```text
  apply-seccomp: write /proc/self/setgroups (nested userns is capability-restricted; caller must provide CAP_SYS_ADMIN): Permission denied
  ```

- In the runs where Bash worked, the project was writable, `/var/tmp` was read-only, the home directory could not be
  read, a TCP connection to `1.1.1.1:443` failed with "Network is unreachable", `git` 2.53.0 ran, and the AppArmor
  label was `bwrap//&unpriv_bwrap (enforce)` with `NoNewPrivs` 1 and `Seccomp` 0.

- With the socket folders open, a command connected to the Docker, D-Bus system and user, libvirt, and smart card
  sockets, and to sockets under `/tmp`.

- With `/run` hidden, the named sockets were reported as absent.

## Sources

- microsandbox sends no piped input from `run`:
  [run.rs](https://github.com/superradcompany/microsandbox/blob/v0.7.13/crates/cli/lib/commands/run.rs) and
  [exec.rs](https://github.com/superradcompany/microsandbox/blob/v0.7.13/crates/cli/lib/commands/exec.rs) at v0.7.13;
  `--stream` in [run.rs at v0.8.7](https://github.com/superradcompany/microsandbox/blob/v0.8.7/crates/cli/lib/commands/run.rs);
  the related [issue 1549](https://github.com/superradcompany/microsandbox/issues/1549)
- microsandbox platforms and beta warning:
  [README at v0.8.7](https://github.com/superradcompany/microsandbox/blob/v0.8.7/README.md)
- Claude setup token and variables: [authentication](https://code.claude.com/docs/en/authentication)
- Codex login options and refresh: [authentication](https://learn.chatgpt.com/docs/auth)
- Podman: [podman run](https://docs.podman.io/en/latest/markdown/podman-run.1.html) and
  [network create --internal](https://docs.podman.io/en/latest/markdown/podman-network-create.1.html)
