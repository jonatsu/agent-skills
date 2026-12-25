#!/usr/bin/env python3
"""Render PlantUML sources to SVG, or check that each committed SVG matches its source.

Each `<name>.puml` is rendered into a temporary folder and compared byte for byte with the `<name>.svg` beside it.
Rendering runs in the PlantUML container image with networking off and the sources mounted read-only, or through a
local `plantuml` command given with `--plantuml`. Uses only the Python standard library.

    check-plantuml.py check [options] PATH...    report missing, stale, and broken diagrams; exit 1 when any is found
    check-plantuml.py render [options] PATH...   write each source's SVG beside it

A PATH is a `.puml` file or a folder searched recursively for `.puml` files. Every source and include must sit under
`--root`, which defaults to the current folder and is mounted read-only. A source must produce exactly one SVG named
after its file, so keep one diagram per file, give its start line, such as `@startuml`, no name of its own, and
split a `newpage` sequence into separate files; any other output is reported as extra. `render` replaces each SVG atomically and refuses a symbolic
link in its place.

Exit status: 0 when every diagram is in sync or rendered, 1 when a diagram is missing, stale, extra, or does not
render, 2 on a usage error or when no renderer can run.
"""

from __future__ import annotations

import argparse
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

SOURCE_SUFFIX = ".puml"
OUTPUT_SUFFIX = ".svg"
IMAGE_VARIABLE = "PLANTUML_IMAGE"
CONTAINER_SOURCE_ROOT = "/data"
CONTAINER_OUTPUT_ROOT = "/out"
ENGINES = ("podman", "docker")
DEFAULT_TIMEOUT_SECONDS = 300
ENGINE_INFO_TIMEOUT_SECONDS = 30
PLANTUML_SYNTAX_ERROR = 200
RENDER_SUCCESS_STATUSES = (0, PLANTUML_SYNTAX_ERROR)
EXIT_IN_SYNC = 0
EXIT_DIAGRAM_PROBLEM = 1
EXIT_USAGE = 2


class UsageError(Exception):
    """The command line or the environment cannot support a run."""


@dataclass(frozen=True)
class ContainerRenderer:
    """PlantUML run from a container image by Podman or Docker."""

    engine: str
    image: str
    timeout: int
    rootless: bool


@dataclass(frozen=True)
class LocalRenderer:
    """PlantUML run as a local command, such as `plantuml` or `java -jar plantuml.jar`."""

    command: tuple[str, ...]
    timeout: int


Renderer = ContainerRenderer | LocalRenderer


def find_sources(paths: list[Path]) -> list[Path]:
    """Return every `.puml` file named or found under the given folders, resolved and sorted."""
    sources: set[Path] = set()
    for path in paths:
        if path.is_dir():
            sources.update(found.resolve() for found in path.rglob(f"*{SOURCE_SUFFIX}"))
        elif path.is_file():
            sources.add(path.resolve())
        else:
            raise UsageError(f"no such file or folder: {path}")
    if not sources:
        raise UsageError(f"no {SOURCE_SUFFIX} files found in: {' '.join(str(path) for path in paths)}")
    return sorted(sources)


def mount_root(sources: list[Path], requested: Path | None) -> Path:
    """Return the folder mounted for rendering, which must contain every source and its includes."""
    root = (requested or Path.cwd()).resolve()
    outside = [source for source in sources if not source.is_relative_to(root)]
    if outside:
        raise UsageError(f"--root {root} does not contain {outside[0]}")
    return root


def choose_renderer(arguments: argparse.Namespace) -> Renderer:
    """Settle the renderer from the options and the environment, or explain what is missing."""
    timeout: int = arguments.timeout
    local: str | None = arguments.plantuml
    if local:
        return LocalRenderer(tuple(shlex.split(local)), timeout)
    image: str | None = arguments.image or os.environ.get(IMAGE_VARIABLE)
    if not image:
        raise UsageError(f"no PlantUML image: pass --image or set {IMAGE_VARIABLE}, ideally pinned by digest")
    requested: str | None = arguments.engine
    engine = requested or next((name for name in ENGINES if shutil.which(name)), None)
    if engine is None or shutil.which(engine) is None:
        raise UsageError(f"no container engine found: install {' or '.join(ENGINES)}, or pass --plantuml")
    return ContainerRenderer(engine, image, timeout, maps_caller_to_root(engine))


