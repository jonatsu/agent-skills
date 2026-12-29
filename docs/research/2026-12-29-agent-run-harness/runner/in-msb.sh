#!/usr/bin/env bash
# Launcher: the same interface as in-podman.sh, on microsandbox 0.7.13.
#   RT_NET_ARGS="--net-default deny --net-rule ..." (default: no network)
# `msb run` passes no piped stdin to the command, so this takes three steps: create, `exec --stream`, remove.
set -euo pipefail
: "${RT_BIN:?names the host agent binary}"
name=${RT_NAME:-runner-test-$$-${RANDOM}}
args=(--name "${name}" --replace -q --pull never --max-duration "${RT_LIMIT:-1800}s" -m "${RT_MEM:-2G}" -c 2
  -u "$(id -u):$(id -g)" --mount-dir "${PWD}:${PWD}:host-perms=mirror" -w "${PWD}" -v "${RT_BIN}:/opt/agent:ro" -e HOME=/var/tmp)
for v in ${RT_ENV:-}; do args+=(-e "${v}=${!v}"); done
read -ra net <<< "${RT_NET_ARGS:---no-net}"
read -ra extra <<< "${RT_EXTRA:-}"
cleanup() { msb rm -f -q "${name}" > /dev/null 2>&1 || true; }
trap cleanup EXIT
trap 'exit 143' TERM INT
msb create "${args[@]}" "${net[@]}" "${extra[@]}" debian:trixie-slim < /dev/null >&2
msb exec --stream "${name}" -- "${RT_EXEC:-/opt/agent}" "$@" <&0 &
wait $!
