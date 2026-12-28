---
name: arm-assembly
description: Interpret 32-bit Arm and Thumb (AArch32) disassembly, from ARMv7-A code to Cortex-M and Cortex-R firmware. Use to reconstruct arguments, stack frames, and Linux system calls, resolve instruction-mode or signedness errors, recover structures and control flow, trace privileged ARMv7-A code, or read microcontroller and real-time firmware with its vector table, exception handlers, startup code, TrustZone-M veneers, semihosting calls, and RTOS service calls. 64-bit Arm code goes to aarch64-assembly.
license: MIT
compatibility: Requires supplied AArch32 disassembly or an ARM-capable disassembler. Runtime tracing additionally requires a compatible debugger and execution environment.
metadata:
  author: Joonas Onatsu
---

# Reading 32-bit Arm assembly

Recover behavior from AArch32 instructions and evidence, then improve names, types, and reconstructed logic. This skill\
covers ARMv7 ARM/Thumb, including ARMv7-A system code. It also covers bare-metal and RTOS firmware for the M profile\
(ARMv6-M, ARMv7-M, and ARMv8-M Baseline and Mainline, with or without the Security Extension) and the R profile\
(ARMv7-R and ARMv8-R AArch32). Its calling conventions are base AAPCS32 and its variants. Its system interfaces are\
Linux userspace, semihosting, and the service calls of common RTOSes. AArch64 conventions need their own\
documentation.

## Establish the interpretation

Record the binary hash, relevant addresses, file-to-memory mappings, endianness, processor profile, and available\
symbols. Check file headers, ELF attributes, entry points, and known instruction sequences rather than assuming\
little-endian ARMv7-A. Check the selected disassembler's executable, version, ARM support, and installed help before\
generating output. When a tool is missing, inspect the host distribution and its package catalogue before recommending\
a package. Explain the capability it enables; installation is a recommendation, with no assumed sudo permission.\
Existing disassembly is sufficient for interpretation when its bytes, mode, and coordinate mapping are available.

Distinguish ARM state, with four-byte instructions, from Thumb, with two- and four-byte instructions. For interworking\
branch targets, bit zero encodes Thumb state; the actual instruction address excludes that bit. A plain aligned address\
in a listing does not establish ARM state. Inspect mapping symbols, branch type, and surrounding code. On a bad decode,\
test a separate mode or mapping hypothesis and compare valid branch destinations and literal references.

State carries along fall-through and changes only at an interworking transfer. Its target can be a value with bit zero\
set that is built, stored, reloaded, and then passed to `bx`, so trace such a value through memory before assigning a\
mode. A wrong-mode decode does not resynchronise the way x86 does, because both instruction sets use fixed lengths. A\
long run of plausible instructions is therefore no evidence of the right mode; judge the mode by whether branch\
targets, literal references, and calls stay consistent.

## Trace one question through a function

1. Identify entry, exits, callers, and the concrete question that the function must answer.
2. Track register definitions, stack deltas, flags, memory accesses, and call effects across each relevant path.
3. Infer candidate argument roles, field offsets, signedness, and return values from these observations.
4. Apply a focused name, prototype, or structure change in the analysis tool when authorized.
5. Recheck instructions and all affected callers after the interpretation changes.

A hypothesis becomes useful when it explains several independent uses without contradicting any observed instruction.\
Name uncertain roles tentatively. Revert a type that hides accesses, changes widths incorrectly, or makes callers\
inconsistent. The [instruction reference](references/instruction-quickref.md) supports flag, addressing, and\
control-flow interpretation. For privileged instructions, exceptions, memory translation, or synchronization on\
ARMv7-A, read the [system-code interpretation reference](references/armv7a-programmers-guide.md). For Cortex-M\
firmware, such as a vector table, an exception handler, startup code, a semihosting trap, a TrustZone `sg` veneer, or an\
RTOS `svc` or PendSV routine, read the [bare-metal and RTOS reference](references/bare-metal-and-rtos.md). For Cortex-R\
firmware, such as an `SCTLR`-based vector table, MPU or TCM setup, lockstep startup, or the FreeRTOS `ARM_CR5` port,\
read the [Cortex-R reference](references/cortex-r-firmware.md).

