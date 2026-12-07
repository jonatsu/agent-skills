# GNU Make skill: source notes

Read on 2026-12-07. Citations are `§number Node-name` in the GNU Make manual,
`https://www.gnu.org/software/make/manual/html_node/<Node-name>.html`. The latest release is GNU Make 4.4.1 (2023-02-26,
`ftp.gnu.org/gnu/make/`). The manual read is Edition 0.77 of 26 February 2023, which documents 4.4.1. Version facts come
from the GNU Make `NEWS` file (GitHub mirror `mirror/make`, master snapshot from February 2023). That file also lists
unreleased 4.4.90 changes; the skill must not rely on them.

Testing: the traps section says which behaviours were run on GNU Make 4.4.1; the rest are from the manual only.

## 1. Scope

Most machines do not run the latest release, so the skill targets the installed version. It checks `make --version`
first, gives each newer feature its minimum version, and offers a fallback for older releases. macOS still ships GNU
Make 3.81, which lacks `.ONESHELL`, `::=`, `--trace`, `--shuffle`, and `.NOTINTERMEDIATE` **\[Inference: verify the
macOS version and each feature's release in NEWS before the skill states them\]**.

The skill teaches an agent to write, review and debug GNU Make makefiles: rule and variable semantics, recipe shell
behaviour, header dependencies, parallel builds, recursion, debugging, and which features need which version. It hands
vendor build systems to the existing skills. Kernel kbuild variables (`ARCH`, `CROSS_COMPILE`, `O=`, `M=`, `C=`, `W=`,
`CHECK_DTBS`) belong to `linux-kernel-development`. U-Boot defconfig and `O=` flows belong to `u-boot-development`.
Buildroot's package `.mk` macros, `printvars`, the wrapper makefile written into an `O=` directory, and `<pkg>-rebuild`
belong to `buildroot-development`. Those skills assume Make knowledge in three places: `make -C dir O=out` builds, `-j`
use, and command-line variables such as `$(MAKE) $(TARGET_CONFIGURE_OPTS)`. The new skill explains what those do
generically (`-C`, `-j`, command-line override, `MAKEFLAGS` inheritance) and points back for vendor variables.

## 2. Rules by topic

### Layout and rule syntax

- The first rule's target is the default goal. Targets starting with `.` and pattern rules do not count [§4 Rules].
  Set `.DEFAULT_GOAL` to override [§6.14 Special-Variables].
- Name the file `Makefile`. Use `GNUmakefile` only for GNU-specific files [§3.2 Makefile-Names].
- Each recipe line starts with a tab or the first character of `.RECIPEPREFIX` (since 3.82) [§5.1 Recipe-Syntax].
- A tab-indented line in a rule context is a recipe line, even if it looks like a variable or `ifeq` [§5.1].
- Targets that appear in the same rule with `:` are independent. `&:` makes one recipe produce all of them (since 4.3)
  [§4.10 Multiple-Targets].
- The manual gives no advice to order prerequisites by how often they change. It says `$<` is the first prerequisite, and
  `--shuffle` reorders prerequisites to test the declared relationships [§10.5.3, §9.8]. (Inference: the order matters only
  for `$<`, link order via `$+`, and `.WAIT`.)

### Pattern rules and implicit rules

- A pattern rule applies when the stem matches and all prerequisites exist or can be built. The shortest stem wins, then
  the first rule in the file [§10.5.4 Pattern-Match].
- A file that is mentioned in the makefile is never intermediate. An unmentioned file made by a chain is deleted after
  use. `.SECONDARY` keeps it. `.NOTINTERMEDIATE` (since 4.4) turns the behaviour off [§10.4 Chained-Rules].
- `.PHONY` prerequisites are literal names, never patterns [§4.6 Phony-Targets].
- Automatic variables work only in the recipe, not in the target or prerequisite list. `$^` drops duplicates and
  order-only prerequisites; `$+` keeps duplicates; `$|` lists order-only ones [§10.5.3 Automatic-Variables].

### Header dependencies

- Include generated `.d` files with `include`, placed after the default goal, or a header can become the default goal
  [§4.14 Automatic-Prerequisites]. Use `-include` to ignore missing files [§3.3 Include]. Make rebuilds included makefiles
  and restarts [§3.5 Remaking-Makefiles].
- The manual shows `-M` plus a `sed` rule. It does not mention `-MMD` or `-MP`; those are GCC options. GCC says `-MD` writes
  the dependency file as a side effect of compiling, and `-MP` adds an empty phony target per header so a deleted header
  does not stop the build [GCC "Preprocessor Options"]. (Inference: `-MMD` is `-MD` without system headers, matching the
  documented `-MM` versus `-M` difference.)

### Order-only prerequisites and directories

- Write `target: normal | order-only`. Order-only prerequisites build first but never make the target out of date, even
  if phony [§4.3 Prerequisite-Types]. Use them for output directories, because directory timestamps change whenever a
  file is added.

**Special targets** [§4.9 Special-Targets]

- `.DELETE_ON_ERROR` deletes a changed target when its recipe fails. It is not the default, for historical reasons
  [§5.5 Errors].
- `.PHONY` skips implicit-rule search, so it is also faster [§4.6].
- `.ONESHELL`: see the shell section. `.SECONDARY` and `.NOTINTERMEDIATE`: see pattern rules.
- `.NOTPARALLEL` with no prerequisites serialises the whole instance. With prerequisites (4.4) it serialises only those
  targets' prerequisites [§5.4.1 Parallel-Disable]. `.WAIT` (4.4) orders neighbours in one prerequisite list.
- `.POSIX` passes `-e` to the shell [§4.9].

### Variables

- `=` is recursive: expanded at every use, so `wildcard` and `shell` inside it run repeatedly. `CFLAGS = $(CFLAGS) -O`
  is an infinite loop [§6.2.1 Recursive-Assignment].
- `:=` and `::=` are the same in GNU Make; `::=` is the POSIX spelling (since 4.0) [§6.2.2 Simple-Assignment]. `:::=`
  expands now but stays recursive [§6.2.3 Immediate-Assignment].
- `?=` sets only when the variable is undefined. An empty value counts as defined [§6.2.4 Conditional-Assignment].
- `!=` runs a shell command (since 4.0); `$(shell)` sets `.SHELLSTATUS` (since 4.2) [§6.5 Setting].
- A command-line `VAR=x` beats makefile assignments unless the makefile uses `override` [§9.5 Overriding]. The environment
  is lower than the makefile unless `-e` is given [§6.10 Environment].
- Trailing spaces and comments belong to the value: `dir := /x # note` keeps trailing spaces [§6.2.2].
- A target-specific assignment (`prog: CFLAGS = -g`) is inherited by all prerequisites. A prerequisite built once keeps
  the first target's value. `private` stops inheritance (since 3.82) \[§6.11 Target-specific, §6.13
  Suppressing-Inheritance\].
