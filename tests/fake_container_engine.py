#!/usr/bin/env python3
"""A stand-in `podman` or `docker`, so the plantuml-diagrams script's container path runs without a container engine.

A test installs it as an executable named `podman` or `docker` that calls `fake_container_engine.py <name> ARGS...`.
Every call appends one JSON line, `{"engine": NAME, "argv": ARGS}`, to the file named by `FAKE_ENGINE_LOG`.

- `info` prints the security options a Docker daemon reports, with `rootless` among them when `FAKE_DOCKER_ROOTLESS` is
  set.
- `run` reads the `--volume` and `--workdir` options the way an engine would, maps the container paths to the host
  folders they mount, and runs the fake PlantUML from `fake_plantuml.py` there, so the SVGs land in the mounted output
  folder. The image name is ignored.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import fake_plantuml

OPTIONS_WITH_VALUE = ("--user", "--volume", "--workdir")
SECURITY_OPTIONS = "name=seccomp,profile=builtin"
ROOTLESS_OPTION = "name=rootless"


def record(engine: str, argv: list[str]) -> None:
    with open(os.environ["FAKE_ENGINE_LOG"], "a", encoding="utf-8") as log:
        _ = log.write(json.dumps({"engine": engine, "argv": argv}) + "\n")


def run(argv: list[str]) -> int:
    """Run the fake PlantUML for a `run` command line, translating container paths to the host folders mounted there."""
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
    plantuml_arguments = argv[index + 1 :]  # argv[index] is the image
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


def main(argv: list[str]) -> int:
    engine, command, *rest = argv
    record(engine, [command, *rest])
    if command == "info":
        print(f"[{SECURITY_OPTIONS} {ROOTLESS_OPTION}]" if os.environ.get("FAKE_DOCKER_ROOTLESS") else SECURITY_OPTIONS)
        return 0
    if command == "run":
        return run(rest)
    print(f"fake_container_engine: unsupported command {command}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