def maps_caller_to_root(engine: str) -> bool:
    """Tell whether the engine already runs the container's root as the caller, as rootless Docker does."""
    if Path(engine).name != "docker":
        return False
    try:
        info = subprocess.run(
            [engine, "info", "--format", "{{.SecurityOptions}}"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=ENGINE_INFO_TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return "rootless" in info.stdout


def render_command(renderer: Renderer, root: Path, folder: Path, output: Path, names: list[str]) -> list[str]:
    """Build the command that renders the named sources of one folder into the output folder."""
    plantuml_options = ["--svg", "--no-error-image"]
    if isinstance(renderer, LocalRenderer):
        return [*renderer.command, *plantuml_options, "--output-dir", str(output), *names]
    relative = folder.relative_to(root).as_posix()
    workdir = CONTAINER_SOURCE_ROOT if relative == "." else f"{CONTAINER_SOURCE_ROOT}/{relative}"
    if Path(renderer.engine).name == "podman":
        user = ["--userns=keep-id"]
    elif renderer.rootless:
        user = []
    else:
        user = ["--user", f"{os.getuid()}:{os.getgid()}"]
    return [
        renderer.engine,
        "run",
        "--rm",
        "--network=none",
        *user,
        "--volume",
        f"{root}:{CONTAINER_SOURCE_ROOT}:ro",
        "--volume",
        f"{output}:{CONTAINER_OUTPUT_ROOT}",
        "--workdir",
        workdir,
        renderer.image,
        *plantuml_options,
        "--output-dir",
        CONTAINER_OUTPUT_ROOT,
        *names,
    ]


@dataclass(frozen=True)
class Renders:
    """What one run produced: each source's fresh SVG, and every output file that belongs to no source."""

    fresh: dict[Path, Path]
    extra: list[Path]


def render_all(renderer: Renderer, root: Path, sources: list[Path], scratch: Path) -> Renders:
    """Render every source into the scratch folder, one renderer run per source folder."""
    by_folder: dict[Path, list[Path]] = defaultdict(list)
    for source in sources:
        by_folder[source.parent].append(source)
    fresh: dict[Path, Path] = {}
    extra: list[Path] = []
    for index, (folder, folder_sources) in enumerate(sorted(by_folder.items())):
        output = scratch / str(index)
        output.mkdir()
        command = render_command(renderer, root, folder, output, [source.name for source in folder_sources])
        result = run_renderer(command, folder, renderer.timeout)
        message = (result.stderr or result.stdout).strip()
        if result.returncode not in RENDER_SUCCESS_STATUSES:
            raise UsageError(f"renderer failed with exit status {result.returncode}: {message}")
        if result.returncode == PLANTUML_SYNTAX_ERROR and message:
            print(message, file=sys.stderr)
        expected = {f"{source.stem}{OUTPUT_SUFFIX}": source for source in folder_sources}
        for produced in sorted(output.iterdir()):
            if produced.name in expected:
                fresh[expected[produced.name]] = produced
            else:
                extra.append(folder / produced.name)
    return Renders(fresh, extra)


def run_renderer(command: list[str], folder: Path, timeout: int) -> subprocess.CompletedProcess[str]:
    """Run one render command with no input, failing as a usage error when it cannot start or times out."""
    try:
        return subprocess.run(
            command, cwd=folder, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout, check=False
        )
    except OSError as error:
        raise UsageError(f"cannot run {command[0]}: {error}") from error
    except subprocess.TimeoutExpired as error:
        raise UsageError(f"renderer timed out after {timeout} s: {shlex.join(command)}") from error


def compare(sources: list[Path], renders: Renders, write: bool) -> int:
    """Report each broken, missing, or stale diagram and each extra output; with `write`, replace missing and stale SVGs."""
    problems = 0
    for output in renders.extra:
        print(f"extra: {output} belongs to no source; keep one diagram per file and give its start line no name")
        problems += 1
    for source in sources:
        committed = source.with_suffix(OUTPUT_SUFFIX)
        fresh = renders.fresh.get(source)
        if fresh is None:
            print(f"broken: {source} does not render to {committed.name}")
            problems += 1
            continue
        if committed.is_symlink():
            print(f"refused: {committed} is a symbolic link")
            problems += 1
            continue
        state = (
            "missing" if not committed.is_file() else "stale" if committed.read_bytes() != fresh.read_bytes() else ""
        )
        if not state:
            continue
        if write:
            replace_atomically(fresh, committed)
            print(f"rendered: {committed}")
        else:
            print(f"{state}: {committed}")
            problems += 1
    return EXIT_DIAGRAM_PROBLEM if problems else EXIT_IN_SYNC


def replace_atomically(fresh: Path, committed: Path) -> None:
    """Copy the fresh SVG beside the committed one, then rename it over it, so a reader never sees half a file."""
    staging = committed.with_name(f".{committed.name}.tmp")
    shutil.copyfile(fresh, staging)
    os.replace(staging, committed)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("check", "render"), help="compare with the committed SVGs, or write them")
    parser.add_argument("paths", nargs="+", type=Path, metavar="PATH", help=".puml files or folders to search")
    parser.add_argument("--image", help=f"container image, pinned by digest; default ${IMAGE_VARIABLE}")
    parser.add_argument("--engine", choices=ENGINES, help="container engine; default the first one installed")
    parser.add_argument("--plantuml", help="local PlantUML command to run instead of a container, such as 'plantuml'")
    parser.add_argument(
        "--root", type=Path, help="folder mounted read-only, holding every source and include; default the current one"
    )
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SECONDS, help="seconds per render run")
    arguments = parser.parse_args(argv)
    try:
        sources = find_sources(arguments.paths)
        root = mount_root(sources, arguments.root)
        renderer = choose_renderer(arguments)
        with tempfile.TemporaryDirectory(prefix="check-plantuml-") as scratch:
            renders = render_all(renderer, root, sources, Path(scratch))
            return compare(sources, renders, write=arguments.mode == "render")
    except UsageError as error:
        print(f"check-plantuml: {error}", file=sys.stderr)
        return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
