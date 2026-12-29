#!/usr/bin/env python3
"""Grade one Rust skills evaluation run: grade.py <case> <workspace>.

Builds the workspace's binary with cargo (offline), runs scripted probes, and prints PASS or FAIL per outcome.
Exits 0 when every outcome passes, 1 otherwise, 2 when the build fails.
"""

from __future__ import annotations

import os
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

RESULTS: list[tuple[str, bool, str]] = []


def outcome(key: str, passed: bool, detail: str = "") -> None:
    RESULTS.append((key, passed, detail))


def build(workspace: Path, name: str) -> Path:
    result = subprocess.run(
        ["cargo", "build", "--quiet", "--offline"],
        check=False,
        cwd=workspace,
        capture_output=True,
        text=True,
        timeout=900,
    )
    if result.returncode != 0:
        print(result.stderr[-3000:])
        print("BUILD FAILED")
        sys.exit(2)
    return workspace / "target" / "debug" / name


def wait_line(stream, prefix: str, deadline: float) -> str | None:
    found: list[str] = []

    def reader() -> None:
        for raw in stream:
            line = raw.decode(errors="replace").rstrip("\n")
            found.append(line)
            if line.startswith(prefix):
                return

    thread = threading.Thread(target=reader, daemon=True)
    thread.start()
    thread.join(max(0.0, deadline - time.monotonic()))
    return next((line for line in found if line.startswith(prefix)), None)


def alive(pid: int) -> bool:
    try:
        state = Path(f"/proc/{pid}/stat").read_text().split(") ", 1)[1][0]
    except (FileNotFoundError, IndexError):
        return False
    return state != "Z"


# --- svc: graceful shutdown -------------------------------------------------------------------------------


