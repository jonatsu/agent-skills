# Hardening instructions in AArch64 code

Use this reference when a function carries `paciasp`, `autiasp`, `retaa`, `bti`, tag instructions such as `irg` and\
`stg`, or stores through `x18`. These instructions defend the program and do not belong to its logic, so strip them\
from your reconstruction after you note which defence is present. Facts come from the Arm Architecture Reference Manual\
(DDI 0487 issue M.d), the Linux kernel documentation at `v7.3`, and the LLVM ShadowCallStack document at\
`llvmorg-23.1.7`.

## Pointer authentication

Pointer authentication stores a short signature, the PAC, in the unused upper bits of a pointer. A 48-bit virtual\
address space leaves a PAC of 7 bits on Linux. The process has five keys, which are two for instruction addresses, two\
for data addresses, and one generic key.

| Instruction | Effect |
| -- | -- |
| `paciasp`, `pacibsp` | Sign `x30` with key A or key B, using `sp` as the modifier |
| `autiasp`, `autibsp` | Authenticate `x30` the same way |
| `pacia1716`, `autia1716` | Sign or authenticate `x17` with `x16` as the modifier |
| `retaa`, `retab` | Authenticate `x30` with `sp` and return in one instruction |
| `xpaclri` | Strip the PAC from `x30` without checking it |

A signing instruction runs before the function stores `x30`, because AAPCS64 requires the signed value in the frame\
record. A function therefore shows `paciasp`, then `stp x29, x30, ...`, and ends with either `autiasp` then `ret`, or\
`retaa`. The pointer on the stack is not a plain return address, so a debugger or a stack walker must strip it first.

The signing and authenticating forms for `x30` live in the hint space. They are the numbers 25 (`paciasp`), 27\
(`pacibsp`), 29 (`autiasp`), and 31 (`autibsp`), with 24, 26, 28, and 30 for the `z` variants that sign with a zero\
modifier. A disassembler that predates the extension prints `hint #25`, and a core without the extension executes the\
instruction as a no-op. Read `hint #25` as `paciasp`.

When authentication fails, the pointer becomes non-canonical, so a later use faults. With FEAT_FPAC the authenticating\
instruction raises a PAC Fail exception of class 0x1C itself. A crash at a return or an indirect branch with a\
non-canonical address therefore indicates a corrupted or unsigned pointer.

## Branch target identification

Branch target identification (BTI) restricts where an indirect branch may land. In a page that its translation\
descriptor marks as guarded, the first instruction after an indirect branch must be a compatible `bti` or an\
instruction with implicit BTI behaviour. A violation raises a Branch Target exception of class 0x0D. Outside a guarded\
page, `bti` executes as a no-op.

| Instruction | Hint | Accepted entry |
| -- | -- | -- |
| `bti c` | 34 | A `blr` target, or a `br` through `x16` or `x17` |
| `bti j` | 36 | A `br` target |
| `bti jc` | 38 | Either kind |
| `bti` | 32 | No indirect branch |

A `blr` target must be `bti c` or `bti jc`. A `br` through a register other than `x16` or `x17` needs `bti j` or\
`bti jc`. A `br` through `x16` or `x17` accepts `bti c` and `bti j` as well. `paciasp` and `pacibsp` also work as\
landing pads for a `blr` and for a `br` through `x16` or `x17`. A leading `bti c` is therefore a function entry that\
something can call by pointer, and a `bti j` inside a function marks a jump-table or computed-goto target. The marker\
may print as `hint #34` and similar numbers. An ELF file flags support in a `GNU_PROPERTY_AARCH64_FEATURE_1_AND` note\
that carries separate BTI and PAC bits.

## Memory tagging

The Memory Tagging Extension attaches a 4-bit tag to every 16-byte granule of memory and a matching tag in bits 59:56\
of a pointer. An access whose pointer tag differs from the memory tag raises a tag check fault, which is a data abort\
with status `0b010001` when synchronous. Linux enables checking per mapping with `PROT_MTE` and per thread with a\
`prctl` mode of none, synchronous, or asynchronous.

| Instruction | Effect |
| -- | -- |
| `irg` | Insert a random tag into a pointer |
| `addg`, `subg` | Add or subtract an offset and a tag adjustment to a pointer |
| `gmi` | Add a tag to an exclusion mask |
| `stg`, `st2g`, `stzg`, `stz2g`, `stgp` | Store a tag for one or two granules, with optional zeroing or data |
| `ldg` | Load a granule's tag into a pointer |
| `subp`, `subps` | Subtract two pointers, ignoring the tags |

A heap or stack allocator that runs `irg` on a fresh pointer and `stg` over the new block is tagging an allocation. A\
pointer comparison through `subp` ignores tags on purpose. Top-byte-ignore addressing, set by `TCR_EL1.TBI0` and\
`TBI1`, makes the hardware ignore the top byte of an address, so a pointer's top byte can carry data without MTE.

## Shadow call stack

A compiler that builds with a shadow call stack keeps return addresses in a second stack that `x18` points to. The\
compiler reserves `x18` on AArch64 for this purpose. The sequence has this shape:

```text
str  x30, [x18], #8          ; entry: push the return address to the shadow stack
...
ldr  x30, [x18, #-8]!        ; exit: pop it and restore x30 before ret
```

The final `ldr` overwrites any `x30` that the function restored from the ordinary stack, so only the shadow copy\
decides where the function returns. The Linux kernel names `x18` as its shadow stack pointer and reloads it per task.\
AAPCS64 leaves `x18` to the platform, so a post-index store or pre-index load of `x30` through `x18` is the signature\
of a shadow stack.
