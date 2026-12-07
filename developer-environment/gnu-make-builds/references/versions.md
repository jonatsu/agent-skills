# GNU Make Features by Version

Current known release: GNU Make 4.4.1, checked on 2026-12-07 against its `NEWS` file. Test a feature on the installed
Make with `$(.FEATURES)` where it has an entry, such as `oneshell`, `grouped-target`, or `notintermediate`, and with
`make --version` otherwise.

| Feature | Since | Before that version |
| -- | -- | -- |
| Order-only prerequisites, `target: pre \| dir` | 3.80 | Create the directory in the recipe, `@mkdir -p $(@D)` |
| `$(info)`, `.DEFAULT_GOAL`, `.FEATURES` | 3.81 | `$(warning)`; put the default goal's rule first |
| `.ONESHELL`, `.SHELLFLAGS`, `.RECIPEPREFIX`, `private`, `undefine` | 3.82 | Join lines with `&& \`; start a recipe with `set -e;` |
| `::=`, `!=`, `$(file >...)`, `--trace`, `--output-sync` | 4.0 | `:=`; `$(shell ...)`; write the file in a recipe; `--debug=b` |
| `$(file <...)`, `.SHELLSTATUS` | 4.2 | `$(shell cat <file>)` |
| Grouped targets, `a b &: src`, and `.EXTRA_PREREQS` | 4.3; from 4.4 a stale output reruns the recipe even when nothing requested it | A pattern rule naming every output, `%.tab.c %.tab.h: %.y`, runs its recipe once for all of them. It reruns only when a requested output is stale, so make every output a prerequisite of something the build requests |
| `--shuffle`, `.WAIT`, `.NOTINTERMEDIATE`, `.NOTPARALLEL` with prerequisites, `--debug=why`, FIFO jobserver | 4.4 | Repeated clean `-j` builds; explicit prerequisites; `.SECONDARY` |