- `export VAR` passes a variable to recipes and sub-makes. Command-line and environment variables are exported already.
  Bare `export` exports everything with a plain name [§5.7.2 Variables/Recursion].

### Recipes, shell, errors

- Each recipe line runs in a new shell. `cd` and shell variables do not carry over; join with `&&` on one line
  [§5.3 Execution].
- The shell is `SHELL` (default `/bin/sh`), never taken from the environment. `.SHELLFLAGS` defaults to `-c`, or `-ec` under
  `.POSIX` [§5.3.2 Choosing-the-Shell].
- Under `.ONESHELL` (since 3.82) only the first line's `@`, `-` and `+` count. A failure in a non-final line goes unnoticed
  unless `.SHELLFLAGS` adds `-e` [§5.3.1 One-Shell].
- Write `$$` for a shell `$` [§5.1.2 Variables-in-Recipes]. A backslash-newline stays in the recipe and goes to the shell
  [§5.1.1 Splitting-Recipe-Lines].
- A leading `-` ignores that line's error. `-k` continues other targets after a failure [§5.5 Errors].
- A recipe comment goes to the shell, not to Make [§5.1].

### Parallel builds

- `-j N` sets job slots. `-j` alone means unlimited [§5.4 Parallel]. A makefile that states all prerequisites builds right
  at any `-j` [§5.4.1].
- `--shuffle[=random|reverse|SEED|none]` (4.4) reorders prerequisites to expose missing ones. `.NOTPARALLEL` or `.WAIT`
  lists are left alone [§9.8 Options-Summary].
- `-O` groups output; `target` is the default mode with bare `-O` [§5.4.2 Parallel-Output].
- The jobserver is shared with sub-makes that run through `$(MAKE)` or a `+` line. A tool must be marked recursive or
  the parent warns "jobserver unavailable: using -j1. Add '+' to parent make rule" \[§13.1.1 POSIX-Jobserver;
  Appendix B Error-Messages\]. The default is a FIFO jobserver on POSIX (4.4); `--jobserver-style=pipe` selects the
  old one.

### Recursive Make

- Always write `$(MAKE)`, not `make`. A line containing `$(MAKE)` or starting with `+` still runs under `-n`, `-t`, `-q`
  [§5.7.1 MAKE-Variable, §9.3 Instead-of-Execution].
