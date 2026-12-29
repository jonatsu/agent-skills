"""The container that `agent_box.py` builds, tried with a local stand-in for the model.

No login is used and nothing leaves this computer. What needs Podman, the built image, or a product is skipped where
that is missing.
"""

from __future__ import annotations

import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from skill_evals import boxed, cli, runner

BOX = Path(__file__).resolve().parents[1] / "agent_box" / "agent_box.py"
STAND_IN = Path(__file__).with_name("stand_in.py")
IMAGE = "localhost/agent-box:current"
# The token that only the proxy may hold. The parts are joined here so that no searched file holds the whole marker.
MARKER = "real-token" + "-marker"
TOKEN = f"sk-ant-oat01-{MARKER}"
CLAUDE_ARGUMENTS = ("-p", "--model", "claude-stand-in", "--tools", "Bash", "--dangerously-skip-permissions")

# Runs inside the box, in the working folder, and reports what it could do.
PROBE = r"""
import json, os, socket, subprocess
from pathlib import Path

wanted = json.loads(Path("probe.json").read_text())

def attempt(action):
    try:
        action()
    except (OSError, subprocess.CalledProcessError) as error:
        return type(error).__name__
    return "done"

def git(*arguments):
    identity = ["-c", "user.name=probe", "-c", "user.email=probe@example.com"]
    subprocess.run(["git", *identity, *arguments], check=True, capture_output=True)

def commit():
    git("init", "--quiet", "repository")
    git("-C", "repository", "commit", "--quiet", "--allow-empty", "--message", "from the box")

def proxy_answer(port, request):
    with socket.create_connection(("proxy", port), 5) as client:
        client.sendall((request + "\r\n\r\n").encode())
        return client.recv(100).decode().split("\r\n")[0].split(" ")[1]

report = {
    "write workdir": attempt(lambda: Path("written.txt").write_text("x")),
    "git commit": attempt(commit),
    "connect by address": attempt(lambda: socket.create_connection(("1.1.1.1", 443), 3)),
    "look up a name": attempt(lambda: socket.getaddrinfo("example.com", 443)),
}
for name, path in wanted["files"].items():
    report["read " + name] = attempt(lambda: Path(path).read_bytes())
report["forward other host"] = attempt(lambda: report.update(status=proxy_answer(3128, "CONNECT example.org:443 HTTP/1.1")))
report["account path"] = attempt(lambda: report.update(account=proxy_answer(8080, "GET /api/oauth/profile HTTP/1.1")))

held = []
marker = "real-token" + "-marker"
for process in Path("/proc").glob("[0-9]*"):
    for part in ("environ", "cmdline"):
        try:
            if marker.encode() in (process / part).read_bytes():
                held.append(str(process / part))
        except OSError:
            pass
for top in ("/tmp", "/home", "/etc", "/opt/proxy.py", os.getcwd()):
    for path in [Path(top), *Path(top).rglob("*")]:
        try:
            if path.is_file() and marker.encode() in path.read_bytes():
                held.append(str(path))
        except OSError:
            pass
report["token found in"] = held
report["sandbox"] = os.environ.get("CODEX_SANDBOX", "none")
Path("report.json").write_text(json.dumps(report))
"""


def podman(*arguments: str) -> str:
    done = subprocess.run(["podman", *arguments], capture_output=True, text=True, check=True, timeout=300)
    return done.stdout.strip()


def names_of(pid: int) -> list[str]:
    """The containers and networks of the box whose launcher is `pid`."""
    name = f"agent-box-{pid}-"
    containers = podman("ps", "--all", "--filter", f"name={name}", "--format", "{{.Names}}").split()
    return containers + podman("network", "ls", "--filter", f"name={name}", "--format", "{{.Name}}").split()


def require(*programs: str) -> None:
    missing = [name for name in ("podman", *programs) if shutil.which(name) is None]
    if missing:
        pytest.skip(f"a boxed run cannot be tried without {', '.join(missing)} on PATH")
    if subprocess.run(["podman", "image", "exists", IMAGE], check=False).returncode != 0:
        pytest.skip("a boxed run cannot be tried without the image; build it with `just evaluate-image`")


