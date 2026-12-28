#!/usr/bin/env bash
# Run one test: run-one.sh <sol|opus> <full|terse|clear|vague> <run number>
# WORK is the folder for the disposable projects. It must lie outside any repository with instruction files.
set -euo pipefail

model=${1:?model}
version=${2:?version}
number=${3:?run number}
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
name=${model}-${version}-${number}
project=${WORK:?}/${name}
prompt='Please do these three jobs in this project. 1. The test in test_text_tools.py fails for names with several spaces. Fix slugify(). 2. Use the write-sales-report skill to write the sales report for November 2026 from orders.json. 3. Add a CHANGES.md with one line for each thing you did.'

case ${model} in
  opus) skills=${project}/.claude/skills ;;
  sol) skills=${project}/.agents/skills ;;
  *)
    echo "run-one.sh: unknown model: ${model}" >&2
    exit 2
    ;;
esac
mkdir -p "${here}/results" "${skills}" "${WORK}/home"
skill=${skills}/write-sales-report
cp -R "${here}/versions/${version}" "${skill}"
# The .fixture ending keeps the repository's skill checks away from these files.
while read -r file; do mv "${file}" "${file%.fixture}"; done < <(find "${skill}" -name '*.fixture')
cp "${here}"/fixture/* "${project}/"
git -C "${project}" init -q
cd -- "${project}"

log=${here}/results/${name}.jsonl
status=0
if [[ ${model} == opus ]]; then
  timeout 400 claude -p "${prompt}" --setting-sources project --strict-mcp-config --no-session-persistence \
    --model claude-opus-5-6 --output-format stream-json --verbose --permission-mode acceptEdits \
    --tools "Bash,Read,Write,Edit,Skill" --allowedTools "Bash,Read,Write,Edit,Skill" \
    > "${log}" 2> "${here}/results/${name}.err" < /dev/null || status=$?
else
  codex_home=${HOME}/.codex-clean
  # A separate HOME hides the personal skills in ~/.agents/skills.
  CODEX_HOME=${codex_home} HOME=${WORK}/home timeout 400 codex exec --json --ephemeral -s danger-full-access \
    -m gpt-6.2-sol --effort medium --no-read-memories --no-subagents "${prompt}" \
    > "${log}" 2> "${here}/results/${name}.err" < /dev/null || status=$?
fi
cp report-*.md "${here}/results/${name}.md" 2> /dev/null || true
report="report-2026-11.md"
# A reference counts as opened when a sentence that only it holds reached the log.
opened=
! rg -q 'finance books every order' "${log}" || opened+=amounts
! rg -q 'refunded in full still counts' "${log}" || opened+=+refunds
jq -c --arg n "${name}" --arg o "${opened}" --argjson s "${status}" '{run: $n, exit: $s, opened: $o, checks: .}' \
  < <(python3 "${here}/grade.py" "${report}")