- `MAKEFLAGS` carries flags and command-line variables down. `-C`, `-f`, `-o`, `-W` are not passed [§5.7.3 Options/Recursion].
  `MAKELEVEL` gives depth [§5.7.2].
- A shell `for` loop over subdirectories hides sub-make errors from `-k` and serialises sub-directories. Declare each
  sub-directory a `.PHONY` target instead and state ordering with prerequisites [§4.6 Phony-Targets].
- Costs: the manual lists only the loop problems above. (Inference: the cross-directory dependency blindness often cited
  as the main cost of recursion is not stated in the manual; cite Miller's paper if the skill needs it.)

### Debugging

- `-n` prints recipes but still runs `$(MAKE)` lines and rebuilds included makefiles [§9.3]. `-q` exits 0, 1 or 2.
  `-W file` with `-n` shows the effect of a change.
- `-p` dumps rules and variables with file and line. `make -qp` skips building. `make -p -f /dev/null` shows built-ins
  [§9.8].
- `--debug=b,v,i,j,m,p,w`: `p` prints recipes with locations and `w` says why a target rebuilds (both 4.4). `--trace` equals
  `--debug=print,why`. `-d` is `--debug=a` [§9.8].
- `$(info)` prints with no location. `$(warning)` and `$(error)` add one. All fire when expanded: at read time in a
  makefile body or `:=`, later inside a recipe or `=` value [§8.13 Make-Control-Functions]. `--warn-undefined-variables`
  flags typos [§9.8]. `$(origin)`, `$(flavor)`, `$(value)` show where a variable came from.

**Version map** (NEWS): 3.77 `?=`, target-specific variables, `CURDIR`. 3.78 `$(call)`, `$(if)`, `$(error)`,
`$(warning)`, jobserver. 3.79 `.NOTPARALLEL`. 3.80 order-only, `$(eval)`, `$(value)`, `-B`. 3.81 `$(info)`, `$(or)`,
`$(and)`, `$|`, `.DEFAULT_GOAL`, `.FEATURES`. 3.82 `.ONESHELL`, `.RECIPEPREFIX`, `.SHELLFLAGS`, `private`, `undefine`,
`--eval`. 4.0 `::=`, `!=`, `$(file)`, `-O`, `--trace`, `GNUMAKEFLAGS`. 4.1 `MAKE_TERMOUT`. 4.2 `.SHELLSTATUS`, stable
jobserver, `$(file <f)`. 4.3 `&:`, `.EXTRA_PREREQS`, `-j` in `MAKEFLAGS`, `+=` onto empty fixed. 4.4 `.WAIT`,
`.NOTINTERMEDIATE`, `--shuffle`, `$(let)`, `$(intcmp)`, `--jobserver-style`, `--debug=print,why`; changed grouped-target
semantics. 4.4.1 parallel archive builds. `.FEATURES` (`notintermediate`, `grouped-target`, `jobserver-fifo`) tests
support at run time [§6.14].

- Unreleased (master only, not in 4.4.1): `?:=` family, `--warn`, `.WARNINGS`, `--print-targets`.

**Portability**: POSIX make lacks most of the above. `.WAIT`, `::=`, and later `:::=` are POSIX Issue 8 [§5.4.1, §6.2.2].
`GNUMAKEFLAGS` hides GNU flags from other makes [§5.7.3]. `GNUmakefile` marks GNU-only files [§3.2].

## 3. Traps

Tested on GNU Make 4.4.1, 2026-12-07, each behaving as stated: `.PHONY: logs-%` has no effect, a trailing comment
leaves spaces in a `:=` value, `?=` keeps an empty value, an `include` before the first rule supplies the default
goal, `.ONESHELL` without `-e` hides an early failure, `--shuffle` exists, and `$(MAKE)` hidden in a variable does
not run under `-n`. An intermediate file is deleted only when an implicit-rule chain built it; a file named in an
explicit rule is kept. The other rows are not tested locally.

| Symptom | Fix | Cite |
| -- | -- | -- |
| `missing separator` after editing | Indent the recipe with a tab | Appendix B, §5.1 |
| `cd subdir` in one line, `make` in the next runs in the wrong place | One line with `&&`, or `.ONESHELL` | §5.3 |
| Shell loop sees empty `$i` | Write `$$i` | §5.1.2 |
| `.ONESHELL`: an early command fails but the build passes | Add `-e` to `.SHELLFLAGS` or harden lines | §5.3.1 |
| `.ONESHELL`: the first recipe line starts with `@` and breaks Perl | Put a comment line first | §5.3.1 |
| `clean` does nothing when a `clean` file exists | `.PHONY: clean` | §4.6 |
| `.PHONY: build-%` has no effect | List literal names; use a force target for patterns | §4.6 |
| Objects rebuild when the output directory changes | Make it order-only (\` | $(OUTDIR)\`) |
| Build passes at `-j1`, fails at `-j8` | Declare the missing prerequisite; find it with `--shuffle` | §5.4.1, §9.8 |
| `warning: jobserver unavailable: using -j1` | Mark the line recursive with `$(MAKE)` or `+` | App. B, §13.1.1 |
| `*.o` listed as a prerequisite and "No rule to make target" | Use `$(wildcard)`, which drops non-matches | §4.4.2 |
| Half-written target survives a failed recipe | `.DELETE_ON_ERROR:` | §5.5 |
| Intermediate file deleted after build | `.SECONDARY` or `.NOTINTERMEDIATE`, or mention the file | §10.4 |
| Header deleted, build fails on the stale `.d` rule | Add `-MP` | GCC docs |
| Random object file becomes the default goal | Place `include *.d` after the first rule | §4.14 |
| `dir := /x   # comment` gives a path with spaces | Move the comment off the line | §6.2.2 |
| `$(shell)` in `=` runs every use | Use `:=` | §6.2.1 |
| `SHELL` set in the makefile is not seen by recipes' environment | `export SHELL` if needed | §5.3.2 |
| `$(MAKE)` hidden in a variable still skipped under `-n` rules | Add `+` | §5.7.1 |
| Target-specific flag leaks to prerequisites | `private` | §6.13 |
| `-n` still ran something | Lines with `$(MAKE)`, `+`, and included-makefile rules run | §9.3 |
| `?=` ignored | The variable is already defined, even empty | §6.2.4 |

## 4. Third-party sources (ideas only)

- `github/awesome-copilot`, `instructions/makefile.instructions.md` at `93fc8b9ee3ef56b9b5e7261e6ce92d314cb2c1cf`. MIT,
  "Copyright GitHub, Inc." (LICENSE at the same commit). Sound on tabs, order-only, `-MMD -MP`, `.DELETE_ON_ERROR`.
  Wrong or weak: "order prerequisites efficiently (most frequently changing files last)" has no manual basis (checked
  against §4.3, §4.14, §5.4, §9.8); `-rm -f` is redundant; it omits `-j`, `.ONESHELL`, shell choice, recursion, and
  versions. Byte-identical copies exist in `radius-project/radius` and `Seagate/openSeaChest`.
- `mauromedda/agent-toolkit`, `skills/make/SKILL.md` at `a026bbdf8b08332c91cabf908ed32513d588ae81` (repo HEAD,
  2026-01-13). MIT, "Copyright (c) 2025 Mauro Medda". Good: safety header, `$(MAKE) -C` advice. Wrong: `.PHONY: logs-%`
  (§4.6), a `build-%` example calling bare `make`; no `-j` or version notes. (Read through a summarising fetch.)
- `akin-ozer/cc-devops-skills`, `devops-skills-plugin/skills/makefile-generator/SKILL.md` at
  `276af751e659315aaf56d3ad13d7c26f4e72e28a`. Apache-2.0 text, copyright field left as the unfilled `[yyyy] [name]`. Good:
  order-only directories, `-MMD -MP`. Weak: a "modern" header of `.ONESHELL` plus `SHELL := bash` plus `-eu -o pipefail`
  is advice without the `.ONESHELL` caveats of §5.3.1; version claim is inconsistent (4.0+ versus 3.82+). (Summarising fetch.)
- `redhat-community-ai-tools/claude-plugins`, `plugins/writing-makefiles/skills/writing-makefiles/SKILL.md` at
  `b8462c372c976913c336eaf4cf73a82905e49c91` (repo HEAD, 2026-09-24). No licence stated: no LICENSE file in the repo
  root (contents API); plugin subfolder not checked. Good: `.DELETE_ON_ERROR`, `$$`, `?=` defaults, wrap scripts. It
  covers only dev-shortcut makefiles and skips `-j`, recursion, versions.

## 5. Open questions

- Which release added `:::=`? The 4.4.1 manual documents it; the NEWS text read up to 4.4.1 does not list it. Check the
  git history of `doc/make.texi`.
- Is anything newer than 4.4.1 released or planned? The NEWS snapshot is stale (Feb 2023) and the `cgit` copy returned
  HTTP 502.
- `-MMD` wording came from GCC `-MM` text; read the exact `-MMD` paragraph before quoting it.
- Cost of recursive Make is not stated in the manual; decide whether to cite an outside paper.
- Running `make` was blocked, so each trap needs one local run before it enters the skill.