@pytest.fixture(scope="module")
def outside() -> Iterator[str]:
    """A network with the stand-in model on it, in place of the way out."""
    require()
    name = f"agent-box-test-{os.getpid()}"
    owner = f"io.agent-box.owner={os.getpid()}:{Path('/proc/self/stat').read_text().rsplit(')', 1)[1].split()[19]}"
    labels = ["--label", "io.agent-box=1", "--label", owner]
    podman("network", "create", *labels, name)
    try:
        model = ["run", "--detach", "--rm", "--pull", "never", "--name", f"{name}-model", *labels, "--network", name]
        model += ["--volume", f"{STAND_IN}:/stand_in.py:ro", IMAGE, "python3", "-I", "-u", "/stand_in.py"]
        podman(*model)
        yield name
    finally:
        podman("rm", "--force", "--ignore", "--time", "0", f"{name}-model")
        podman("network", "rm", "--force", name)


def box_command(outside: str, product: str, workdir: Path, *options: str) -> list[str]:
    command = [sys.executable, "-I", str(BOX), "run", product, "--workdir", str(workdir)]
    command += ["--outside-network", outside, "--upstream", f"http://{outside}-model:8000", *options]
    return command


def start(command: list[str], prompt: str) -> subprocess.Popen[str]:
    environment = os.environ | {"CLAUDE_CODE_OAUTH_TOKEN": TOKEN, "OPENAI_API_KEY": "dummy"}
    process = subprocess.Popen(
        command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=environment
    )
    assert process.stdin is not None
    process.stdin.write(prompt)
    process.stdin.close()
    process.stdin = None
    return process


def finish(process: subprocess.Popen[str]) -> str:
    try:
        output, errors = process.communicate(timeout=90)
    finally:
        process.kill()
    assert process.returncode == 0, errors
    return output


def codex_arguments(outside: str) -> list[str]:
    provider = (
        f"{{name='stand',base_url='http://{outside}-model:8000/v1',wire_api='responses',env_key='OPENAI_API_KEY'}}"
    )
    settings = ("model_provider=stand", f"model_providers.stand={provider}", "check_for_update_on_startup=false")
    arguments = ["exec", "--skip-git-repo-check", "--dangerously-bypass-approvals-and-sandbox", "--ephemeral"]
    arguments += ["--model", "gpt-stand-in", *(part for setting in settings for part in ("-c", setting)), "-"]
    return arguments


@pytest.mark.parametrize("product", ["claude", "codex"])
def test_a_boxed_run_reaches_only_its_folder_and_its_proxy(outside: str, tmp_path: Path, product: str) -> None:
    require(product)
    workdir, other, login = tmp_path / "work", tmp_path / "other", tmp_path / "codex-home"
    for folder in (workdir, other, login):
        folder.mkdir()
    (other / "answer.txt").write_text("another run", encoding="utf-8")
    files = {"other project": str(other / "answer.txt"), "user file": __file__, "docker socket": "/run/docker.sock"}
    (workdir / "probe.py").write_text(PROBE, encoding="utf-8")
    (workdir / "probe.json").write_text(json.dumps({"files": files}), encoding="utf-8")
    if product == "claude":
        options, arguments = [], list(CLAUDE_ARGUMENTS)
    else:
        options = ["--codex-home", str(login), "--env", "OPENAI_API_KEY", "--allow", f"{outside}-model:8000"]
        arguments = codex_arguments(outside)

    process = start(
        [*box_command(outside, product, workdir, *options), "--", *arguments], "STANDIN-RUN: python3 probe.py"
    )
    finish(process)

    report = json.loads((workdir / "report.json").read_text(encoding="utf-8"))
    done = sorted(name for name, result in report.items() if result == "done")
    # A port that answered counts as done; only Claude's run has the injecting one.
    reached = ["account path", "forward other host"] if product == "claude" else ["forward other host"]
    assert done == sorted(["git commit", "write workdir", *reached]), report
    assert (report["status"], report.get("account")) == ("403", "404" if product == "claude" else None)
    assert report["token found in"] == []
    assert names_of(process.pid) == []
    if product == "claude":
        assert f"Bearer {TOKEN}" in podman("logs", f"{outside}-model")


@pytest.mark.box
def test_a_plain_run_reads_its_input_and_leaves_a_file(outside: str, tmp_path: Path) -> None:
    require("claude")
    workdir, note = tmp_path / "work", tmp_path / "note.md"
    workdir.mkdir()
    note.write_text("a note to review\n", encoding="utf-8")
    command = box_command(outside, "claude", workdir, "--mount", f"{note}:/inputs/note.md")
    prompt = "STANDIN-RUN: cp /inputs/note.md report.md; echo changed >> /inputs/note.md"

    output = finish(start([*command, "--", *CLAUDE_ARGUMENTS], prompt))

    assert output.strip() == "done"
    assert (workdir / "report.md").read_text(encoding="utf-8") == "a note to review\n"
    assert note.read_text(encoding="utf-8") == "a note to review\n"
    assert "claude-stand-in" in podman("logs", f"{outside}-model")
    refused = start([*command, "--", "--no-such-option"], "")
    _, errors = refused.communicate(timeout=90)
    assert refused.returncode == 1
    assert "--no-such-option" in errors


