#!/usr/bin/env python3
"""Render PlantUML sources to SVG, or check that each committed SVG matches its source.

Render the `<name>.puml` sources of each folder into a temporary folder, one renderer run per folder, and compare each
result with the `<name>.svg` beside its source. Render in a container with networking off and the sources mounted
read-only. By default the container runs the image that `container/Dockerfile`, beside this script's folder, builds as
`localhost/plantuml-diagrams:<PlantUML version>-<revision>`; the script prints the build command when the image is
missing. `--image` or `PLANTUML_IMAGE` names another image instead, best pinned by digest; a registry image pinned by
tag only works but prints a warning. The engine never pulls an image during a run, so pull a registry image first; the
script prints the pull command when it is absent. Alternatively, pass a local `plantuml` command with `--plantuml`. Uses only the
Python standard library.

    check-plantuml.py check [options] PATH...    report missing, stale, and broken diagrams; exit 1 when any is found
    check-plantuml.py render [options] PATH...   write each source's SVG beside it

A PATH is a `.puml` file or a folder searched recursively for `.puml` files. Keep every source and include under
`--root`, which defaults to the current folder and is mounted read-only. Keep one diagram per file and leave its
start line, such as `@startuml`, unnamed so the SVG takes the source's basename. The checker reports and does not
render a source in three cases: its start line has a name; its file name starts with `-`, which the renderer would
read as an option; or its stem is a sibling's stem plus `_` and three digits, such as `a_001.puml` beside `a.puml`,
because PlantUML writes extra pages of `a.puml` under that name. Split a `newpage` sequence into separate files. The
checker reports all other output as extra. `render` replaces each SVG atomically and refuses symbolic links at its
destination.

Exit status: 0 when every diagram is in sync or rendered, 1 when a diagram is rejected, missing, stale, extra, or does
not render, 2 on a usage error or when no renderer can run, such as a missing container engine or bundled image.
"""

from __future__ import annotations

import argparse
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import uuid
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

SOURCE_SUFFIX = ".puml"
OUTPUT_SUFFIX = ".svg"
IMAGE_VARIABLE = "PLANTUML_IMAGE"
# Tag of the image built from `container/Dockerfile`; its trailing number is that file's revision. Change the tag
# whenever the Dockerfile changes in a way that can change an SVG.
DEFAULT_IMAGE = "localhost/plantuml-diagrams:1.2026.10-1"
LOCAL_IMAGE_PREFIX = "localhost/"
CONTAINER_DIRECTORY = Path(__file__).resolve().parent.parent / "container"
# Per engine, the arguments that succeed only when an image is in local storage.
IMAGE_PRESENCE_COMMANDS = {"podman": ("image", "exists"), "docker": ("image", "inspect")}
DIGEST_PINNED_IMAGE = re.compile(r"[^@\s]+@sha256:[0-9a-f]{64}")
# A start line such as `@startuml`, `@startmindmap`, or `@startuml(id=x)`, with anything after the keyword captured.
START_LINE = re.compile(r"\s*@start[a-z]+(?P<rest>.*)", re.IGNORECASE)
# The stem PlantUML gives the extra pages of a diagram: the diagram's stem, an underscore, and three digits.
PAGE_SUFFIX = re.compile(r"_[0-9]{3}")
PLANTUML_COMMENT = "'"
CONTAINER_SOURCE_ROOT = "/data"
CONTAINER_OUTPUT_ROOT = "/out"
ENGINES = ("podman", "docker")
CONTAINER_NAME_PREFIX = "check-plantuml-"
MAX_SOURCES = 100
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
    selinux_label: bool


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
        candidates: Iterator[Path]
        if path.is_dir():
            candidates = (found for found in path.rglob(f"*{SOURCE_SUFFIX}") if found.is_file())
        elif path.is_file():
            candidates = iter((path,))
        else:
            raise UsageError(f"no such file or folder: {path}")
        for candidate in candidates:
            sources.add(candidate.resolve())
            if len(sources) > MAX_SOURCES:
                raise UsageError(
                    f"at most {MAX_SOURCES} {SOURCE_SUFFIX} sources per run; split the paths into several runs"
                )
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
    image: str = arguments.image or os.environ.get(IMAGE_VARIABLE) or DEFAULT_IMAGE
    if image.startswith("-"):
        raise UsageError("PlantUML image must not start with '-', which the container engine would read as an option")
    if not image.startswith(LOCAL_IMAGE_PREFIX) and not DIGEST_PINNED_IMAGE.fullmatch(image):
        print(
            f"check-plantuml: warning: image {image} is not pinned by digest, so the rendered SVGs may change when "
            + "the tag moves; pin it as name@sha256:<64 lowercase hex characters>",
            file=sys.stderr,
        )
    requested: str | None = arguments.engine
    engine = requested or next((name for name in ENGINES if shutil.which(name)), None)
    if engine is None or shutil.which(engine) is None:
        raise UsageError(f"no container engine found: install {' or '.join(ENGINES)}, or pass --plantuml")
    if image == DEFAULT_IMAGE:
        require_built(engine, image)
    return ContainerRenderer(engine, image, timeout, maps_caller_to_root(engine), arguments.selinux_label)


