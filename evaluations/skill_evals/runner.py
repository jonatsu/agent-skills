"""Start promptfoo with a short environment, and stop everything it started."""

from __future__ import annotations

import contextlib
import os
import shutil
import signal
import subprocess
import sys
import tempfile
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path

from skill_evals.errors import RunError

EVALUATIONS = Path(__file__).resolve().parents[1]
PROMPTFOO = EVALUATIONS / "node_modules" / ".bin" / "promptfoo"
STOP_GRACE_SECONDS = 10
STOP_SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)


@contextlib.contextmanager
def signals_held() -> Iterator[None]:
    """Keep a signal from cutting cleanup short; one that arrives is delivered when the block ends."""
    before = signal.pthread_sigmask(signal.SIG_BLOCK, STOP_SIGNALS)
    try:
        yield
    finally:
        signal.pthread_sigmask(signal.SIG_SETMASK, before)


@contextlib.contextmanager
def work_folder() -> Iterator[Path]:
    """Yield the run's temporary folder, and remove it however the block ends."""
    folder = tempfile.TemporaryDirectory(prefix="skill-eval-")
    try:
        yield Path(folder.name).resolve()
    finally:
        with signals_held():
            folder.cleanup()


def program(name: str) -> str:
    found = shutil.which(name)
    if found is None:
        raise RunError(f"{name} is not on PATH")
    return found


def version_of(command: str) -> str:
    completed = subprocess.run([command, "--version"], capture_output=True, text=True, check=False, timeout=60)
    if completed.returncode != 0:
        raise RunError(f"{command} --version failed: {completed.stderr.strip()}")
    return completed.stdout.strip()


def codex_home(environment: Mapping[str, str]) -> str:
    """Return the clean Codex home, without reading anything in it."""
    setup = "see evaluations/README.md, Setup"
    value = environment.get("SKILL_EVALS_CODEX_HOME", "")
    if not value:
        raise RunError(f"SKILL_EVALS_CODEX_HOME is not set; it names a Codex home used only for evaluations ({setup})")
    home = Path(value).expanduser().resolve()
    own = [Path(environment["HOME"]) / ".codex"] if environment.get("HOME") else []
    if environment.get("CODEX_HOME"):
        own.append(Path(environment["CODEX_HOME"]).expanduser())
    if home in [path.resolve() for path in own]:
        raise RunError(f"{home} is your everyday Codex home, with your own settings in it ({setup})")
    if not (home / "auth.json").is_file():
        raise RunError(f"{home} has no auth.json, so Codex is not logged in there ({setup})")
    for name in ("AGENTS.md", "AGENTS.override.md"):
        if os.path.lexists(home / name):
            raise RunError(f"{home} has {name}, which every run would load ({setup})")
    return str(home)


def codex_instructions(home: str) -> set[str]:
    """Name what Codex would load from `home` as instructions.

    A run can write to the home, which holds its login, so the command compares this before and after the runs.
    Codex's own skills lie under a name that starts with a dot.
    """
    found = {name for name in ("AGENTS.md", "AGENTS.override.md") if os.path.lexists(Path(home) / name)}
    return found | {f"skills/{path.name}" for path in Path(home, "skills").glob("*") if not path.name.startswith(".")}


def promptfoo_environment(
    environment: Mapping[str, str], root: Path, path_entries: list[str], more: Sequence[str] = ()
) -> dict[str, str]:
    """Pass on only what the products need to start and to find their logins; no API key gets through."""
    names = ("HOME", "LANG", *more)
    passed = {name: environment[name] for name in names if name in environment}
    return passed | {
        "PATH": os.pathsep.join(dict.fromkeys([*path_entries, "/usr/bin", "/bin"])),
        "TMPDIR": str(root / "tmp"),
        "PROMPTFOO_CONFIG_DIR": str(root / "state"),
        "PROMPTFOO_PYTHON": sys.executable,
        "PROMPTFOO_DISABLE_TELEMETRY": "1",
        "PROMPTFOO_DISABLE_UPDATE": "1",
        # Its retries would start more agent runs than the plan counted.
        "PROMPTFOO_DISABLE_ADAPTIVE_SCHEDULER": "true",
    }


def _processes_under(folder: Path) -> list[int]:
    """Return processes whose working directory is inside `folder`; only runs of this command work there."""
    found = []
    for entry in Path("/proc").glob("[0-9]*"):
        with contextlib.suppress(OSError):
            if Path(os.readlink(entry / "cwd")).is_relative_to(folder) and int(entry.name) != os.getpid():
                found.append(int(entry.name))
    return found


def _stop(process: subprocess.Popen[bytes], root: Path) -> None:
    for signal_number in (signal.SIGTERM, signal.SIGKILL):
        with contextlib.suppress(ProcessLookupError):
            os.killpg(process.pid, signal_number)
        for stray in _processes_under(root):
            with contextlib.suppress(ProcessLookupError):
                os.kill(stray, signal_number)
        with contextlib.suppress(subprocess.TimeoutExpired):
            process.wait(timeout=STOP_GRACE_SECONDS)
            if signal_number == signal.SIGKILL or not _processes_under(root):
                # Members of the group that ignored SIGTERM.
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(process.pid, signal.SIGKILL)
                return


def run_promptfoo(config: Path, output: Path, log: Path, root: Path, environment: Mapping[str, str], jobs: int) -> int:
    command = [str(PROMPTFOO), "eval", "-c", str(config), "-o", str(output), "-j", str(jobs)]
    command += ["--no-cache", "--no-share", "--no-table", "--no-progress-bar"]
    with log.open("wb") as stream:
        process = subprocess.Popen(
            command,
            cwd=root,
            env=dict(environment),
            stdin=subprocess.DEVNULL,
            stdout=stream,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            return process.wait()
        finally:
            with signals_held():
                _stop(process, root)
