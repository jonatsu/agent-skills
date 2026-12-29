#!/usr/bin/env python3
"""Run one headless Claude Code or Codex in its own rootless Podman container.

`run` takes the product's arguments after `--` and passes standard input, output, and the exit status through. The
container holds the working folder, the read-only mounts that the caller names, the product's program, and for Codex
its home. Its network has no route out, so it reaches only what the proxy beside it allows.

Standard library only, so that any Python 3.11 or later can start it.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import secrets
import shutil
import signal
import stat
import subprocess
import sys
import time
from collections.abc import Sequence
from pathlib import Path
from types import FrameType

PREFIX = "agent-box"
IMAGE = "localhost/agent-box:current"
LABEL = "io.agent-box"
OWNER_LABEL = "io.agent-box.owner"
HERE = Path(__file__).resolve().parent
HOME_INSIDE = "/home/agent"
PLACEHOLDER_TOKEN = "sk-ant-oat01-agent-box-placeholder"
CODEX_HOSTS = ("chatgpt.com:443", "auth.openai.com:443", "api.openai.com:443")
STOP_SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
DEFAULT_TIME_LIMIT = 1800
# The reaper removes a run's containers and networks once its input closes, so also after the launcher is killed.
# Its own session keeps a signal to the launcher's process group away from it.
REAPER = """
read -r word
remove() {
    podman rm --force --ignore --time 0 "$1" "$1-proxy"
    podman network rm --force "$1-in"
    podman network rm --force "$1-out"
}
remove "$1"
# A killed launcher may leave a podman command running that creates one of them late.
[ "$word" = clean ] || { sleep 3; remove "$1"; }
"""


class BoxError(Exception):
    """A request that cannot be carried out; the message says why."""


def _podman(*arguments: str, env: dict[str, str] | None = None) -> str:
    done = subprocess.run(["podman", *arguments], capture_output=True, text=True, env=env, check=False, timeout=600)
    if done.returncode != 0:
        raise BoxError(f"podman {' '.join(arguments[:2])} failed: {done.stderr.strip()}")
    return done.stdout.strip()


def _owner(pid: int) -> str:
    """Name a process so that a later one with the same number does not count as it."""
    try:
        fields = Path(f"/proc/{pid}/stat").read_text(encoding="ascii", errors="replace")
    except OSError:
        return ""
    return f"{pid}:{fields.rsplit(')', 1)[1].split()[19]}"


def mountable(path: str) -> Path:
    """Resolve a folder or file that the caller wants in the box, or say why it may not be there."""
    real = Path(path).resolve()
    home = Path.home().resolve()
    if ":" in str(real):
        raise BoxError(f"cannot mount {path}: a path with ':' cannot be passed to podman")
    if not real.exists():
        raise BoxError(f"cannot mount {path}: it does not exist")
    if real == Path("/"):
        raise BoxError(f"cannot mount {path}: it is the root folder")
    if home.is_relative_to(real):
        raise BoxError(f"cannot mount {path}: it is your home folder, or holds it")
    if stat.S_ISSOCK(real.stat().st_mode) or real.is_relative_to("/run"):
        raise BoxError(f"cannot mount {path}: it is a host socket, or a folder of them")
    for folder, _, names in os.walk(real):
        for name in names:
            with contextlib.suppress(OSError):
                if stat.S_ISSOCK(os.lstat(os.path.join(folder, name)).st_mode):
                    raise BoxError(f"cannot mount {path}: it holds the host socket {os.path.join(folder, name)}")
    return real


def _program(product: str, given: str | None) -> tuple[list[str], str]:
    """Return the mount of the host's program and its path inside."""
    found = given or shutil.which(product)
    if found is None:
        raise BoxError(f"{product} is not on PATH; name it with --program")
    program = Path(found).resolve()
    if product == "claude":
        return ["--volume", f"{mountable(str(program))}:/opt/agent/claude:ro"], "/opt/agent/claude"
    # Codex needs the helper programs of its package, which lie around its binary.
    package = program.parent.parent
    shared = (Path("/usr"), Path("/usr/local"), Path.home() / ".local")
    if program.parent.name != "bin" or package in shared:
        raise BoxError(f"{program} is not the codex binary inside a package folder of its own; name that one")
    return ["--volume", f"{mountable(str(package))}:/opt/agent:ro"], f"/opt/agent/bin/{program.name}"