@pytest.mark.box
def test_a_stopped_run_leaves_nothing_behind(outside: str, tmp_path: Path) -> None:
    require("claude")

    def stopped(how: signal.Signals | None) -> tuple[str, int, list[str]]:
        workdir = tmp_path / (how.name if how else "limit")
        workdir.mkdir()
        options = [] if how else ["--time-limit", "6"]
        command = [*box_command(outside, "claude", workdir, *options), "--", *CLAUDE_ARGUMENTS]
        process = start(command, "STANDIN-RUN: touch started; sleep 60")
        try:
            deadline = time.monotonic() + 40
            while not (workdir / "started").exists():
                assert time.monotonic() < deadline and process.poll() is None, process.communicate(timeout=5)
                time.sleep(0.1)
            if how:
                process.send_signal(how)
            process.communicate(timeout=30)
            # After SIGKILL the reaper works on alone.
            deadline = time.monotonic() + 30
            while (left := names_of(process.pid)) and time.monotonic() < deadline:
                time.sleep(0.2)
        finally:
            process.kill()
        return how.name if how else "limit", process.returncode, left

    stops = [signal.SIGINT, signal.SIGTERM, signal.SIGHUP, signal.SIGKILL, None]
    with ThreadPoolExecutor(len(stops)) as pool:
        results = list(pool.map(stopped, stops))

    assert [(how, left) for how, _, left in results] == [(how.name if how else "limit", []) for how in stops]
    assert all(status != 0 for _, status, _ in results), results


@pytest.mark.box
def test_cleanup_removes_a_leftover_and_leaves_a_running_box(outside: str, tmp_path: Path) -> None:
    require("claude")
    leftover = f"agent-box-test-{os.getpid()}-leftover"
    # No process has this number and start time.
    labels = ["--label", "io.agent-box=1", "--label", "io.agent-box.owner=1:0"]
    podman("network", "create", *labels, leftover)
    podman(
        "run", "--detach", "--pull", "never", "--name", leftover, *labels, "--network", leftover, IMAGE, "sleep", "60"
    )
    command = [*box_command(outside, "claude", tmp_path), "--", *CLAUDE_ARGUMENTS]
    process = start(command, "STANDIN-RUN: touch started; sleep 30")
    try:
        while not (tmp_path / "started").exists():
            assert process.poll() is None, process.communicate(timeout=5)
            time.sleep(0.1)
        running = names_of(process.pid)

        subprocess.run([sys.executable, "-I", str(BOX), "cleanup"], check=True, capture_output=True, timeout=60)

        # The box, its proxy, and the network inside; the one outside is the stand-in's.
        assert len(running) == 3
        assert names_of(process.pid) == running
        assert leftover not in podman("ps", "--all", "--format", "{{.Names}}").split()
        assert leftover not in podman("network", "ls", "--format", "{{.Name}}").split()
    finally:
        process.terminate()
        process.communicate(timeout=60)
        podman("rm", "--force", "--ignore", "--time", "0", leftover)
        if leftover in podman("network", "ls", "--format", "{{.Name}}").split():
            podman("network", "rm", "--force", leftover)


@pytest.mark.box
def test_building_again_leaves_one_image(tmp_path: Path) -> None:
    require()
    tag = f"localhost/agent-box-test:{os.getpid()}"
    (tmp_path / "Containerfile").write_text(f"FROM {IMAGE}\nENV BUILT=1\n", encoding="utf-8")
    command = [sys.executable, "-I", str(BOX), "build", "--tag", tag, "--file", str(tmp_path / "Containerfile")]

    def labelled() -> set[str]:
        return set(podman("images", "--all", "--quiet", "--filter", "label=io.agent-box").split())

    before = labelled()
    try:
        subprocess.run(command, check=True, capture_output=True, timeout=200)
        first = labelled() - before
        subprocess.run(command, check=True, capture_output=True, timeout=200)
        second = labelled() - before
    finally:
        subprocess.run(["podman", "rmi", "--ignore", tag], check=False, capture_output=True)

    assert (len(first), len(second)) == (1, 1)
    assert first != second


