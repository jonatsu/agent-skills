# A64 instruction quick reference

Use this reference to resolve what a mnemonic computes, which operand size it uses, and which compiler idiom a short\
sequence forms. Facts come from the Arm Architecture Reference Manual for A-profile, DDI 0487 issue M.d.

## Contents

- Registers and operand sizes
- Addressing modes
- PC-relative addresses and constants
- Conditions and flags
- Branches and returns
- Bitfield, multiply, and divide idioms
- Atomics, barriers, and traps
- SIMD recognition

## Registers and operand sizes

`x0`-`x30` are 64-bit registers and `w0`-`w30` are their low halves. An instruction in its 32-bit form ignores the\
upper 32 source bits, sets the upper 32 destination bits to zero, injects right shifts at bit 31, and computes flags\
from the low 32 bits. So `mov w0, w1` also clears the top half of `x0`, and a signed 32-bit value needs `sxtw` before\
it works as a 64-bit index. The `sxtb` and `sxth` instructions extend only 8 and 16 bits.

Register number 31 reads as `sp` in a load or store base, in the immediate and extended-register forms of add and\
subtract, and as the destination of a logical immediate. In other forms it is the zero register `xzr` or `wzr`, so\
`mov x0, x1` is `orr x0, xzr, x1`, and `cmp` writes its subtraction result to `xzr`.

Only `adr`, `adrp`, literal loads, direct branches, `bl`, and `blr` read the PC. Only explicit control-flow\
instructions, exception generation, and exception return write it. The vector registers `v0`-`v31` appear as `q`, `d`,\
and `s` names, which all name the same register at different widths.

## Addressing modes

| Syntax | Meaning | Offset range |
| -- | -- | -- |
| `[xn, #imm]` | Unsigned offset, scaled by the access size | 0 to 4095 times the size, such as 0 to 32760 for `x` |
| `[xn, #imm]!` | Pre-index: update `xn`, then access | -256 to 255 for `ldr`/`str` |
| `[xn], #imm` | Post-index: access, then update `xn` | -256 to 255 for `ldr`/`str` |
| `ldur`/`stur [xn, #imm]` | Unscaled offset | -256 to 255 |
| `[xn, xm{, lsl #n}]`, `[xn, xm, sxtx #n]` | Register offset with a 64-bit index | none |
| `[xn, wm, uxtw #n]`, `[xn, wm, sxtw #n]` | Register offset with a 32-bit index, zero or sign extended | none |
| `ldp`/`stp` forms | Two registers; all three modes above | -512 to 504 for `x`, in steps of 8 |

The pair forms carry the common frame idioms: `stp x29, x30, [sp, #-16]!` pushes a frame record and\
`ldp x29, x30, [sp], #16` pops it. The `[xn, wm, sxtw #2]` form scales a signed 32-bit index by four.

## PC-relative addresses and constants

`adr` forms a PC-relative address within 1 MiB. `adrp` adds a page offset to the PC with the low 12 bits cleared and\
reaches 4 GiB in either direction, so an `adrp` result alone is a page base, never the target. Resolve the target by\
adding the low 12 bits that the next instruction supplies, as these linker-defined pairs show:

| Pair | Reads as |
| -- | -- |
| `adrp x0, sym` then `add x0, x0, :lo12:sym` | The address of `sym` |
| `adrp x0, sym` then `ldr x1, [x0, :lo12:sym]` | The 64-bit value stored at `sym` |
| `adrp x0, :got:sym` then `ldr x0, [x0, :got_lo12:sym]` | The address of `sym`, read from its GOT slot |

A linker may relax the GOT pair into the first pair when `sym` is local and not preemptible. Both forms therefore mean\
the same thing at run time. Disassemblers often print the already resolved target next to `adrp`, so reuse that figure\
only after you confirm the page arithmetic.

`ldr x0, <label>` loads from a literal pool within 1 MiB of the instruction. Treat the pool words as data, because they\
decode as junk instructions when a linear sweep walks over them. `mov x0, #imm` is `movz` (or `movn` for a negative\
pattern, or an `orr` with a bitmask immediate). `movk` replaces one 16-bit chunk and keeps the rest, so a 64-bit\
constant is a `movz` plus up to three `movk` instructions with `lsl #16`, `#32`, `#48`.

## Conditions and flags

`cmp a, b` is `subs xzr, a, b` and `tst a, b` is `ands xzr, a, b`. Track flags from the last instruction that writes\
them: the `s` forms such as `adds` and `subs`, `cmp`, `cmn`, `tst`, `ccmp`, and `fcmp`.