def image_is_present(engine: str, image: str) -> bool:
    """Tell whether the engine's local storage holds the image; raises `OSError` or `TimeoutExpired` when it cannot ask."""
    present = [engine, *IMAGE_PRESENCE_COMMANDS[Path(engine).name], image]
    result = subprocess.run(
        present,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=ENGINE_INFO_TIMEOUT_SECONDS,
        check=False,
    )
    return result.returncode == 0


def missing_image_message(engine: str, image: str) -> str:
    """Say how to get an image the engine's local storage lacks: build the bundled one, pull any other."""
    if image == DEFAULT_IMAGE:
        build = [engine, "build", "-t", image, "-f", str(CONTAINER_DIRECTORY / "Dockerfile"), str(CONTAINER_DIRECTORY)]
        return f"image {image} is not built; build it once with: {shlex.join(build)}"
    return f"image {image} is not in local storage; pull it once with: {shlex.join([engine, 'pull', image])}"


def require_built(engine: str, image: str) -> None:
    """Fail with the command that builds the image when the engine's local storage lacks it.

    Only the bundled image gets this check up front: the run never pulls, so `render_all` explains the absence of any
    other image after a failed run, without asking the engine on the way to a successful one.
    """
    try:
        present = image_is_present(engine, image)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise UsageError(f"cannot check for image {image} with {engine}: {error}") from error
    if not present:
        raise UsageError(missing_image_message(engine, image))


def maps_caller_to_root(engine: str) -> bool:
    """Tell whether the engine already runs the container's root as the caller, as rootless Docker does.

    When Docker cannot answer, warn on stderr and assume rootful user mapping, the default of a daemon run as root.
    """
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
    except (OSError, subprocess.TimeoutExpired) as error:
        reason = str(error)
    else:
        if info.returncode == 0:
            return "rootless" in info.stdout
        reason = info.stderr.strip() or f"exit status {info.returncode}"
    print(
        f"check-plantuml: warning: rootless detection failed ({reason}); assuming rootful user mapping, which "
        + "can fail to write the output folder under rootless Docker",
        file=sys.stderr,
    )
    return False


def container_name() -> str:
    """Return a fresh name for one render container, so a run that times out can remove it by that name."""
    return f"{CONTAINER_NAME_PREFIX}{uuid.uuid4().hex}"