## Recover the calling convention

Under base AAPCS32, `r0`–`r3` carry initial argument words and scratch values; `r0` commonly carries the result.\
Alignment, multiword values, aggregates, and hidden result pointers change the allocation. Do not count registers as\
source arguments. An argument may be unused, saved before a call, spilled, or passed on the stack. Inspect callers and\
incoming stack slots before deciding arity. A composite larger than four bytes generally uses caller-provided result\
storage under base PCS. Determine the floating-point variant before recovering a float argument: the base, soft-float\
variant passes every argument, floats included, in `r0`–`r3` and the stack, while the VFP, hard-float variant passes\
floating-point values and short homogeneous float aggregates in `s0`–`s15`/`d0`–`d7` and leaves only integer arguments\
in `r0`–`r3`. VFP load or move instructions marshalling a call's arguments, or a `Tag_ABI_VFP_args` attribute, indicate\
the VFP variant; confirm from a call boundary rather than assuming soft-float.

Calls to `__aeabi_*` compiler-runtime helpers, and GCC equivalents such as `__gnu_mcount_nc`, are compiler-inserted,\
not application logic; name the operation and do not trace into them. A function built with `-pg` calls\
`__gnu_mcount_nc` before its own code, and that hook preserves `r0`–`r3`, so registers the body reads after the call\
still hold the function's arguments even when a decompiler shows them as the hook's result. Several helpers return\
multiple registers, such as `__aeabi_idivmod` in `r0` and `r1`, which a decompiler can mis-render as a scalar or as\
separate calls. The [runtime-helper and ABI-variant reference](references/runtime-helpers-and-abi-variants.md) catalogs\
the helpers and the two floating-point variants.

Preserve `r4`–`r8`, `r10`, `r11`, and `sp` across conforming calls; `r9` has a platform-defined role. Treat `r12` and\
condition flags as volatile, including across linker veneers. Register `r13` is `sp`, `r14` is `lr`, and `r15` is `pc`.\
Frame-pointer choice is compiler-dependent; `r7` or `r11` may appear, or no frame pointer may exist. Maintain four-byte\
stack alignment and eight-byte alignment at a public interface; verify actual call-boundary alignment. Track saved\
`lr`, local allocation, and outgoing argument space before assigning stack-variable offsets. A push of `lr` is evidence\
about preservation, not a proof that the body contains a normal call.

Linux userspace enters the kernel through its own convention, not AAPCS32. An EABI binary executes `svc #0` with the\
syscall number in `r7`, up to six argument words in `r0`–`r5`, and the result or a negated errno in `r0`, under both\
32-bit ARM and arm64 kernels. Legacy OABI binaries encode the number in the instruction instead. A decompiler that\
models the trap by its immediate alone renders every EABI site as the same opaque call, so recover each site from its\
registers. The [runtime-helper and ABI-variant reference](references/runtime-helpers-and-abi-variants.md) separates\
the cases by ABI, kernel architecture, and kernel version. In firmware with no Linux kernel, an `svc` or `bkpt` can be\
a semihosting trap, an RTOS call, or, for `bkpt`, an ordinary debug event. The bare-metal reference decodes the\
semihosting traps; identify any other `svc` number from its handler.

## Corroborate reconstructed behavior

Follow literal loads and constant construction to actual mapped data before naming a register as a pointer. Infer field\
widths from loads/stores, but distinguish signed extension, packed fields, byte copying, and pointer arithmetic. A\
shift or mask loop alone does not identify cryptography; corroborate constants, data flow, and calling context. Track\
flags from the last instruction that actually writes each flag, including predicated operations and IT blocks. Use\
signed and unsigned boundary inputs to test candidate comparisons.

Where safe runtime access exists, stop at relevant calls or branches and compare predicted registers, flags, and\
memory. Check debugger architecture/mode support and execution prerequisites before relying on a trace. Use synthetic\
instruction examples when runtime coverage is unavailable, and label the result as a static interpretation.

Finish with an annotated trace or reconstructed pseudocode that cites addresses, bytes, mode, ABI assumptions,\
validated names/types, contradictions, and untested paths. Preserve annotations and their original hypothesis before\
closing.
