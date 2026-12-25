#!/usr/bin/env python3
"""A stand-in `podman` or `docker`, so the plantuml-diagrams script's container path runs without a container engine.

A test installs it as an executable named `podman` or `docker` that calls `fake_container_engine.py <name> ARGS...`.
Every call appends one JSON line, `{"engine": NAME, "argv": ARGS}`, to the file named by `FAKE_ENGINE_LOG`.

- `info` prints the security options a Docker daemon reports, with `rootless` among them when `FAKE_DOCKER_ROOTLESS` is
  set. When `FAKE_ENGINE_INFO_FAILS` is set it prints an error and exits 1 instead, as a daemon that is down does.
- `run` reads the `--volume` and `--workdir` options the way an engine would, maps the container paths to the host
  folders they mount, and runs the fake PlantUML from `fake_plantuml.py` there, so the SVGs land in the mounted output
  folder. The image name is ignored, unless `FAKE_ENGINE_ENFORCE_IMAGES` is set: then a name that `FAKE_ENGINE_IMAGES`
  does not list exits 125 with an error and writes nothing, as `--pull=never` makes a real engine do.
- `image exists NAME` (Podman) and `image inspect NAME` (Docker) succeed only when NAME is one of the images that
  `FAKE_ENGINE_IMAGES` lists, separated by spaces; any other name exits 1 the way each engine reports a missing image.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import fake_plantuml

OPTIONS_WITH_VALUE = ("--name", "--user", "--volume", "--workdir")
SECURITY_OPTIONS = "name=seccomp,profile=builtin"
ROOTLESS_OPTION = "name=rootless"
RUN_FAILED_STATUS = 125
RUN_SLEEP_SECONDS = 5


def record(engine: str, argv: list[str]) -> None:
    with open(os.environ["FAKE_ENGINE_LOG"], "a", encoding="utf-8") as log:
        _ = log.write(json.dumps({"engine": engine, "argv": argv}) + "\n")


def run(argv: list[str]) -> int:
    """Run the fake PlantUML for a `run` command line, translating container paths to the host folders mounted there."""
    if os.environ.get("FAKE_ENGINE_RUN_SLEEPS"):
        time.sleep(RUN_SLEEP_SECONDS)
    mounts: dict[str, Path] = {}
    workdir = "/"
    index = 0
    while index < len(argv) and (argv[index].startswith("--")):
        option = argv[index]
        if option in OPTIONS_WITH_VALUE:
            value = argv[index + 1]
            index += 2
            if option == "--volume":
                host, container = value.split(":")[:2]
                mounts[container] = Path(host)
            elif option == "--workdir":
                workdir = value
        else:
            index += 1
    image = argv[index]
    if os.environ.get("FAKE_ENGINE_ENFORCE_IMAGES") and image not in os.environ.get("FAKE_ENGINE_IMAGES", "").split():
        print(f"Error: {image}: image not known", file=sys.stderr)
        return RUN_FAILED_STATUS
    plantuml_arguments = argv[index + 1 :]
    host_workdir = next(
        mounts[mount] / Path(workdir).relative_to(mount) for mount in mounts if Path(workdir).is_relative_to(mount)
    )
    translated: list[str] = []
    after_output_option = False
    for argument in plantuml_arguments:
        translated.append(str(mounts[argument]) if after_output_option else argument)
        after_output_option = argument == "--output-dir"
    os.chdir(host_workdir)
    return fake_plantuml.main(translated)


def image_command(engine: str, argv: list[str]) -> int:
    """Answer Podman's `image exists NAME` and Docker's `image inspect NAME` from the images the test says are built."""
    subcommand, name = argv
    if subcommand != ("exists" if engine == "podman" else "inspect"):
        print(f"fake_container_engine: unsupported image command {subcommand}", file=sys.stderr)
        return 125
    if name in os.environ.get("FAKE_ENGINE_IMAGES", "").split():
        return 0
    if engine == "docker":
        print(f"Error: No such image: {name}", file=sys.stderr)
    return 1


def remove(argv: list[str]) -> int:
    """Answer `rm --force NAME`, failing the way an engine does when it cannot remove the container."""
    if os.environ.get("FAKE_ENGINE_RM_FAILS"):
        print(f"Error: cannot remove container {argv[-1]}", file=sys.stderr)
        return 1
    return 0


def main(argv: list[str]) -> int:
    engine, command, *rest = argv
    record(engine, [command, *rest])
    if command == "info":
        if os.environ.get("FAKE_ENGINE_INFO_FAILS"):
            print("Cannot connect to the Docker daemon", file=sys.stderr)
            return 1
        print(f"[{SECURITY_OPTIONS} {ROOTLESS_OPTION}]" if os.environ.get("FAKE_DOCKER_ROOTLESS") else SECURITY_OPTIONS)
        return 0
    if command == "run":
        return run(rest)
    if command == "rm":
        return remove(rest)
    if command == "image":
        return image_command(engine, rest)
    print(f"fake_container_engine: unsupported command {command}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
