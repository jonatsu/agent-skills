---
name: aarch64-assembly
description: Interpret 64-bit Arm (AArch64, A64) disassembly from Linux userspace, A-profile privileged EL1 to EL3 code, and A-profile bare-metal firmware. Use to reconstruct arguments, return values, stack frames, and structures, recognize Linux system calls, read exception vector tables, SMC and HVC handlers, PSCI calls, Trusted Firmware-A boot stages, and the kernel and U-Boot boot hand-over, or recognize pointer authentication, BTI, MTE, and shadow-call-stack code. 32-bit Arm and Thumb code goes to arm-assembly.
license: MIT
compatibility: Requires supplied AArch64 disassembly or an AArch64-capable disassembler. Runtime tracing additionally requires a compatible debugger and execution environment.
metadata:
  author: Joonas Onatsu
---

# Reading AArch64 assembly

Recover behavior from A64 instructions and evidence, then improve names, types, and reconstructed logic. This skill\
covers 64-bit Arm code in Linux userspace, privileged code at EL1 to EL3, and bare-metal firmware. Its calling\
convention is AAPCS64 and its operating-system interface is Linux. SIMD, SVE, and SME get recognition only. AArch32\
code needs the `arm-assembly` skill instead.

The privileged and firmware walkthrough describes A-profile cores: EL3, the Secure, Non-secure, Realm, and Root\
states, and an MMU. Armv8-R AArch64 cores such as the Cortex-R82 differ. They run in one Security state and use an\
MPU at EL2, with an MPU or an MMU at EL1. Instruction decoding, AAPCS64, and Linux userspace still apply to them, but\
verify every privileged or boot claim in the Arm documentation for that core.

## Establish the interpretation

Record the binary hash, relevant addresses, file-to-memory mappings, endianness, symbols, and the question to answer.\
Check the ELF machine type and entry point, or for a raw image the first instruction and the sixteen-slot vector table,\
rather than assuming a layout. Check the disassembler's version and AArch64 support before generating output. Existing\
disassembly is enough when its bytes, base address, and coordinate mapping are available.

Identify the architecture profile and the execution state first: A-profile or R-profile, AArch64 or AArch32, and the\
exception level. Writes to `SCR_EL3` and translation-table base registers, or Trusted Firmware-A strings, point to\
A-profile. MPU region programming at EL2 points to an Armv8-R core. When the request says only "Arm firmware" and the\
code does not settle it, ask which core and which state before applying the privileged reference.

Pick the world before reading code, because the same instruction means different things in each:

- Userspace ELF: an `svc #0` with the call number in `x8` and arguments in `x0`-`x5`. Read the [AAPCS64 and Linux reference](references/aapcs64-and-linux.md).
- A-profile kernel, hypervisor, monitor, or boot firmware: `mrs` and `msr` of `_el1`, `_el2`, or `_el3` registers,\
  `eret`, `smc`, `hvc`. Read the [privileged and bare-metal reference](references/system-and-bare-metal.md).

A64 instructions are always four bytes and the state has no ARM-versus-Thumb switch. A bad decode therefore means a\
wrong base address or a wrong offset, or data inside the code, such as a literal pool or jump table. Decoding resumes\
correctly where the data ends. AArch32 appears only across an exception-level change.

Before the MMU is on, boot code uses physical addresses. After it, code uses virtual addresses. Label every address\
with the kind it is, and find the exception level from the register names the code uses.

## Trace one question through a function

1. Identify entry, exits, callers, and the concrete question that the function must answer.
2. Track register definitions, stack deltas, flags, memory accesses, and call effects along each relevant path.
3. Infer argument roles, field offsets, widths, signedness, and return values from these observations.
4. Apply a focused name, prototype, or structure change in the analysis tool when authorized.
5. Recheck the instructions and all affected callers after the interpretation changes.

