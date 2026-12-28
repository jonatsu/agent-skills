# The Serial MCP Server

`jonatsu/serial-mcp-server` is an MCP server for serial ports, with write pacing, port logs, file sending, and
scripts. Current known: release `v0.4.0`, checked 2026-12-11 against its source. The command is `serial_mcp`, and
`serial_mcp --version` prints the installed version. Install it with
`uv tool install git+https://github.com/jonatsu/serial-mcp-server.git@v0.4.0`, or with `pipx install` and the same
URL. Use pip only inside a virtual environment, because Debian and Ubuntu refuse a pip install into the system Python.
Do not install `serial-mcp-server` from PyPI: that package is a different project without these features. To run it
without installing, give the client `uvx --from git+https://github.com/jonatsu/serial-mcp-server@v0.4.0 serial_mcp`
as its command. `serial.open` and `serial.connections.list` report `server_version`; when it is older than the
installed release, ask the user to restart the client.

## Adding It to One Project

The server is added per project, never to the user's global configuration. Add it where the project needs it,
tell the user, and start a new session so the harness loads it. Each harness asks for approval or trust before
running a project's server.

Set `SERIAL_MCP_TOOL_SEPARATOR=_`. The server's tool names contain dots by default (`serial.open`), which Claude's and
OpenAI's tool-name rules reject; with `_` they become `serial_open` and so on.

**Claude Code** reads `.mcp.json` at the repository root:

```json
{
  "mcpServers": {
    "serial": {
      "type": "stdio",
      "command": "serial_mcp",
      "args": [],
      "env": { "SERIAL_MCP_TOOL_SEPARATOR": "_" }
    }
  }
}
```

Claude Code prompts for approval before using a project server; until then `claude mcp list` shows it as pending.
`claude mcp add --scope project serial -- serial_mcp` writes the same file.

**Codex** reads `.codex/config.toml` in the project, for trusted projects only:

```toml
[mcp_servers.serial]
command = "serial_mcp"
env = { SERIAL_MCP_TOOL_SEPARATOR = "_" }
```

`codex mcp add` writes the user's global `~/.codex/config.toml`; check `codex mcp add --help` before using it, and
edit the project file by hand otherwise.

Whether these files belong in the project's version control is the user's call; a personal debugging aid may belong in
the project's ignore file instead.

## Tools

Names are shown with the default dot; with the separator set, they use `_`. The server keeps its files in one data
directory, `.serial_mcp/` by default (`SERIAL_MCP_SPEC_ROOT` moves it), found upwards from the working directory or
beside the nearest `.git/`. Keep its `logs/` and `traces/` subdirectories out of version control: they hold device
output, including any password typed into a console. A call with an argument the tool does not take returns
`invalid_params` and lists the arguments it takes.

- `serial.list_ports`, `serial.connection_status`, `serial.connections.list`: read-only. `serial.list_ports` reports
  each port's `by_id` link, which stays stable across reconnects, so open that path. Its `by_path` link, named after
  the USB socket, tells identical adapters apart.
- `serial.open`: opens a port and returns a `connection_id`. Defaults are 115200 baud, 8N1, and `\r\n` line endings;
  `baudrate`, `bytesize`, `parity`, `stopbits`, `encoding`, `newline`, and `exclusive` override them. Opening can assert
  DTR and RTS and reset the target. `exclusive` defaults to true, so the open fails with `io_error` while another
  program holds the port. Share the port with a person through the mirror, or pass `exclusive: false`.
- `serial.configure`: changes pacing, encoding, or newline on an open connection. Use it instead of reopening, which
  can reset the target.
- `serial.read`, `serial.readline`, `serial.read_until` (with a `delimiter` and `timeout_ms`): read from the
  connection's buffer. Reading consumes the buffer, so the server marks these destructive. Pass `tail_bytes` to
  wait through long output, such as a whole boot, and get back only its end; the reply reports the rest as
  `n_omitted`. While a port log runs, `rx_pos` and `rx_end` locate the bytes in the log. The buffer holds 1 MiB and drops
  the oldest unread bytes beyond that; `serial.connection_status` reports them as `dropped_bytes`.
- `serial.write`: sends `data`, with `append_newline` and per-call pacing.
- `serial.send_file`: sends a file of at most 1 MiB from `SERIAL_MCP_FILES_DIR`, by default `.serial_mcp/files/`, with
  the connection's pacing. It refuses any path outside that directory. Use it for long input, such as a U-Boot
  environment.
- `serial.flush`, `serial.set_dtr`, `serial.set_rts`, `serial.pulse_dtr`, `serial.pulse_rts`: buffer and control
  lines; the pulse tools reset many boards.
- `serial.close`: releases the port for other tools.
- `serial.log.start`, `serial.log.stop`, `serial.log.status`, `serial.log.mark`: record the connection's traffic to
  files under `SERIAL_MCP_LOG_DIR`, by default `.serial_mcp/logs/`. `log: true` on `serial.open` starts one at open,
  and `SERIAL_MCP_LOG=1` logs every connection. The start call returns the file paths, so search those files for a
  long capture. The server never deletes log files.
- `serial.script.run`, `serial.script.status`, `serial.script.cancel`, `serial.script.list`,
  `serial.script.template`: run a checked send-and-expect script, described below.
- `serial.trace.status`, `serial.trace.tail`: the call trace, on by default (`SERIAL_MCP_TRACE=0` disables it;
  `SERIAL_MCP_TRACE_PAYLOADS=1` records data too).
- `serial.spec.*` and `serial.plugin.*`: protocol descriptions and device plugins, for structured protocols.
  `serial.spec.read` returns the file as `content`, and its front matter as `meta`.

## Pacing Slow Targets

A target without receive buffering, such as a bootloader shell or a small MCU, drops characters written at full
speed. Pace the writes for the whole connection on `serial.open` or `serial.configure`, or for one `serial.write`:

- `inter_char_delay_ms` (0 to 1000): a delay after each character.
- `chunk_size` with `chunk_delay_ms` (up to 1000): write in chunks, with a delay between them.

The two modes are exclusive, and per-write options replace the connection's whole pacing setting. A paced write
estimated to take longer than `SERIAL_MCP_MAX_WRITE_SECONDS`, 60 by default, is rejected before any byte is sent.

## Scripts for Repeatable Sequences

A script is a text file of lines to send and `@expect` patterns to wait for, with directives such as `@prompt`,
`@fail_on`, `@timeout`, and `@send_file`. Prefer one for a sequence that must run the same way each time, such as a
boot smoke test. The server checks the whole script before sending anything. A run starts a port log by default and
writes a result file. While it runs, it blocks writes, control lines, and flushes on its connection, but reads stay
available. Script files live in `SERIAL_MCP_SCRIPTS_DIR`, by default `.serial_mcp/scripts/`; `serial.script.template`
returns a starting point. `serial_mcp_script` runs a script without an agent, for example in CI, and exits `0` on
pass and `1` on fail. On SIGTERM, such as a CI timeout, it still writes its result file, then exits with status 143.

## Watching Alongside

`SERIAL_MCP_MIRROR=ro` or `rw` in the server's environment exposes each connection through a pseudo-terminal linked at
a numbered path: `/tmp/serial-mcp0` for the first, or the same numbering on the base `SERIAL_MCP_MIRROR_LINK` sets.
`serial.open` returns the link. The user opens it with `tio` or `picocom` to watch, or to type with `rw`, while the
agent drives the real port. The mirror does not work on Windows.