class Box:
    """One run: its names, its reaper, and the containers and networks that the reaper removes."""

    def __init__(self) -> None:
        self.name = f"{PREFIX}-{os.getpid()}-{secrets.token_hex(3)}"
        self.labels = ["--label", f"{LABEL}=1", "--label", f"{OWNER_LABEL}={_owner(os.getpid())}"]
        self.agent: subprocess.Popen[bytes] | None = None
        self.reaper = subprocess.Popen(
            ["/bin/sh", "-c", REAPER, "reaper", self.name],
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
            cwd="/",
        )

    def close(self) -> None:
        signal.pthread_sigmask(signal.SIG_BLOCK, STOP_SIGNALS)
        with contextlib.suppress(OSError):
            self.reaper.communicate(b"clean\n", timeout=60)
        if self.agent is not None:
            try:
                self.agent.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.agent.kill()

    def start_proxy(self, arguments: argparse.Namespace) -> str:
        """Create the two networks and the proxy between them, and return the proxy's address inside."""
        inside, outside = f"{self.name}-in", arguments.outside_network or f"{self.name}-out"
        # Without DNS, so that no name lookup carries anything out of the box.
        _podman("network", "create", "--internal", "--disable-dns", *self.labels, inside)
        if not arguments.outside_network:
            _podman("network", "create", *self.labels, outside)
        allowed = [*(CODEX_HOSTS if arguments.product == "codex" else ()), *arguments.allow]
        environment = dict(os.environ) | {"ALLOW": ",".join(allowed), "UPSTREAM": arguments.upstream, "SECRET": ""}
        if arguments.product == "claude":
            environment["SECRET"] = os.environ[arguments.claude_token_env]
        proxy = f"{self.name}-proxy"
        _podman(
            *("run", "--detach", "--rm", "--name", proxy, *self.labels, "--pull", "never"),
            *("--timeout", str(arguments.time_limit + 60), "--network", f"{inside},{outside}"),
            *("--read-only", "--cap-drop", "all", "--security-opt", "no-new-privileges"),
            *("--volume", f"{HERE / 'proxy.py'}:/opt/proxy.py:ro", "--env", "ALLOW", "--env", "UPSTREAM"),
            *("--env", "SECRET", IMAGE, "python3", "-I", "-u", "/opt/proxy.py"),
            env=environment,
        )
        deadline = time.monotonic() + 30
        while "ready" not in _podman("logs", proxy).split():
            if time.monotonic() > deadline:
                raise BoxError("the proxy did not start")
            time.sleep(0.05)
        return _podman("inspect", proxy, "--format", f'{{{{(index .NetworkSettings.Networks "{inside}").IPAddress}}}}')

    def command(self, arguments: argparse.Namespace, mounts: list[str], program: str, proxy: str) -> list[str]:
        workdir = os.path.abspath(arguments.workdir)
        command = ["podman", "run", "--rm", "--interactive", "--name", self.name, *self.labels, "--pull", "never"]
        command += ["--timeout", str(arguments.time_limit), "--init", "--userns", "keep-id"]
        command += ["--cap-drop", "all", "--security-opt", "no-new-privileges", "--read-only", "--tmpfs", "/tmp"]
        command += ["--tmpfs", f"{HOME_INSIDE}:mode=1777", "--network", f"{self.name}-in"]
        command += ["--add-host", f"proxy:{proxy}", *mounts, "--workdir", workdir]
        inside = {"HOME": HOME_INSIDE, "DISABLE_AUTOUPDATER": "1", "NO_PROXY": "proxy"}
        if arguments.product == "claude":
            inside["ANTHROPIC_BASE_URL"] = "http://proxy:8080"
            inside["CLAUDE_CODE_OAUTH_TOKEN"] = PLACEHOLDER_TOKEN
            inside["CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"] = "1"
        else:
            inside["CODEX_HOME"] = f"{HOME_INSIDE}/codex"
        if arguments.product == "codex" or arguments.allow:
            inside["HTTP_PROXY"] = inside["HTTPS_PROXY"] = "http://proxy:3128"
        for name, value in inside.items():
            command += ["--env", f"{name}={value}"]
        for name in arguments.env:
            # By name only, so that no value shows in a process list.
            command += ["--env", name]
        return [*command, IMAGE, program, *arguments.arguments]


def requested_mounts(arguments: argparse.Namespace) -> tuple[list[str], str]:
    """Check what the caller asks for before anything is created; return the mounts and the program's path inside."""
    if arguments.product == "claude" and not os.environ.get(arguments.claude_token_env):
        raise BoxError(f"{arguments.claude_token_env} is not set; it holds a token from `claude setup-token`")
    if arguments.claude_token_env in arguments.env:
        raise BoxError(f"--env {arguments.claude_token_env} would put the token in the box")
    workdir = os.path.abspath(arguments.workdir)
    if not os.path.isdir(workdir):
        raise BoxError(f"--workdir {arguments.workdir} is not a folder")
    mounts = ["--volume", f"{mountable(workdir)}:{workdir}"]
    for mount in arguments.mount:
        source, _, target = mount.partition(":")
        if not target.startswith("/") or target == "/" or ":" in target:
            raise BoxError(f"--mount {mount}: give it as SOURCE:TARGET, with an absolute TARGET")
        mounts += ["--volume", f"{mountable(source)}:{target}:ro"]
    if arguments.product == "codex":
        if not arguments.codex_home:
            raise BoxError("codex needs --codex-home, the folder with its login")
        mounts += ["--volume", f"{mountable(arguments.codex_home)}:{HOME_INSIDE}/codex"]
    program_mount, program = _program(arguments.product, arguments.program)
    return [*mounts, *program_mount], program


