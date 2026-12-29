#!/usr/bin/env bash
# SIGKILL a launcher mid-run, then look again after the tool call has ended: killwait.sh podman|msb LIMIT_SECONDS
# Source env-<tool>.sh first. WORK names a folder outside any repository that holds podman/ and msb/.
here=$(cd -- "$(dirname -- "$0")" && pwd)
msg='{"type":"user","message":{"role":"user","content":"HOLD"}}'
cd -- "${WORK:?}/${1:?}" || exit
export RT_NAME="runner-test-w$2" RT_LIMIT=$2
fifo=$(mktemp -u ../kill-fifo.XXXXXX)
mkfifo "${fifo}"
"${here}/in-$1.sh" -p --input-format stream-json --output-format stream-json --verbose --tools Bash --allowedTools Bash < "${fifo}" > /dev/null 2>&1 &
pid=$!
exec 3> "${fifo}"
echo "${msg}" >&3
sleep 6
kill -KILL "${pid}"
exec 3>&-
sleep 45
if [[ $1 == podman ]]; then
  echo "$1 limit=$2, 45s after KILL: [$(podman ps -a --filter "name=${RT_NAME}" --format '{{.Names}} {{.Status}}')]"
else echo "$1 limit=$2, 45s after KILL: [$(msb ls | grep "${RT_NAME}")]"; fi
pgrep -af "${RT_NAME}" | cut -c1-90
rm -f "${fifo}"