| Condition | True when | After `cmp a, b` |
| -- | -- | -- |
| `eq` / `ne` | Z set / clear | equal / not equal |
| `cs` or `hs` / `cc` or `lo` | C set / clear | unsigned a >= b / a < b |
| `hi` / `ls` | C set and Z clear / the opposite | unsigned a > b / a \<= b |
| `ge` / `lt` | N equals V / N differs from V | signed a >= b / a < b |
| `gt` / `le` | Z clear and N equals V / the opposite | signed a > b / a \<= b |
| `mi` / `pl` | N set / clear | negative / non-negative |
| `vs` / `vc` | V set / clear | signed overflow / none |

Conditional select replaces a short branch. `csel d, n, m, cond` picks `n` when the condition holds and `m` otherwise.\
`csinc`, `csinv`, and `csneg` pick `m` incremented, inverted, or negated instead. Aliases hide the pattern. The alias\
`cset d, cond` is `csinc d, wzr, wzr, <inverted cond>` and yields 0 or 1, `csetm` yields 0 or -1, and `cinc` is a\
`csinc`.

`ccmp n, #imm, #nzcv, cond` compares only when `cond` holds, and otherwise loads the four flags from the `#nzcv`\
immediate. A `cmp` followed by `ccmp` chains two tests into one final conditional, so a compound condition needs no\
second branch.

## Branches and returns

`b` and `bl` take a PC-relative target. `br` and `blr` take a register, and `ret` branches to `x30` unless it names\
another register. `b.cond` tests flags. `cbz` and `cbnz` test a register against zero and reach 1 MiB either way. `tbz`\
and `tbnz` test one bit and reach 32 KiB either way. A `bl` writes the return address to `x30`. A call that the\
compiler turned into `b` keeps the caller's `x30`, so that call is a tail call and the callee returns to the caller's\
caller.

A linker may route any branch exposed to a long-branch relocation through a veneer. A veneer can clobber only `x16`,\
`x17`, and the flags. Treat a stub that only builds an address in `x16` or `x17` and branches through it as linker\
glue, not as application code.

## Bitfield, multiply, and divide idioms

The bitfield instructions `ubfm`, `sbfm`, and `bfm` carry most shifts and extensions as aliases:

| Alias | Underlying form |
| -- | -- |
| `lsl d, n, #s` | `ubfm d, n, #(-s mod 64), #(63-s)` |
| `lsr d, n, #s` | `ubfm d, n, #s, #63` |
| `asr d, n, #s` | `sbfm d, n, #s, #63` |
| `ubfx d, n, #lsb, #w` | `ubfm d, n, #lsb, #(lsb+w-1)` |
| `bfi d, n, #lsb, #w` | `bfm d, n, #(-lsb mod 64), #(w-1)` |
| `uxtb`, `uxth`, `sxtb`, `sxth`, `sxtw` | `ubfm` or `sbfm` with immr 0 and imms 7, 15, or 31; `sxtw` has only the 64-bit form |

The 32-bit forms use modulus 32. Only the right-shift aliases `lsr` and `asr` fix imms at 31 there. Every other alias\
keeps its own formula, such as `lsl d, n, #s` as `ubfm d, n, #(-s mod 32), #(31-s)`. Read an `ubfx` as "extract `w`\
bits starting at `lsb`", which usually decodes a bit-field member, and a `bfi` as "insert into a bit-field".

`mul d, n, m` is `madd d, n, m, xzr`, and `neg d, m` is `sub d, xzr, m`. `msub d, n, m, a` computes `a - n*m`, so\
`sdiv t, a, b` followed by `msub r, t, b, a` is the remainder `a % b`. `udiv` and `sdiv` write zero on division by zero\
and raise no exception, so a compiler may omit the zero check that other architectures need. `smulh` and `umulh` return\
bits 127:64 of a 128-bit product and appear in division by a constant, where the divisor becomes a multiply-high and a\
shift.

## Atomics, barriers, and traps

- Exclusive loops pair `ldxr` with `stxr`, or `ldaxr` with `stlxr` for acquire and release. Single instructions with\
  the same effect (`cas`, `swp`, `ldadd` and their acquire and release variants) come from the large-system atomics.\
  `ldar` and `stlr` are load-acquire and store-release.
- `dmb`, `dsb`, and `isb` are barriers. `wfe`, `wfi`, `sev`, `yield`, and `nop` are hints that never change data flow.
- `brk #imm` raises a software breakpoint, `hlt` is a debug halt, and `udf #imm` is permanently undefined. Compilers\
  emit `brk` or `udf` after code they treat as unreachable. Report such an instruction as a trap, not as a bug.

## SIMD recognition

Names such as `v0.4s`, `q0`, `d0`, `s0`, and `ld1` belong to Advanced SIMD and floating point. Registers `z0`-`z31`,\
`p0`-`p15`, and ZA tile names belong to SVE and SME. Stop at those and record which registers carry values, because\
`v0`-`v7` pass floating-point and vector arguments and `z0`-`z7` and `p0`-`p3` pass scalable arguments.
