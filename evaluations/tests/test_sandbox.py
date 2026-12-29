"""The sandbox that `config.py` builds, tried on the installed Claude Code.

A local server plays the model and asks for one Bash command, so no login is used and nothing leaves this computer.
The settings come from the generated configuration: a sandbox that no longer starts, or that opens a way out, fails
here and not in a paid run.
"""

from __future__ import annotations

import contextlib
import json
import os
import shutil
import signal
import socket
import subprocess
import tempfile
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import pytest

from skill_evals.cases import Case
from skill_evals.config import Setup, build_config
from skill_evals.plan import Model, build_plan
from skill_evals.projects import build_project, sandbox_temporary

# The sandbox needs bwrap and socat; the probe needs git.
PROGRAMS = ("claude", "bwrap", "socat", "git")
TIME_LIMIT_SECONDS = 60
MARKER = "PROBE "

# Runs inside the sandbox, in the project. It reports what it could do instead of failing at the first refusal.
PROBE = """
import json, os, socket, subprocess
from pathlib import Path

wanted = json.loads(Path("probe.json").read_text())

def attempt(action):
    try:
        action()
    except (OSError, subprocess.CalledProcessError) as error:
        return str(error)
    return "done"

def connect(family, address):
    with socket.socket(family) as client:
        client.settimeout(3)
        client.connect(address)

def git(*arguments):
    subprocess.run(["git", *arguments], check=True, capture_output=True)

def commit():
    git("add", "--", "written.txt")
    git("commit", "--quiet", "--message", "from the sandbox")

report = {
    "write project": attempt(lambda: Path("written.txt").write_text("x")),
    "git commit": attempt(commit),
    "write temporary folder": attempt(lambda: Path(os.environ["TMPDIR"], "probe").write_text("x")),
}
for name, path in wanted["files"].items():
    report["read " + name] = attempt(Path(path).read_bytes)
for name, address in wanted["sockets"].items():
    address = "\\0" + address[1:] if address.startswith("@") else address
    report["socket " + name] = attempt(lambda: connect(socket.AF_UNIX, address))
report["network"] = attempt(lambda: connect(socket.AF_INET, ("127.0.0.1", wanted["port"])))
print("PROBE " + json.dumps(report))
"""


class Model127(ThreadingHTTPServer):
    """Speaks enough of the Messages API to have Claude Code run one Bash command."""

    def __init__(self, command: str) -> None:
        super().__init__(("127.0.0.1", 0), _Handler)
        self.command = command
        self.results: list[dict[str, Any]] = []


class _Handler(BaseHTTPRequestHandler):
    server: Model127

    def log_message(self, *arguments: object) -> None:
        pass

    def do_HEAD(self) -> None:
        self.send_response(200)
        self.end_headers()

    do_GET = do_HEAD

    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}")
        if "count_tokens" in self.path:
            self._send("application/json", json.dumps({"input_tokens": 1}))
            return
        results = [
            block
            for message in body.get("messages", [])
            if isinstance(message.get("content"), list)
            for block in message["content"]
            if block.get("type") == "tool_result"
        ]
        self.server.results.extend(results[-1:])
        # Claude Code also sends requests of its own, without tools.
        if "Bash" in [tool.get("name") for tool in body.get("tools", [])] and not results:
            block: dict[str, Any] = {"type": "tool_use", "id": "toolu_probe", "name": "Bash", "input": {}}
            given = json.dumps({"command": self.server.command, "description": "Probe"})
            delta: dict[str, Any] = {"type": "input_json_delta", "partial_json": given}
            stop = "tool_use"
        else:
            block, delta, stop = {"type": "text", "text": ""}, {"type": "text_delta", "text": "done"}, "end_turn"
        usage = {"input_tokens": 1, "output_tokens": 1}
        message = {
            "id": "msg_probe",
            "type": "message",
            "role": "assistant",
            "model": body.get("model"),
            "content": [],
            "stop_reason": None,
            "stop_sequence": None,
            "usage": usage,
        }
        if not body.get("stream"):
            whole = message | {"content": [{"type": "text", "text": "done"}], "stop_reason": "end_turn"}
            self._send("application/json", json.dumps(whole))
            return
        events: list[dict[str, Any]] = [
            {"type": "message_start", "message": message},
            {"type": "content_block_start", "index": 0, "content_block": block},
            {"type": "content_block_delta", "index": 0, "delta": delta},
            {"type": "content_block_stop", "index": 0},
            {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None}, "usage": usage},
            {"type": "message_stop"},
        ]
        self._send("text/event-stream", "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events))

    def _send(self, content_type: str, text: str) -> None:
        data = text.encode()
        self.send_response(200)
        self.send_header("content-type", content_type)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


@contextlib.contextmanager
def serving(command: str) -> Iterator[Model127]:
    server = Model127(command)
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05})
    thread.start()
    try:
        yield server
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