A hypothesis becomes useful when it explains several independent uses without contradicting any instruction. Name\
uncertain roles tentatively. Revert a type that hides accesses, changes widths, or makes callers inconsistent. Use the\
[instruction reference](references/a64-quickref.md) to resolve flags, addressing modes, aliases, and compiler idioms.

Four A64 traps cause most wrong readings:

- A write to a `w` register zeroes the upper half of the `x` register. A signed 32-bit value needs `sxtw` before it\
  indexes memory.
- Register number 31 is `sp` in some forms and the zero register in others. The mnemonic decides.
- `adrp` gives a 4 KiB page, not an address. The target is the page plus the offset in the next `add` or load.
- `hint #N` and `nop`-looking instructions can be hardening. Check the [hardening\
  reference](references/hardening-markers.md) before you call them dead code.

## Recover the calling convention

Under AAPCS64 `x0`-`x7` carry integer and pointer arguments and results, `v0`-`v7` carry floating-point values, and\
`x8` holds the address of the caller's result buffer. A composite of more than 16 bytes passes by pointer, unless it is\
a homogeneous floating-point or short-vector aggregate of at most four members. That aggregate spreads over `v`\
registers whatever its size, so a struct of three doubles arrives in `d0`-`d2`. The callee, not the caller, extends\
narrow arguments. Registers `x19`-`x29` and `sp` survive a call, and `x16`, `x17`, and the flags may not survive a\
linker veneer.

Do not count registers to find the arity. An argument can be unused, spilled, forwarded, or stacked, and a variadic\
callee takes more than it names. Check every caller and each use of every incoming register first. The [AAPCS64 and\
Linux reference](references/aapcs64-and-linux.md) holds the allocation rules, the `va_list` layout, the frame record,\
the Apple and Windows differences, and the system-call table.

A frame record of `x29` and `x30` links the stack. A prologue such as `stp x29, x30, [sp, #-N]!` gives the frame size.\
Track `sp` before assigning local offsets. A function that ends in `b` instead of `ret` made a tail call.

## Recognize a call into a higher level

Decide the target from the instruction and the registers:

- `svc #0` at EL0 enters the kernel. The kernel reads the number from `x8` and ignores the immediate.
- `hvc #0` normally enters EL2 and `smc #0` normally enters EL3. Both carry a function identifier in `w0`. A value\
  such as `0x84000003` or `0xC4000003` is a standard SMC Calling Convention call, in this case PSCI `CPU_ON`.
- With `HCR_EL2.TSC` set, an `smc` at EL1 traps to EL2 instead, so a hypervisor handler can receive it. Check that\
  register before you name the destination.
- A handler reads `ESR_ELx`, takes the class from bits 31:26, and compares it with 0x15 for `svc`, 0x16 for `hvc`, or\
  0x17 for `smc` from AArch64. The AArch32 callers give 0x11, 0x12, and 0x13.

Read the [privileged and bare-metal reference](references/system-and-bare-metal.md) for vector layout, `ESR_ELx` and\
`SPSR_ELx` decoding, early MMU setup, the SMCCC and PSCI tables, TF-A stage recognition, and the Linux Image header. It\
also covers U-Boot hand-over.

## Corroborate reconstructed behavior

Follow `adrp` pairs and literal loads to mapped data before naming a register as a pointer. Infer field widths from the\
load and store sizes, and tell sign extension, packed fields, and byte copies apart. A shift-and-mask loop alone does\
not identify cryptography. Corroborate constants, data flow, and calling context. Track flags from the last instruction\
that wrote each one, including `ccmp` chains. Test candidate comparisons with signed and unsigned boundary inputs.

Where safe runtime access exists, stop at relevant calls or branches and compare predicted registers, flags, and\
memory. Check that the debugger models the exception level you analyze. Use synthetic instruction examples when runtime\
coverage is unavailable, and label the result as a static interpretation.

Finish with an annotated trace or reconstructed pseudocode that cites addresses, bytes, the exception level, ABI\
assumptions, validated names and types, contradictions, and untested paths. Preserve annotations and their original\
hypothesis before closing.
