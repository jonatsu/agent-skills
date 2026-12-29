#!/usr/bin/env bash
# up|down: the internal network, the stand-in model, and the proxy that joins that network to the outside.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
py=docker.io/library/python:3.14-slim
case $1 in
  up)
    podman network create --internal runner-test-int > /dev/null
    podman network create runner-test-ext > /dev/null
    podman run -d --name runner-test-model --network runner-test-ext -v "${here}:/s:ro" -e HOST_HOME="${HOME}" "${py}" python -I -u /s/stand_in.py 0.0.0.0 8000 > /dev/null
    podman run -d --name runner-test-proxy --network runner-test-ext,runner-test-int -v "${here}:/s:ro" \
      -e ALLOW="runner-test-model:8000,example.com:443" -e UPSTREAM="${UPSTREAM:-http://runner-test-model:8000}" -e SECRET=dummy-real-secret \
      "${py}" python -I -u /s/proxy.py > /dev/null
    ;;
  down)
    podman rm -f -t 1 runner-test-model runner-test-proxy > /dev/null
    podman network rm runner-test-int runner-test-ext > /dev/null
    ;;
  *)
    echo "usage: podman-net.sh up|down" >&2
    exit 2
    ;;
esac