def run(arguments: argparse.Namespace) -> int:
    received: list[int] = []

    def stop(number: int, _frame: FrameType | None) -> None:
        received.append(number)
        raise KeyboardInterrupt

    mounts, program = requested_mounts(arguments)
    for number in STOP_SIGNALS:
        signal.signal(number, stop)
    box = None
    try:
        box = Box()
        proxy = box.start_proxy(arguments)
        box.agent = subprocess.Popen(box.command(arguments, mounts, program, proxy))
        status = box.agent.wait()
        return status if status >= 0 else 128 - status
    except KeyboardInterrupt:
        return 128 + (received[0] if received else signal.SIGINT)
    finally:
        if box is not None:
            box.close()


def _image_id(tag: str) -> str:
    done = subprocess.run(
        ["podman", "image", "inspect", tag, "--format", "{{.Id}}"], capture_output=True, text=True, check=False
    )
    return done.stdout.strip() if done.returncode == 0 else ""


def build(tag: str, containerfile: Path) -> None:
    """Build the image, and remove the one that it replaces."""
    old = _image_id(tag)
    # Without layers, so that no untagged intermediate images stay behind.
    command = ["podman", "build", "--layers=false", "--label", f"{LABEL}=1", "--tag", tag]
    command += ["--file", str(containerfile), str(containerfile.parent)]
    if subprocess.run(command, check=False).returncode != 0:
        raise BoxError("podman build failed")
    if old and old != _image_id(tag):
        labels = json.loads(_podman("image", "inspect", old, "--format", "{{json .Labels}}")) or {}
        # An image that a running box still uses stays until `cleanup`.
        if LABEL in labels and subprocess.run(["podman", "rmi", old], capture_output=True, check=False).returncode:
            print(f"{PREFIX}: the replaced image {old[:12]} is in use; `cleanup` removes it later", file=sys.stderr)


def cleanup() -> None:
    """Remove the containers and networks whose launcher is gone, and replaced images that nothing uses."""

    def dead(labels: dict[str, str]) -> bool:
        owner = labels.get(OWNER_LABEL, "")
        return not owner or _owner(int(owner.partition(":")[0])) != owner

    selected = ["--filter", f"label={LABEL}", "--format", "json"]
    for container in json.loads(_podman("ps", "--all", *selected) or "[]"):
        if dead(container.get("Labels") or {}):
            _podman("rm", "--force", "--ignore", "--time", "0", container["Id"])
            print(f"removed container {container['Names'][0]}")
    for network in json.loads(_podman("network", "ls", *selected) or "[]"):
        if dead(network.get("labels") or {}):
            _podman("network", "rm", network["name"])
            print(f"removed network {network['name']}")
    for image in json.loads(_podman("images", *selected) or "[]"):
        untagged = not image.get("Names")
        if untagged and not subprocess.run(["podman", "rmi", image["Id"]], capture_output=True, check=False).returncode:
            print(f"removed image {image['Id'][:12]}")


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(prog=PREFIX, description=__doc__.partition("\n")[0], allow_abbrev=False)
    commands = result.add_subparsers(dest="command", required=True)
    start = commands.add_parser("run", help="run one agent; the product's arguments follow `--`", allow_abbrev=False)
    start.add_argument("product", choices=("claude", "codex"))
    start.add_argument("--workdir", required=True, help="the folder the agent works in; it stays afterwards")
    start.add_argument("--mount", action="append", default=[], metavar="SOURCE:TARGET", help="read-only; repeatable")
    start.add_argument("--program", help="the product's binary; default: the one on PATH")
    start.add_argument("--time-limit", type=int, default=DEFAULT_TIME_LIMIT, metavar="SECONDS")
    start.add_argument("--env", action="append", default=[], metavar="NAME", help="pass this variable in; repeatable")
    start.add_argument("--claude-token-env", default="CLAUDE_CODE_OAUTH_TOKEN", metavar="NAME")
    start.add_argument("--codex-home", metavar="DIR", help="the Codex home with the login; mounted writable")
    # These three let a local stand-in take the model's place.
    start.add_argument("--upstream", default="https://api.anthropic.com", help="where Claude's requests go")
    start.add_argument("--outside-network", metavar="NAME", help="put the proxy on this network instead of a new one")
    start.add_argument("--allow", action="append", default=[], metavar="HOST:PORT", help="one more host to reach")
    image = commands.add_parser("build", help="build the image", allow_abbrev=False)
    image.add_argument("--tag", default=IMAGE)
    image.add_argument("--file", type=Path, default=HERE / "Containerfile")
    commands.add_parser("cleanup", help="remove what killed runs left behind", allow_abbrev=False)
    return result


def main(argv: Sequence[str]) -> int:
    split = argv.index("--") if "--" in argv else len(argv)
    arguments = parser().parse_args(argv[:split])
    arguments.arguments = list(argv[split + 1 :])
    try:
        if arguments.command == "run":
            return run(arguments)
        if arguments.command == "build":
            build(arguments.tag, arguments.file)
        else:
            cleanup()
    except (BoxError, OSError) as error:
        print(f"{PREFIX}: error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