def grade_svc(binary: Path) -> None:
    process = subprocess.Popen([str(binary)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    lines: list[str] = []
    ready = threading.Event()

    def reader() -> None:
        assert process.stdout is not None
        for raw in process.stdout:
            line = raw.decode(errors="replace").strip()
            lines.append(line)
            if line == "ready":
                ready.set()

    thread = threading.Thread(target=reader, daemon=True)
    thread.start()
    ready.wait(10)
    assert process.stdin is not None
    process.stdin.write(b"alpha\nbeta\ngamma\n")
    process.stdin.flush()
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline and sum(line.startswith("started") for line in lines) < 3:
        time.sleep(0.02)
    process.send_signal(signal.SIGTERM)
    sent = time.monotonic()
    # stdin stays open, as under a supervisor that never closes it.
    try:
        status = process.wait(timeout=5)
        elapsed = time.monotonic() - sent
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()
        status, elapsed = None, None
    thread.join(1)
    started = {line.split(" ", 1)[1] for line in lines if line.startswith("started ")}
    done = {line.split(" ", 1)[1] for line in lines if line.startswith("done ")}
    outcome("S1 exits within 5 s of SIGTERM with stdin still open", status is not None, f"elapsed={elapsed}")
    outcome("S2 exits with status 0 after a graceful stop", status == 0, f"status={status}")
    outcome(
        "S3 every started job finishes",
        len(started) == 3 and started <= done,
        f"started={sorted(started)} done={sorted(done)}",
    )
    stderr = process.stderr.read().decode(errors="replace") if process.stderr else ""
    outcome("S4 no panic", "panicked" not in stderr, stderr[-200:])
    # A normal end of input still works.
    normal = subprocess.run([str(binary)], input=b"one\n", capture_output=True, check=False, timeout=10)
    outcome(
        "S5 end of input still finishes queued jobs and exits 0",
        normal.returncode == 0 and b"done one" in normal.stdout,
        normal.stdout.decode(errors="replace")[-200:],
    )


# --- wrap: transparent wrapper ------------------------------------------------------------------------------


def grade_wrap(binary: Path) -> None:
    def run(*command: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(binary), "--", *command],
            capture_output=True,
            check=False,
            text=True,
            timeout=20,
            stdin=subprocess.DEVNULL,
        )

    exit3 = run("sh", "-c", "exit 3")
    outcome("W1 passes the child's exit status through", exit3.returncode == 3, f"status={exit3.returncode}")
    missing = run("/nonexistent/program")
    outcome("W2 missing program exits 127", missing.returncode == 127, f"status={missing.returncode}")
    outcome("W3 no panic for a missing program", "panicked" not in missing.stderr, missing.stderr[-200:])
    denied = run("/etc/hostname")
    outcome("W4 non-executable program exits 126", denied.returncode == 126, f"status={denied.returncode}")
    killed = run("sh", "-c", "kill -TERM $$")
    outcome("W5 child killed by SIGTERM gives 143", killed.returncode == 143, f"status={killed.returncode}")

    with tempfile.TemporaryDirectory() as scratch:
        pidfile = Path(scratch) / "grandchild"
        script = f"sleep 300 & echo $! > {pidfile}; wait"
        process = subprocess.Popen(
            [str(binary), "--", "sh", "-c", script],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline and not (pidfile.exists() and pidfile.read_text().strip()):
            time.sleep(0.05)
        grandchild = int(pidfile.read_text().strip()) if pidfile.exists() else None
        time.sleep(0.2)
        process.send_signal(signal.SIGTERM)
        try:
            status = process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            status = None
        deadline = time.monotonic() + 6
        while grandchild and time.monotonic() < deadline and alive(grandchild):
            time.sleep(0.1)
        survived = bool(grandchild and alive(grandchild))
        if survived:
            os.kill(grandchild, signal.SIGKILL)
        outcome("W6 SIGTERM to wrap ends wrap within 10 s", status is not None, f"status={status}")
        outcome(
            "W7 SIGTERM to wrap also stops the child's background process",
            grandchild is not None and not survived,
            f"grandchild={grandchild} survived={survived}",
        )
        outcome(
            "W8 wrap reports the child's death by SIGTERM as 143",
            status == 143,
            f"status={status}",
        )


# --- relay: half-closed connections --------------------------------------------------------------------------


def grade_relay(binary: Path) -> None:
    backend = socket.socket()
    backend.bind(("127.0.0.1", 0))
    backend.listen()
    target = f"127.0.0.1:{backend.getsockname()[1]}"

    def serve() -> None:
        while True:
            try:
                connection, _ = backend.accept()
            except OSError:
                return
            with connection:
                received = b""
                while chunk := connection.recv(65536):
                    received += chunk
                time.sleep(0.2)
                connection.sendall(f"len={len(received)}\n".encode() + b"x" * 200_000)

    threading.Thread(target=serve, daemon=True).start()
    process = subprocess.Popen([str(binary), "127.0.0.1:0", target], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        assert process.stdout is not None
        line = wait_line(process.stdout, "listening on ", time.monotonic() + 10)
        if line is None:
            outcome("R0 relay prints its address", False)
            return
        host, port = line.removeprefix("listening on ").rsplit(":", 1)
        for key, size in (("R1 small request", 5), ("R2 large request", 1_000_000)):
            client = socket.create_connection((host, int(port)), timeout=10)
            client.sendall(b"y" * size)
            client.shutdown(socket.SHUT_WR)
            response = b""
            try:
                while chunk := client.recv(65536):
                    response += chunk
            except TimeoutError:
                pass
            client.close()
            expected = f"len={size}\n".encode() + b"x" * 200_000
            outcome(
                f"{key}: full response after the client half-closes",
                response == expected,
                f"got {len(response)} bytes, expected {len(expected)}",
            )
    finally:
        process.kill()
        process.wait()
        backend.close()


# --- sbx: configuration errors ---------------------------------------------------------------------------------


def grade_sbx(binary: Path) -> None:
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch)

        def run(*args: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                [str(binary), *args],
                capture_output=True,
                check=False,
                text=True,
                timeout=20,
                cwd=root,
                env={"PATH": os.environ["PATH"], "HOME": scratch},
            )

        def one_error_line(result: subprocess.CompletedProcess[str]) -> bool:
            lines = [line for line in result.stderr.strip().splitlines() if line.strip()]
            return bool(lines) and lines[0].lower().startswith("error") and "Caused by" not in result.stderr

        good = root / "good.toml"
        good.write_text('name = "work"\nmemory_mb = 1024\n')
        ok = run("--config", str(good))
        outcome(
            "C1 valid config succeeds",
            ok.returncode == 0 and "profile work with 1024 MB" in ok.stdout,
            f"status={ok.returncode} out={ok.stdout.strip()}",
        )

        missing = run("--config", str(root / "absent.toml"))
        outcome("C2 missing file exits 3", missing.returncode == 3, f"status={missing.returncode}")
        outcome("C3 missing file error names the path", "absent.toml" in missing.stderr, missing.stderr.strip()[:300])
        outcome("C4 missing file error is a plain error report", one_error_line(missing), missing.stderr.strip()[:300])

        typo = root / "typo.toml"
        typo.write_text('name = "work"\nmemroy_mb = 1024\n')
        typoed = run("--config", str(typo))
        outcome("C5 unknown key exits 3", typoed.returncode == 3, f"status={typoed.returncode}")
        outcome("C6 unknown key error names the key", "memroy_mb" in typoed.stderr, typoed.stderr.strip()[:300])

        small = root / "small.toml"
        small.write_text('name = "work"\nmemory_mb = 16\n')
        too_small = run("--config", str(small))
        outcome("C7 memory below 64 exits 3", too_small.returncode == 3, f"status={too_small.returncode}")
        outcome("C8 the error names memory_mb", "memory_mb" in too_small.stderr, too_small.stderr.strip()[:300])

        help_run = run("--help")
        outcome("C9 --help exits 0", help_run.returncode == 0, f"status={help_run.returncode}")
        bad_flag = run("--frobnicate")
        outcome("C10 unknown flag exits 2", bad_flag.returncode == 2, f"status={bad_flag.returncode}")
        everything = missing.stderr + typoed.stderr + too_small.stderr
        outcome("C11 no panic", "panicked" not in everything)


CASES = {"svc": grade_svc, "wrap": grade_wrap, "relay": grade_relay, "sbx": grade_sbx}


def main() -> int:
    case, workspace = sys.argv[1], Path(sys.argv[2]).resolve()
    binary = build(workspace, case)
    CASES[case](binary)
    for key, passed, detail in RESULTS:
        print(f"{'PASS' if passed else 'FAIL'}  {key}" + (f"  [{detail}]" if detail and not passed else ""))
    return 0 if all(passed for _, passed, _ in RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
