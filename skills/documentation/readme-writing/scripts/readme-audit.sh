#!/usr/bin/env bash
# Print mechanical facts about a README: where it lives, its size, headings, the first code block, badges, images, raw
# HTML, broken relative links, leftover placeholders, and a hand-written table of contents. The script reports facts
# and leaves every judgement to the caller.
#
# Usage:
#   readme-audit.sh [path]
#
#   path  a README file, or a directory to search for README.md in .github/, the root, and docs/, then for
#         README.txt or README at the root (default: .)
#
# Read-only: the script reads files and writes only to standard output.
# Exit codes: 0 ok, 1 no README found, 64 invalid usage.
# Requires bash 3.2 or later and the POSIX tools grep, sed, awk, wc, sort, uniq, tr, head, cut, dirname.
#
# No `set -e`: grep exits 1 when it counts nothing, and a count of zero is a result, not a failure.

set -uo pipefail

usage_error() {
  echo "$1" >&2
  exit 64
}

case "${1:-}" in
  -h | --help)
    sed -n '2,13p' "${0}"
    exit 0
    ;;
  *) ;;
esac
[[ $# -le 1 ]] || usage_error "expected at most one path"
target="${1:-.}"
[[ "${target}" != -* ]] || usage_error "a path must not start with a dash: ${target}"

if [[ -d "${target}" ]]; then
  root="${target}"
  file=""
  for candidate in "${root}/.github/README.md" "${root}/README.md" "${root}/docs/README.md"; do
    [[ -f "${candidate}" ]] || continue
    if [[ -z "${file}" ]]; then
      file="${candidate}"
    else
      echo "SHADOWED: ${candidate} is never rendered while ${file} exists"
    fi
  done
  if [[ -z "${file}" ]]; then
    # A folder outside a code repository often keeps a plain-text README at its top.
    for candidate in "${root}/README.txt" "${root}/README"; do
      if [[ -f "${candidate}" ]]; then
        file="${candidate}"
        break
      fi
    done
  fi
  if [[ -z "${file}" ]]; then
    echo "NO README FOUND under ${root} (.github/, root, docs/, or README.txt or README at the root)"
    exit 1
  fi
elif [[ -f "${target}" ]]; then
  file="${target}"
  root="$(dirname "${file}")"
else
  echo "NOT A FILE: ${target}"
  exit 1
fi
base="$(dirname "${file}")"

echo "FILE: ${file}"

bytes=$(wc -c < "${file}" | tr -d ' ')
lines=$(wc -l < "${file}" | tr -d ' ')
words=$(wc -w < "${file}" | tr -d ' ')
echo "SIZE: ${bytes} bytes / ${lines} lines / ${words} words"
[[ "${bytes}" -gt 512000 ]] && echo "WARNING: over 500 KiB, so GitHub truncates the rendered view"

# Prose is the file without fenced code blocks, so headings and links inside examples do not count. Each prose line
# keeps its line number in the file as a "number:" prefix.
numbered=$(awk '/^[[:space:]]*(```|~~~)/ { fenced = !fenced; next } !fenced { print NR ":" $0 }' "${file}")
prose=$(printf '%s\n' "${numbered}" | sed -E 's/^[0-9]+://')

echo
echo "HEADINGS (line:text):"
headings=$(printf '%s\n' "${numbered}" | grep -E '^[0-9]+:#{1,6} ' | sed 's/^/  /')
if [[ -n "${headings}" ]]; then printf '%s\n' "${headings}"; else echo "  (none)"; fi
section_count=$(printf '%s\n' "${numbered}" | grep -cE '^[0-9]+:#{2,6} ')
echo "SECTION COUNT (h2-h6): ${section_count}"

echo
first_fence=$(grep -nE '^[[:space:]]*(```|~~~)' "${file}" | head -1 | cut -d: -f1)
if [[ -n "${first_fence}" ]]; then
  before=$(head -n "$((first_fence - 1))" "${file}" | wc -w | tr -d ' ')
  echo "FIRST CODE BLOCK: line ${first_fence}, after ${before} words"
else
  echo "FIRST CODE BLOCK: none, so the reader gets no copyable command"
fi

echo
badge_pattern='\[!\[[^]]*\]\([^)]*\)\]\([^)]*\)|!\[[^]]*\]\([^)]*(shields\.io|badge|badgen|codecov|coveralls|circleci|travis-ci|appveyor)[^)]*\)'
badges=$(head -40 "${file}" | grep -oE "${badge_pattern}" | wc -l | tr -d ' ')
echo "BADGES IN FIRST 40 LINES: ${badges}"

empty_alt=$(printf '%s\n' "${prose}" | grep -cE '!\[[[:space:]]*\]\(')
html_no_alt=$(printf '%s\n' "${prose}" | grep -oE '<img[^>]*>' | grep -vc 'alt=')
echo "IMAGES WITHOUT ALT TEXT: $((empty_alt + html_no_alt))"

relative_images=$(printf '%s\n' "${prose}" | grep -oE '!\[[^]]*\]\([^)]+\)' | sed -E 's/^!\[[^]]*\]\(//; s/\)$//' | grep -cvE '^(https?:|data:)')
echo "RELATIVE IMAGE LINKS: ${relative_images}   [a registry page may not resolve them]"

# POSIX ERE has no word-boundary token, so the match takes one trailing non-word character, or the line end, to keep
# "<divider>" from counting as "<div". The character is stripped again before the tags are counted.
html_tags=$(printf '%s\n' "${prose}" \
  | grep -oE '<(picture|source|details|summary|img|div|table|br|h[1-6])([^[:alnum:]_]|$)' \
  | sed -E 's/[^[:alnum:]_]$//' \
  | sort | uniq -c | tr '\n' ' ')
echo "RAW HTML TAGS: ${html_tags:-none}   [registries and terminal readers may strip these]"

alerts=$(printf '%s\n' "${prose}" | grep -cE '^>[[:space:]]*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]')
echo "GITHUB ALERTS: ${alerts}"

echo
echo "BROKEN RELATIVE LINKS (resolved from ${base}, or from ${root} when the link starts with a slash):"
broken=0
inline_links=$(printf '%s\n' "${prose}" | grep -oE '\]\([^)]+\)' | sed -E 's/^\]\(//; s/\)$//')
definition_links=$(printf '%s\n' "${prose}" | grep -oE '^[[:space:]]{0,3}\[[^]]+\]:[[:space:]]*<?[^[:space:]>]+' | sed -E 's/^.*\]:[[:space:]]*<?//')
while IFS= read -r link; do
  [[ -n "${link}" ]] || continue
  path="${link%% \"*}"
  path="${path#<}"
  path="${path%>}"
  case "${path}" in
    '#'* | [A-Za-z]*:*) continue ;;
    *) ;;
  esac
  path="${path%%#*}"
  path="${path%%\?*}"
  [[ -n "${path}" ]] || continue
  decoded=$(printf '%b' "${path//%/\\x}")
  case "${decoded}" in
    /*) resolved="${root}${decoded}" ;;
    *) resolved="${base}/${decoded}" ;;
  esac
  if [[ ! -e "${resolved}" ]]; then
    echo "  MISSING: ${link}"
    broken=$((broken + 1))
  fi
done <<< "${inline_links}"$'\n'"${definition_links}"
[[ "${broken}" -eq 0 ]] && echo "  (none)"

echo
echo "HEADING HINTS (a match suggests the content exists; read the section to judge it):"
hint() {
  if grep -qiE "^#{1,6} .*($2)" <<< "${prose}"; then
    echo "  $1: yes"
  else
    echo "  $1: MISSING"
  fi
}
hint "Why this and not the alternatives, or limits" "why|motivation|compar|alternativ|when to use|trade-?off|limitation|not for|non-goal"
hint "How to start" "install|usage|getting started|quick ?start|setup|requirement|example|build|run"
hint "Project status" "status|stability|maturity|roadmap|maintenance|support policy|known issue"
hint "Licence" "licen[cs]e"
hint "Where to go next" "document|docs|support|faq|help|resource|see also|learn more"

echo
placeholders=$(grep -nE 'TODO|FIXME|XXX|TBD|coming soon|lorem ipsum|<your |\[insert |\{\{[A-Za-z0-9_]+\}\}' "${file}" | head -10)
if [[ -n "${placeholders}" ]]; then
  echo "PLACEHOLDERS LEFT IN FILE (first 10):"
  printf '%s\n' "${placeholders}" | sed 's/^/  /'
else
  echo "PLACEHOLDERS: none"
fi

toc=$(printf '%s\n' "${numbered}" | grep -iE '^[0-9]+:#{1,6} .*(table of contents|contents)$' | head -1)
if [[ -n "${toc}" ]]; then
  echo
  echo "HAND-WRITTEN TOC at line ${toc}   [check it lists every heading; the host builds an outline on its own]"
fi

exit 0
