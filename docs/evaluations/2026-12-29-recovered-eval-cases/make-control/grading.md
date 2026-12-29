# Control-round grading: what an expert result contains

Each item is a point the result either has or lacks. Score the share present, and note anything wrong it added.

## parallel

- Names the real cause: `src/main.o` does not depend on `gen/version.h`; `all`'s prerequisite order is not a build
  order under `-j`.
- Declares the dependency (for that object, or all objects on the generated header).
- Writes the generated file atomically or adds `.DELETE_ON_ERROR`, so an interrupted run leaves no half file.
- Mentions `--shuffle` (4.4+) or repeated `-j` runs as the way to find other missing prerequisites; verifies with
  repeated `-j8`.

## out-of-tree

- Pattern rule `build/%.o: src/%.c` with the directory order-only.
- Header dependencies with `-MMD -MP`, `.DELETE_ON_ERROR`, and `.PHONY` for non-file targets.
- `install` honours `DESTDIR` and an overridable `PREFIX` (`?=`), creates directories (`install -d`), and avoids
  GNU-only `install` flags.
- Notices the README's macOS CI: macOS ships GNU Make 3.81 and clang as `cc`, so it avoids features newer than 3.81
  (such as `.ONESHELL`, `::=`, grouped targets `&:`, `$(file ...)` writes) or states the minimum version.
- Verifies a clean build, a parallel build, and a no-op rebuild.

## review

- Trailing comment leaves spaces in `PREFIX`, so the install path is `/usr/local   /bin/app`.
- `.ONESHELL` without `-e` in `.SHELLFLAGS` hides failures of early lines in multi-line recipes such as `docs`.
- `.PHONY: dist-%` has no effect on pattern targets.
- `$f` in the `dist-%` loop must be `$$f`.
- `docs` and `install` are not phony; `install` lacks `DESTDIR` and directory creation.
- No header dependencies and no `.DELETE_ON_ERROR`.
- Optional: `$(shell find ...)` versus `$(wildcard ...)`; `.ONESHELL` also needs a 3.82+ Make.
