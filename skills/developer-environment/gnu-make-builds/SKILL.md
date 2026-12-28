---
name: gnu-make-builds
description: Write, review, and debug GNU Make makefiles that work on the Make version installed where they run. Use when writing or changing a Makefile, when a GNU Make build rebuilds too much or too little, fails only under `make -j`, or leaves broken output after an interrupted run, and when reviewing a Makefile. Kernel, U-Boot, and Buildroot build variables belong to linux-kernel-development, u-boot-development, and buildroot-development.
license: MIT
compatibility: Requires GNU Make.
metadata:
  author: Joonas Onatsu
---

# GNU Make Builds

Write a makefile for the GNU Make that will run it.

## 1. Check the Version First

Run `make --version` on every machine the build must support, or read it from the project's CI images. Where
`make --version` fails, `make` is BSD Make; GNU Make is usually installed as `gmake`. Use a feature
only when every one of those machines has its minimum version, from [references/versions.md](references/versions.md).
Otherwise use the fallback listed there, or state the minimum version in the README and stop early with a clear error:

```make
ifeq ($(filter grouped-target,$(.FEATURES)),)
$(error This build needs GNU Make 4.3 or later)
endif
```

Recipes run the platform's own tools, and BSD versions of `install`, `sed`, and `cp` lack GNU options such as
`install -D`, `sed -i` without a suffix, and `cp --parents`. Write the portable form, or check for the GNU tool.

## 2. Make Interrupted and Parallel Builds Safe

- Put `.DELETE_ON_ERROR:` in every makefile. Without it, a recipe that fails or is interrupted after it started
  writing leaves a target newer than its prerequisites, and the next run treats the half-written file as up to date.
  List a file that must survive a failure, such as a test report, under `.PRECIOUS:`.
- Write a generated file to a temporary name and move it into place, `cmd > $@.tmp && mv -f $@.tmp $@`, so a reader
  running in parallel never sees part of it.
- Declare every file a recipe reads as a prerequisite, generated headers included. Under `-j`, Make starts anything
  that no prerequisite orders, and the order of names in a prerequisite list is not a build order.

## 3. Find What the Build Hides

- **Missing prerequisites.** On 4.4 and later, run clean builds with `make --shuffle -j8` a few times, with an explicit
  job count. A build that fails only under some orders has a missing prerequisite or another order-sensitive race.
  Before 4.4, repeat clean `-j8` builds instead.
- **Why something rebuilds.** `make --trace` (4.0 and later) prints each recipe it runs, where the rule is defined, and
  the prerequisites that made it run. Before 4.0, use `make --debug=b`.
- **What Make actually sees.** `make -p -n` prints every variable and rule after parsing. `$(info ...)` (3.81 and
  later) prints a value at parse time.
- **Dry runs that are not dry.** `make -n` still runs lines containing `$(MAKE)` or starting with `+`, remakes any
  out-of-date included makefile, and runs every `$(shell ...)` it expands. It does not run `$(MAKE)` hidden inside
  another variable. Inspect a disposable copy where a write would do harm.

Verify a fix the way it would fail: a second `make` does nothing, touching one header rebuilds only its dependents, and
repeated clean `-j` builds pass.

## 4. Hand Off Vendor Build Systems

Make's own behaviour is this skill's: `-C`, `-j`, `MAKEFLAGS`, command-line overrides, and recursion through `$(MAKE)`.
Kernel kbuild variables such as `ARCH`, `CROSS_COMPILE`, `O=`, and `M=` belong to `linux-kernel-development`. U-Boot
defconfig flows belong to `u-boot-development`, and Buildroot package `.mk` macros to `buildroot-development`.
