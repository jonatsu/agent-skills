#!/usr/bin/env bash
# Launcher: run the given agent binary in Podman with the current directory as the only host folder.
# Takes the agent's arguments, so it can stand where promptfoo expects the binary.
#   RT_BIN=host binary (required)  RT_NAME=container name  RT_LIMIT=seconds
#   RT_ENV="NAME ..." variables to pass in  RT_NET=network (default: none)
set -euo pipefail
: "${RT_BIN:?names the host agent binary}"
name=${RT_NAME:-runner-test-$$-${RANDOM}}
args=(--rm -i --name "${name}" --timeout "${RT_LIMIT:-1800}" --init
  --userns keep-id --cap-drop all --security-opt no-new-privileges --read-only --tmpfs /tmp
  --network "${RT_NET:-none}" -v "${PWD}:${PWD}" -w "${PWD}" -v "${RT_BIN}:/opt/agent:ro" --tmpfs /home/agent:mode=1777 -e HOME=/home/agent)
for v in ${RT_ENV:-}; do args+=(-e "${v}"); done
exec podman run "${args[@]}" docker.io/library/debian:trixie-slim "${RT_EXEC:-/opt/agent}" "$@"