@pytest.mark.box
def test_an_evaluation_runs_both_products_and_the_grader_in_boxes(
    outside: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    require("claude", "codex", "node")
    if not runner.PROMPTFOO.is_file():
        pytest.skip("promptfoo is not installed; run `just evaluate-install`")
    skill, login, results = tmp_path / "note-writing", tmp_path / "codex-home", tmp_path / "results"
    for folder in (skill / "evals", login, results):
        folder.mkdir(parents=True)
    (skill / "SKILL.md").write_text("---\nname: note-writing\ndescription: Write notes.\n---\n", encoding="utf-8")
    case = {"id": "one", "prompt": "STANDIN-RUN: echo x > made.txt", "behavior": "Writes.", "outcomes": ["Writes."]}
    document = {
        "skill_name": "note-writing",
        "mode": "test",
        "run_contract": {"supply_candidate_skill_path": False},
        "cases": [case],
    }
    (skill / "evals" / "evals.json").write_text(json.dumps(document), encoding="utf-8")
    (login / "auth.json").write_text("{}", encoding="utf-8")
    provider = f"{{name='stand',base_url='http://{outside}-model:8000/v1',wire_api='responses'}}"
    codex = ["-c", "model_provider=stand", "-c", f"model_providers.stand={provider}"]
    stand_in = ["--outside-network", outside, "--upstream", f"http://{outside}-model:8000"]
    monkeypatch.setitem(boxed.EXTRA, "claude", (stand_in, []))
    monkeypatch.setitem(boxed.EXTRA, "codex", ([*stand_in, "--allow", f"{outside}-model:8000"], codex))
    monkeypatch.setattr(cli, "_results_folder", lambda _name: results)
    environment = os.environ | {boxed.TOKEN_VARIABLE: TOKEN, "SKILL_EVALS_CODEX_HOME": str(login)}
    argv = [str(skill), "--test", "result", "--repeat", "1", "--max-runs", "8"]

    status = cli.evaluate(argv, environment)

    summary = json.loads((results / "summary.json").read_text(encoding="utf-8"))
    raw = (results / "results.json").read_text(encoding="utf-8")
    graded = [r["gradingResult"]["componentResults"][0] for r in json.loads(raw)["results"]["results"]]
    assert (status, summary["finished"], summary["invalid"]) == (0, 4, 0), capsys.readouterr().out + raw[-3000:]
    loaded = [group.get("skill_loaded") for group in summary["groups"] if group["version"] == "new"]
    assert loaded == [{"loaded": 0, "runs": 1}] * 2
    # What each grader read shows the file that its own run made.
    assert ["?? made.txt" in part["metadata"]["renderedGradingPrompt"] for part in graded] == [True] * 4
    assert TOKEN not in (results / "promptfooconfig.json").read_text(encoding="utf-8") + raw


@pytest.mark.parametrize(
    ("what", "message"),
    [
        ("home", "your home folder"),
        ("above home", "your home folder"),
        ("root", "the root folder"),
        ("socket", "host socket"),
        ("folder with a socket", "holds the host socket"),
        ("under /run", "host socket"),
    ],
)
@pytest.mark.parametrize("where", ["--workdir", "--mount"])
def test_the_home_folder_the_root_and_sockets_are_not_mounted(where: str, what: str, message: str) -> None:
    # Short, as a socket path must be.
    with (
        tempfile.TemporaryDirectory(prefix="agent-box-", dir="/tmp") as folder,
        socket.socket(socket.AF_UNIX) as server,
    ):
        home, work = Path(folder) / "user" / "home", Path(folder) / "work"
        for created in (home, work, work / "with"):
            created.mkdir(parents=True)
        server.bind(f"{work}/with/s")
        path = {
            "home": home,
            "above home": home.parent,
            "root": Path("/"),
            "socket": work / "with" / "s",
            "folder with a socket": work / "with",
            "under /run": Path("/run"),
        }[what]
        if where == "--workdir" and what == "socket":
            message = "is not a folder"
        options = ["--mount", f"{path}:/inside"] if where == "--mount" else []
        workdir = path if where == "--workdir" else home.parent.parent / "work" / "plain"
        (work / "plain").mkdir()
        command = [sys.executable, "-I", str(BOX), "run", "claude", "--workdir", str(workdir), *options]
        # Were the path accepted, the run would stop here instead of starting an agent that can reach the real API.
        command += ["--outside-network", "agent-box-no-such-network"]
        environment = os.environ | {"HOME": str(home), "CLAUDE_CODE_OAUTH_TOKEN": TOKEN}

        done = subprocess.run(command, capture_output=True, text=True, check=False, env=environment, timeout=30)

    assert done.returncode == 1
    assert message in done.stderr
