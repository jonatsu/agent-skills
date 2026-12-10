#!/usr/bin/env bash
# Print the raw material for one release range: the range, commits, merge subjects, commits that mention breaking
# changes, changed files, diffstat, and contributor counts.
#
# Usage:
#   collect-release-material.sh [--repo <path>] [--from <ref>] [--to <ref>]
#
#   --repo  repository path (default: current directory)
#   --from  range start, excluded (default: the latest tag before --to, or the start of history if none)
#   --to    range end, included (default: HEAD)
#
# Read-only: the script only runs git commands that read.
# Exit codes: 0 ok, 2 git missing or not a git repository, 64 invalid input.
# Requires bash 3.2 or later and git 2.21 or later (`git log --format=%cs`).

set -euo pipefail

usage_error() {
  echo "$1" >&2
  exit 64
}

repo="."
from=""
to="HEAD"

while [[ $# -gt 0 ]]; do
  case "${1}" in
    --repo | --from | --to)
      [[ $# -ge 2 ]] || usage_error "${1} needs a value"
      if [[ "${1}" == "--repo" ]]; then
        repo="${2}"
      elif [[ "${1}" == "--from" ]]; then
        from="${2}"
      else
        to="${2}"
      fi
      shift 2
      ;;
    -h | --help)
      sed -n '2,15p' "${0}"
      exit 0
      ;;
    *) usage_error "unknown argument: ${1}" ;;
  esac
done

# A ref that starts with a dash would reach git as an option.
for ref in "${from}" "${to}"; do
  if [[ "${ref}" == -* ]]; then
    usage_error "a ref must not start with a dash: ${ref}"
  fi
done

command -v git > /dev/null 2>&1 || {
  echo "git not found" >&2
  exit 2
}
cd -- "${repo}" 2> /dev/null || usage_error "cannot enter repository path: ${repo}"
git rev-parse --git-dir > /dev/null 2>&1 || {
  echo "not a git repository: ${repo}" >&2
  exit 2
}

export GIT_PAGER=cat

git rev-parse --verify --quiet "${to}^{commit}" > /dev/null || usage_error "unknown ref: ${to}"
if [[ -n "${from}" ]]; then
  git rev-parse --verify --quiet "${from}^{commit}" > /dev/null || usage_error "unknown ref: ${from}"
else
  # No explicit start: use the latest tag before the end of the range. Starting from the parent keeps a tagged
  # --to from describing itself. With no tag, the range is the whole history up to --to.
  from="$(git describe --tags --abbrev=0 "${to}^" 2> /dev/null || true)"
fi

if [[ -n "${from}" ]]; then
  range="${from}..${to}"
  base="${from}"
  from_label="${from} ($(git log -1 --format=%cs "${from}" --))"
else
  range="${to}"
  base="$(git hash-object -t tree /dev/null)"
  from_label="start of history"
fi

echo "=== RANGE ==="
echo "${range}"
echo "from: ${from_label}"
echo "to:   ${to} ($(git log -1 --format=%cs "${to}" --))"
echo "commits: $(git rev-list --count "${range}" --)"

echo
echo "=== COMMITS (oldest first) ==="
git log --reverse --no-merges --format='%h %s' "${range}" --

echo
echo "=== MERGE SUBJECTS (pull requests) ==="
git log --merges --format='%h %s' "${range}" --

echo
echo "=== COMMITS MENTIONING BREAKING CHANGES ==="
# Matches the message, subject and body, and a Conventional Commits "!" marker.
breaking="$(git log --regexp-ignore-case --extended-regexp \
  --grep='breaking|deprecat|remove[d]? support|no longer' \
  --grep='^[a-z]+(\([^)]*\))?!:' \
  --format='%h %s' "${range}" --)"
if [[ -n "${breaking}" ]]; then
  echo "${breaking}"
else
  echo "(none found; still verify against the diff)"
fi

echo
echo "=== CHANGED FILES ==="
git diff --name-status "${base}" "${to}" --

echo
echo "=== DIFFSTAT ==="
git diff --stat "${base}" "${to}" --

echo
echo "=== CONTRIBUTORS ==="
git shortlog -sn "${range}" --

echo
echo "NOTE: this is raw material, not a changelog. Reduce to the net diff, drop"
echo "changes with no consumer surface, and verify every entry against the diff."