def render_command(
    renderer: Renderer, root: Path, folder: Path, output: Path, names: list[str], name: str = ""
) -> list[str]:
    """Build the command that renders the named sources of one folder into the output folder.

    A container run takes `name` as its container name.
    """
    plantuml_options = ["--svg", "--no-error-image"]
    if isinstance(renderer, LocalRenderer):
        return [*renderer.command, *plantuml_options, "--output-dir", str(output), *names]
    relative = folder.relative_to(root).as_posix()
    workdir = CONTAINER_SOURCE_ROOT if relative == "." else f"{CONTAINER_SOURCE_ROOT}/{relative}"
    caller = ["--user", f"{os.getuid()}:{os.getgid()}"]
    if Path(renderer.engine).name == "podman":
        # Observed with Podman 5.7.0 and the bundled image, whose Dockerfile sets `USER plantuml`: `run --userns=keep-id`
        # alone runs `id` as that user (uid 10001), which cannot write the caller's output folder, and adding
        # `--user UID:GID` runs it as the caller's uid. The two options together map the caller to itself.
        user = ["--userns=keep-id", *caller]
    elif renderer.rootless:
        # Rootless Docker maps the container's root to the caller; the image's own USER would map to a subordinate id.
        user = ["--user", "0:0"]
    else:
        user = caller
    source_label = ",z" if renderer.selinux_label else ""
    output_label = ":z" if renderer.selinux_label else ""
    return [
        renderer.engine,
        "run",
        "--rm",
        "--name",
        name,
        "--network=none",
        "--pull=never",
        *user,
        "--volume",
        f"{root}:{CONTAINER_SOURCE_ROOT}:ro{source_label}",
        "--volume",
        f"{output}:{CONTAINER_OUTPUT_ROOT}{output_label}",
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
    """Render every source into the scratch folder, one renderer run per source folder.

    Outputs are matched to sources by file name. That is safe because `named_start_lines` keeps every source whose
    start line names its output out of the batch and `page_name_collisions` keeps every source named like a sibling's
    extra page out, so each SVG a run produces is named after the file it came from, or is reported as extra.
    """
    by_folder: dict[Path, list[Path]] = defaultdict(list)
    for source in sources:
        by_folder[source.parent].append(source)
    fresh: dict[Path, Path] = {}
    extra: list[Path] = []
    for folder, folder_sources in sorted(by_folder.items()):
        output = Path(tempfile.mkdtemp(prefix="folder-", dir=scratch))
        names = [source.name for source in folder_sources]
        if isinstance(renderer, ContainerRenderer):
            name = container_name()
            command = render_command(renderer, root, folder, output, names, name)
            try:
                result = run_renderer(command, folder, renderer.timeout)
            except BaseException:
                # Killing the engine's client on a timeout or an interrupt leaves the container running.
                remove_container(renderer.engine, name)
                raise
        else:
            result = run_renderer(render_command(renderer, root, folder, output, names), folder, renderer.timeout)
        message = (result.stderr or result.stdout).strip()
        if result.returncode not in RENDER_SUCCESS_STATUSES:
            if isinstance(renderer, ContainerRenderer):
                explain_absent_image(renderer)
            raise UsageError(f"renderer failed with exit status {result.returncode}: {message}")
        if result.returncode == PLANTUML_SYNTAX_ERROR and message:
            print(message, file=sys.stderr)
        expected = {source.with_suffix(OUTPUT_SUFFIX).name: source for source in folder_sources}
        for produced in sorted(output.iterdir()):
            if produced.name in expected and not produced.is_symlink() and produced.is_file():
                fresh[expected[produced.name]] = produced
            else:
                extra.append(folder / produced.name)
    return Renders(fresh, extra)


def explain_absent_image(renderer: ContainerRenderer) -> None:
    """Raise the pull or build command when a failed run was a missing image, which `--pull=never` makes fatal.

    Returns when the image is present or the engine cannot say, so the caller reports the failure as it was.
    """
    try:
        present = image_is_present(renderer.engine, renderer.image)
    except (OSError, subprocess.TimeoutExpired):
        return
    if not present:
        raise UsageError(missing_image_message(renderer.engine, renderer.image))


def remove_container(engine: str, name: str) -> None:
    """Force-remove the named render container, warning on stderr when the engine cannot confirm it is gone."""
    try:
        result = subprocess.run(
            [engine, "rm", "--force", name],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=ENGINE_INFO_TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        reason = str(error)
    else:
        if result.returncode == 0:
            return
        reason = result.stderr.strip() or f"exit status {result.returncode}"
    print(
        f"check-plantuml: warning: could not remove container {name} ({reason}); "
        + f"remove it with: {shlex.join([engine, 'rm', '--force', name])}",
        file=sys.stderr,
    )


def named_start_lines(sources: list[Path]) -> dict[Path, int]:
    """Return each source whose start line gives the diagram a name, with that line's number.

    PlantUML names the SVG after such a name instead of the file, so its output could stand in for another source's.
    """
    named: dict[Path, int] = {}
    for source in sources:
        try:
            text = source.read_text(encoding="utf-8", errors="replace")
        except OSError as error:
            raise UsageError(f"cannot read {source}: {error.strerror}") from error
        for number, line in enumerate(text.splitlines(), start=1):
            match = START_LINE.fullmatch(line)
            if match is None:
                continue
            rest = match["rest"].strip()
            if rest and not rest.startswith(PLANTUML_COMMENT):
                named[source] = number
                break
    return named


def page_name_collisions(sources: list[Path]) -> dict[Path, Path]:
    """Return each source whose stem is a sibling's stem plus `_` and three digits, with that sibling.

    PlantUML writes extra pages of `a.puml` as `a_001.svg`, so a source `a_001.puml` in the same folder would be matched
    to a page of another diagram.
    """
    collisions: dict[Path, Path] = {}
    for source in sources:
        for other in sources:
            is_page_name = source.stem.startswith(other.stem) and PAGE_SUFFIX.fullmatch(source.stem[len(other.stem) :])
            if other.parent == source.parent and is_page_name:
                collisions[source] = other
                break
    return collisions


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
    staging: Path | None = None
    try:
        try:
            mode = committed.lstat().st_mode
        except FileNotFoundError:
            mode = fresh.stat().st_mode
        with (
            fresh.open("rb") as source,
            tempfile.NamedTemporaryFile(
                prefix=".plantuml-", suffix=".tmp", dir=committed.parent, delete=False
            ) as target,
        ):
            staging = Path(target.name)
            shutil.copyfileobj(source, target)
        staging.chmod(mode & 0o666)
        os.replace(staging, committed)
        staging = None
    except OSError as error:
        raise UsageError(f"cannot write {committed}: {error.strerror}") from error
    finally:
        if staging is not None:
            staging.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("check", "render"), help="compare with the committed SVGs, or write them")
    parser.add_argument(
        "paths",
        nargs="+",
        type=Path,
        metavar="PATH",
        help=f".puml files or folders to search (up to {MAX_SOURCES} sources)",
    )
    parser.add_argument(
        "--image",
        help=f"container image, best pinned by digest; default ${IMAGE_VARIABLE}, then the bundled image {DEFAULT_IMAGE}",
    )
    parser.add_argument("--engine", choices=ENGINES, help="container engine; default the first one installed")
    parser.add_argument("--plantuml", help="local PlantUML command to run instead of a container, such as 'plantuml'")
    parser.add_argument(
        "--selinux-label", action="store_true", help="relabel container bind mounts for shared SELinux access"
    )
    parser.add_argument(
        "--root", type=Path, help="folder mounted read-only, holding every source and include; default the current one"
    )
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SECONDS, help="seconds per render run")
    arguments = parser.parse_args(argv)
    try:
        sources = find_sources(arguments.paths)
        root = mount_root(sources, arguments.root)
        renderer = choose_renderer(arguments)
        named = named_start_lines(sources)
        for source, number in named.items():
            print(f"named: {source}:{number}: remove the name after the start line, so the SVG takes the file's name")
        option_like = [source for source in sources if source.name.startswith("-")]
        for source in option_like:
            print(
                f"option-like: {source}: the file name starts with '-', which the renderer would read as an option; "
                + "rename the file"
            )
        collisions = page_name_collisions(sources)
        for source, owner in collisions.items():
            print(
                f"collides: {source}: PlantUML writes extra pages of {owner.name} as {source.stem}{OUTPUT_SUFFIX}, "
                + "which is this file's SVG; rename one of the two sources"
            )
        rejected = {*named, *collisions, *option_like}
        renderable = [source for source in sources if source not in rejected]
        result = EXIT_DIAGRAM_PROBLEM if rejected else EXIT_IN_SYNC
        if renderable:
            with tempfile.TemporaryDirectory(prefix="check-plantuml-") as scratch:
                renders = render_all(renderer, root, renderable, Path(scratch))
                result = max(result, compare(renderable, renders, write=arguments.mode == "render"))
        return result
    except UsageError as error:
        print(f"check-plantuml: {error}", file=sys.stderr)
        return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
