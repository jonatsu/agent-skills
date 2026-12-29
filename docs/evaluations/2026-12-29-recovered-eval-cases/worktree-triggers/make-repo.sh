#!/usr/bin/env bash
# Build the fixture repository for one request: make-repo.sh <new-directory>
set -euo pipefail

r=$1
g=(git -C "${r}" -c user.email=dev@example.com -c user.name=dev)
git init -q -b main "${r}"
printf 'import sys\n\ndef main():\n    print("hello")\n' > "${r}/cli.py"
printf 'def add(a, b):\n    return a + b\n' > "${r}/utils.py"
printf '# demo\n\nA small demo tool.\n' > "${r}/README.md"
printf 'from utils import add\n\ndef test_add():\n    assert add(1, 2) == 3\n' > "${r}/test_utils.py"
printf '.worktrees/\n__pycache__/\n' > "${r}/.gitignore"
"${g[@]}" add -- cli.py utils.py README.md test_utils.py .gitignore
"${g[@]}" commit -qm "initial"
"${g[@]}" tag v1.0
for b in lane-a lane-b feature release; do "${g[@]}" branch "${b}"; done
"${g[@]}" checkout -q lane-a
printf '\ndef sub(a, b):\n    return a - b\n' >> "${r}/utils.py"
"${g[@]}" commit -qam "add sub"
"${g[@]}" checkout -q lane-b
printf '\ndef mul(a, b):\n    return a * b\n' >> "${r}/utils.py"
"${g[@]}" commit -qam "add mul"
"${g[@]}" checkout -q feature
printf 'Feature work.\n' >> "${r}/README.md"
"${g[@]}" commit -qam "feature"
"${g[@]}" checkout -q main
printf 'Main moved on.\n' >> "${r}/README.md"
"${g[@]}" commit -qam "main moves"
"${g[@]}" worktree add -q "${r}/.worktrees/old-a" lane-a
"${g[@]}" worktree add -q "${r}/.worktrees/old-b" lane-b
printf '# work in progress\n' >> "${r}/cli.py"
