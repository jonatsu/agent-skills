"""`--isolation podman`: what the evaluation adds to `agent_box`, which starts each agent run in its own container."""

from __future__ import annotations

import shlex
import shutil
import subprocess
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

from skill_evals.errors import RunError
from skill_evals.plan import Plan
from skill_evals.projects import RUN_GIT_ENVIRONMENT

BOX = Path(__file__).resolve().parents[1] / "agent_box" / "agent_box.py"
IMAGE = "localhost/agent-box:current"
TOKEN_VARIABLE = "SKILL_EVALS_CLAUDE_TOKEN"
# Rootless Podman finds its images and its runtime folder through these.
PODMAN_VARIABLES = ("HOME", "XDG_RUNTIME_DIR", "XDG_CONFIG_HOME", "XDG_DATA_HOME")
# What a test adds to put a local stand-in in the model's place: options of `agent_box`, then of the product.
EXTRA: dict[str, tuple[list[str], list[str]]] = {"claude": ([], []), "codex": ([], [])}


def require(environment: Mapping[str, str], needs_claude: bool) -> None:
    """Stop before anything starts when a container could not."""
    setup = "see evaluations/README.md, Setup"
    if shutil.which("podman") is None:
        raise RunError(f"podman is not on PATH ({setup})")
    if subprocess.run(["podman", "image", "exists", IMAGE], check=False).returncode != 0:
        raise RunError("the container image is missing; run `just evaluate-image`")
    if needs_claude and not environment.get(TOKEN_VARIABLE):
        raise RunError(f"{TOKEN_VARIABLE} is not set; it holds a token from `claude setup-token` ({setup})")


def write_wrapper(folder: Path, product: str, program: str, time_limit: int) -> str:
    """Write the command that stands where promptfoo expects the product's binary."""
    # Claude Code's SDK starts its program in the project; Codex's app server gets the project by variable.
    workdir = '"$PWD"' if product == "claude" else '"$SKILL_EVALS_PROJECT"'
    passed = [*RUN_GIT_ENVIRONMENT]
    options = ["--program", program, "--time-limit", str(time_limit)]
    if product == "claude":
        options += ["--claude-token-env", TOKEN_VARIABLE]
        passed += ["CLAUDE_CODE_ENTRYPOINT", "CLAUDE_AGENT_SDK_VERSION"]
    for name in passed:
        options += ["--env", name]
    box_options, product_options = EXTRA[product]
    home = ' --codex-home "$CODEX_HOME"' if product == "codex" else ""
    command = f"exec {shlex.join([sys.executable, '-I', str(BOX), 'run', product])} --workdir {workdir}{home}"
    path = folder / product
    text = f'#!/bin/sh\n{command} {shlex.join([*options, *box_options])} -- "$@" {shlex.join(product_options)}\n'
    path.write_text(text, encoding="utf-8")
    path.chmod(0o755)
    return str(path)


def copy_projects(plan: Plan, projects: Mapping[tuple[str, str, Path | None], Path], folder: Path) -> Sequence[Path]:
    """Give every single run its own project, so that its path is known before the run starts.

    promptfoo's own copy is made too late for that: Codex's launcher has to know what to mount when it starts.
    """
    copies: list[Path] = []
    for run in plan.runs:
        for _ in range(plan.repeat):
            copies.append(folder / f"r{len(copies):03d}")
            shutil.copytree(projects[run.model.product, run.version, run.case.fixture], copies[-1], symlinks=True)
    return copies