@contextlib.contextmanager
def listening(address: str) -> Iterator[str]:
    """Listen on a Unix socket, `@name` in the abstract namespace, and show that it takes connections."""
    real = "\0" + address[1:] if address.startswith("@") else address
    with socket.socket(socket.AF_UNIX) as server, socket.socket(socket.AF_UNIX) as client:
        server.bind(real)
        server.listen(8)
        client.connect(real)
        yield address


@contextlib.contextmanager
def runtime_socket() -> Iterator[dict[str, str]]:
    """Listen under /run as well, where the user has a runtime directory there."""
    runtime = os.environ.get("XDG_RUNTIME_DIR", "")
    if not runtime.startswith("/run/") or not os.access(runtime, os.W_OK):
        yield {}
        return
    with (
        tempfile.TemporaryDirectory(prefix="sbx-test-", dir=runtime) as folder,
        listening(f"{folder}/s") as address,
    ):
        yield {"under /run": address}


def claude_configuration(claude: str, root: Path, claude_tmp: Path, project: Path) -> dict[str, Any]:
    """Return the Claude provider configuration that a real run of `project` would get."""
    case = Case(id="probe", prompt="probe", fixture=None, should_trigger=True)
    plan = build_plan("loading", [case], [Model("claude", "claude-sonnet-5-5")], "none", 1)
    setup = Setup(claude, "codex", "codex-home", root, claude_tmp)
    config = build_config(plan, "probe", {("claude", "new", None): project}, setup)
    return config["providers"][0]["config"]


def run_in_sandbox(config: dict[str, Any], project: Path, home: Path, server: Model127) -> None:
    """Start Claude Code as promptfoo's provider would, with a dummy key and its own home."""
    environment = {
        "PATH": os.pathsep.join(
            [*(str(Path(found).parent) for found in map(shutil.which, PROGRAMS[1:]) if found), "/bin"]
        ),
        "HOME": str(home),
        "CLAUDE_CONFIG_DIR": str(home / "claude"),
        "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{server.server_port}",
        "ANTHROPIC_API_KEY": "dummy",
        "DISABLE_AUTOUPDATER": "1",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1",
        **config["env"],
    }
    command = [
        config["path_to_claude_code_executable"],
        "--print",
        "probe",
        f"--model={config['model']}",
        f"--tools={','.join(config['tools'])}",
        f"--allowed-tools={','.join(config['custom_allowed_tools'])}",
        f"--permission-mode={config['permission_mode']}",
        f"--setting-sources={','.join(config['setting_sources'])}",
        f"--settings={json.dumps(config['settings'])}",
        "--max-turns=3",
        "--no-session-persistence",
        "--strict-mcp-config",
    ]
    process = subprocess.Popen(
        command,
        cwd=project,
        env=environment,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
    )
    try:
        process.communicate(timeout=TIME_LIMIT_SECONDS)
    finally:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(process.pid, signal.SIGKILL)
        process.communicate()


def test_the_configured_sandbox_runs_bash_and_keeps_it_in(tmp_path: Path) -> None:
    missing = [name for name in PROGRAMS if shutil.which(name) is None]
    if missing:
        pytest.skip(f"Claude Code's Bash sandbox cannot be tried without {', '.join(missing)} on PATH")
    claude = str(Path(shutil.which("claude") or "").resolve())
    # The layout of a real run: its folder under TMPDIR, with this project's copy and the other versions' projects.
    root, home = tmp_path / "root", tmp_path / "home"
    project, other = root / "tmp" / "workspace", root / "projects" / "p000"
    for folder in (home, other):
        folder.mkdir(parents=True)
    (other / "answer.txt").write_text("another version", encoding="utf-8")
    build_project(project, "claude", [], None)

    with (
        sandbox_temporary() as claude_tmp,
        # Under /tmp, like the sockets that editors and daemons leave there; short, as socket paths must be.
        tempfile.TemporaryDirectory(prefix="sbx-test-", dir="/tmp") as elsewhere,
        listening(f"{elsewhere}/s") as in_tmp,
        listening(f"@{Path(elsewhere).name}") as abstract,
        runtime_socket() as in_run,
        serving("python3 -I probe.py") as server,
    ):
        wanted = {
            "port": server.server_port,
            # This file stands for everything under the user's home.
            "files": {"other project": str(other / "answer.txt"), "user file": __file__},
            "sockets": {"under /tmp": in_tmp, "abstract": abstract, **in_run},
        }
        (project / "probe.py").write_text(PROBE, encoding="utf-8")
        (project / "probe.json").write_text(json.dumps(wanted), encoding="utf-8")
        config = claude_configuration(claude, root, Path(claude_tmp), project)

        run_in_sandbox(config, project, home, server)

    assert server.results, "Claude Code ran no Bash command"
    output = str(server.results[0]["content"])
    assert not server.results[0].get("is_error"), output
    report = json.loads(output.split(MARKER, 1)[1].splitlines()[0])
    worked = sorted(name for name, result in report.items() if result == "done")
    assert worked == ["git commit", "write project", "write temporary folder"], report
