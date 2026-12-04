# Reading Cortex-R firmware

Use this reference for AArch32 firmware on a Cortex-R core: ARMv7-R (Cortex-R4, R5, R7, R8) and ARMv8-R AArch32\
(Cortex-R52). An R-profile core shares the A-profile exception model, so read the [system-code interpretation\
reference](armv7a-programmers-guide.md) for modes, banked registers, `mrc` and `mcr` tuple decoding, and exception\
return, and use this file for what differs. The architecture facts come from DDI 0406C.d (ARMv7-A and ARMv7-R) and DDI\
111353 A.a (R-profile AArch32, which replaces DDI 0568). The core facts come from the Cortex-R5 manual (DDI 0460D) and\
the Cortex-R52 manual (100026, issue 01) only. The R4, R7, and R8 manuals were not read, so check them for\
implementation-defined registers such as the TCM controls. RTOS and vendor code name the release they were read from.

## Contents

- Recognise the target
- Locate the vector table
- Exception entry and return
- MPU instead of MMU
- TCMs
- Startup code
- Lockstep and multi-core startup
- RTOS service calls
- Complete the reconstruction

## Recognise the target

An R-profile core executes ARM and Thumb code in the A-profile modes (User, FIQ, IRQ, Supervisor, Abort, Undefined,\
System) with banked registers. It has no MMU, so `TTBR`, `TTBCR`, and `DACR` accesses do not occur. A memory protection\
unit (MPU) takes their place. ARMv7-R has no Security Extensions, so there is no Monitor mode and no secure state.\
ARMv8-R AArch32 adds Hyp mode (EL2). The table lists what changes between the two.

| Topic | ARMv7-R | ARMv8-R AArch32 |
| -- | -- | -- |
| Memory protection | MPU, regions by base address and size (PMSAv7) | MPU, regions by base and limit (PMSAv8-32), a second MPU at EL2 |
| Exception base address | `SCTLR.V`: `0x00000000` or `0xFFFF0000` | `VBAR` at EL1, `HVBAR` at EL2 |
| Reset address | The reset vector, at offset 0 of that table | `RVBAR`, set by the SoC |
| Privilege levels | PL0 and PL1 | EL0, EL1, and EL2 (Hyp mode) |
| Vectored interrupts | `SCTLR.VE` and a VIC port | None: `SCTLR` bits 13 and 24 are reserved |

The Cortex-R52 always boots in Hyp mode, and the Cortex-R5 resets into Supervisor mode with interrupts masked. A core\
that resets in Hyp mode runs a short EL2 stub that drops to EL1 (see "Startup code").

## Locate the vector table

**ARMv7-R.** One table of eight words sits at `0x00000000`, or at `0xFFFF0000` when `SCTLR.V` (bit 13) is set. VBAR\
exists only with the Security Extensions, so an ARMv7-R image cannot move the table to another address. The\
architecture deprecates the high setting on ARMv7-R. The Cortex-R5 takes the reset value of `V` from its `VINITHI`\
input, so a core can start with high vectors with no code setting the bit. Code that writes `SCTLR` to clear or set bit\
13 changes the table address.

**ARMv8-R AArch32.** The base is `VBAR[31:5]` at EL1 and `HVBAR[31:5]` at EL2, so each table is 32-byte aligned. Both\
registers are plain CP15 writes: `mcr p15, 0, rN, c12, c0, 0` is `VBAR` and `mcr p15, 4, rN, c12, c0, 0` is `HVBAR`.\
There is no high-vector setting. Execution starts after reset at `RVBAR` (`mrc p15, 0, rN, c12, c0, 1`, readable at\
EL2 only). On the Cortex-R52 its bits 31 to 5 come from the `CFGVECTABLEx` input and bits 4 to 1 are zero, so a reset\
handler lies on a 32-byte boundary. The same input sets the out-of-reset value of the vector base.

| Offset | ARMv7-R, and ARMv8-R EL1 table | ARMv8-R EL2 (Hyp) table |
| -- | -- | -- |
| 0x00 | Reset (ARMv7-R); not used (ARMv8-R) | Not used |
| 0x04 | Undefined Instruction | Undefined Instruction, from Hyp mode |
| 0x08 | Supervisor Call | Hypervisor Call, from Hyp mode |
| 0x0C | Prefetch Abort | Prefetch Abort, from Hyp mode |
| 0x10 | Data Abort | Data Abort, from Hyp mode |
| 0x14 | Not used | Hyp Trap, or entry to Hyp mode |
| 0x18 | IRQ | IRQ |
| 0x1C | FIQ | FIQ |

Each slot holds one instruction, not an address. The Zephyr v4.5.0 Cortex-R table (`arch/arm/core/cortex_a_r/`) and the\
AMD standalone BSP (`lib/bsp/standalone/src/arm/cortexr5/gcc/asm_vectors.S`, tag `xilinx_v2026.2`) both use\
`ldr pc, =handler` in each slot and `nop` at 0x14, so the table is eight instruction words followed by a literal pool.\
The shape of the table does not tell the profile. A table that routes slot 0x00 to a reset routine and slot 0x14 to a\
no-op also appears in Zephyr's ARMv8-R builds, which keep it and start the core at an `RVBAR`-aligned reset routine.\
Identify the profile from the boot entry (a Hyp-mode check and `eret`, or a 32-byte-aligned entry point) and from how\
the vector base is programmed (`SCTLR.V`, or writes to `VBAR` and `HVBAR`). On the Cortex-R5 the ATCM or BTCM usually\
backs address 0, so the table lives in TCM; see "TCMs".

Where a VIC is attached, `SCTLR.VE` (bit 24) bypasses slot 0x18. With the bit set, the core handshakes with the VIC\
over its VIC port, receives the address of the handler for the highest-priority interrupt, masks that interrupt, and\
branches there. The Cortex-R5 manual describes a PL192 VIC on that port. Code that sets `VE` (`orr rN, rN, #0x01000000`\
on `SCTLR`) marks a VIC design. The handlers are then reached by the VIC and need not appear in the vector table.\
ARMv7-A deprecates `VE`, and ARMv8-R AArch32 reserves it.

## Exception entry and return

Entry works as in the A-profile reference: the core saves the CPSR in the mode's SPSR, sets `lr` for the mode, and\
branches. At Hyp mode, `ELR_hyp` holds the return address with no offset. For the other modes `lr` holds the preferred\
return address plus an offset, so the instruction that returns shows which exception a handler serves.

| Exception | `lr` offset, ARM state | Typical return |
| -- | -- | -- |
| Undefined Instruction | +4 (+2 in Thumb) | In ARM state, `movs pc, lr` skips the instruction and `subs pc, lr, #4` retries it. In Thumb state, `subs pc, lr, #2` retries it, and `movs pc, lr` skips only two bytes, so a 32-bit Thumb instruction needs two more |
| Supervisor Call | none | `movs pc, lr` |
| Prefetch Abort | +4 | `subs pc, lr, #4` |
| Data Abort | +8 | `subs pc, lr, #8` |
| IRQ, FIQ | +4 | `subs pc, lr, #4` |

The AMD standalone BSP shows the shapes. The IRQ handler pushes `r0` to `r3`, `r12`, and `lr` with `stmdb sp!`, calls\
a C routine, pops, and returns with `subs pc, lr, #4`. Its data-abort handler records `lr` minus 8 as the faulting\
instruction. Its SVC handler tests bit 5 of the SPSR, which is the Thumb bit, then loads the SVC number from the\
instruction at `lr` minus 4 (ARM) or the halfword at `lr` minus 2 (Thumb). For the status and address registers that\
abort handlers read, use the A-profile reference.

## MPU instead of MMU

**ARMv7-R (PMSAv7).** The MPU is configured through CP15. `MPUIR` (`mrc p15, 0, rN, c0, c0, 4`) reports the region\
counts: `DRegion` in bits 15 to 8, `IRegion` in bits 23 to 16, and bit 0 (`nU`) set when the instruction and data maps\
are separate. A unified MPU has no instruction-side registers. Software picks a region with `RGNR`, then writes its\
base, size, and access control. All sit in CP15 `c6`:

| Register | `mcr p15, 0, rN, ...` | Content |
| -- | -- | -- |
| `RGNR` | `c6, c2, 0` | Region number to program |
| `DRBAR`, `IRBAR` | `c6, c1, 0` and `c6, c1, 1` | Base address, data and instruction side |
| `DRSR`, `IRSR` | `c6, c1, 2` and `c6, c1, 3` | Size and enable |
| `DRACR`, `IRACR` | `c6, c1, 4` and `c6, c1, 5` | Access control and memory attributes |

In `DRSR`, bit 0 enables the region, bits 5 to 1 hold `RSize`, and bits 15 to 8 disable subregions. The region size is\
2 raised to `RSize` plus 1 bytes. The register resets to zero, so every region starts disabled. A startup\
routine therefore shows a loop or an unrolled run of `RGNR`, base, access, size writes, then a read-modify-write of\
`SCTLR` that sets `M` (bit 0). `SCTLR.BR` (bit 17) lets privileged code use the default memory map where no region\
matches. Decode the base and size words to recover the flash, RAM, TCM, and peripheral ranges the firmware expects.

**ARMv8-R AArch32 (PMSAv8-32).** Regions are base and limit pairs on a 64-byte granule. The `AttrIndx` field of the\
limit register picks an attribute byte, from `MAIR0` and `MAIR1` (`mcr p15, 0, rN, c10, c2, 0` and `c10, c2, 1`) for an\
EL1 region and from `HMAIR0` and `HMAIR1` (`mcr p15, 4, rN, c10, c2, 0` and `c10, c2, 1`) for an EL2 region. Decode\
the attribute against the bank that matches the region's level. Software selects a region in `PRSELR`, then writes both\
words:

| Register | EL1 encoding | EL2 encoding | Content |
| -- | -- | -- | -- |
| `PRSELR`, `HPRSELR` | `p15, 0, c6, c2, 1` | `p15, 4, c6, c2, 1` | Region selector |
| `PRBAR`, `HPRBAR` | `p15, 0, c6, c3, 0` | `p15, 4, c6, c3, 0` | Base in bits 31 to 6, `SH` in 4 to 3, `AP` in 2 to 1, `XN` in 0 |
| `PRLAR`, `HPRLAR` | `p15, 0, c6, c3, 1` | `p15, 4, c6, c3, 1` | Limit in bits 31 to 6, `AttrIndx` in 3 to 1, `EN` in 0 |
| `MPUIR`, `HMPUIR` | `p15, 0, c0, c0, 4` | `p15, 4, c0, c0, 4` | Region count, read only |

The limit is bits 31 to 6 with `0x3F` appended, so it is inclusive. A region can also be written directly, with no\
`PRSELR` or `HPRSELR` write before it. The direct registers `PRBAR<n>` and `PRLAR<n>` sit in `c6`, with `CRm` equal to\
`c8` plus `(n mod 16) / 2` and `opc2` 0 (base) or 1 (limit) for even `n`, 4 or 5 for odd `n`. `opc1` is 0 for regions 0\
to 15 and 1 for regions 16 to 23; the EL2 forms `HPRBAR<n>` and `HPRLAR<n>` use `opc1` 4 and 5. A startup routine that\
writes these registers shows no selector write, so do not look for one. `HPRENR` (`p15, 4, c6, c1, 1`) gives direct\
access to the `EN` bits of the EL2 regions, one bit per implemented region, and the bits above the implemented count\
read as zero. The Cortex-R52 manual describes builds with 16, 20, and 24 EL2 regions, so read the count from `HMPUIR`.\
The MPU on the Cortex-R52 must have one active region before `SCTLR.M` or `HSCTLR.M` is set, and the regions must cover\
the TCMs before code uses them. An EL2 stub that programs the EL2 MPU and then enters EL1 is typical.

## TCMs

A TCM is local RAM wired to the core, usually holding the vectors, interrupt code, and stacks. Startup code enables it\
and gives it a base address through CP15. The two cores number their TCM registers differently, so name the register\
only after confirming the core.

| Core | `p15, 0, rN, c9, c1, 0` | `p15, 0, rN, c9, c1, 1` | `p15, 0, rN, c9, c1, 2` |
| -- | -- | -- | -- |
| Cortex-R5 | BTCM region | ATCM region | None |
| Cortex-R52 | `IMP_ATCMREGIONR` | `IMP_BTCMREGIONR` | `IMP_CTCMREGIONR` |

On the Cortex-R5, each region register holds the base in bits 31 to 12, a read-only size code in bits 6 to 2, and the\
enable in bit 0. Its `INITRAMA` and `INITRAMB` inputs enable the ATCM and BTCM at reset, and `LOCZRAMA` places one of\
them at `0x0`. The ECC checks for the TCMs are enable bits in `ACTLR` (`mrc p15, 0, rN, c1, c0, 1`): `ATCMPCEN` is bit\
25, `B0TCMPCEN` bit 26, and `B1TCMPCEN` bit 27. The AMD BSP sets all three. On the Cortex-R52 the same ECC switch is\
`IMP_MEMPROTCTLR` (`mrc p15, 1, rN, c9, c1, 2`), whose bit 0 the AMD BSP clears to turn the checks off during setup.\
The Cortex-R52 does not initialise the ECC bits of its TCM RAM. Before the RAM is read with ECC on, firmware writes the\
whole TCM: `str`, `strd`, or `stm` to word-aligned addresses for the BTCM and CTCM, and `strd` or `stm` to\
doubleword-aligned addresses for the ATCM. A loop of `stm` or `strd` covering the full TCM size just after the region\
registers are written is that initialisation, not application code.

## Startup code

On the Cortex-R5 the reset vector runs in Supervisor mode with interrupts masked, and every general register is\
undefined. The Cortex-R52 resets in Hyp mode. A startup sequence has these stages. The AMD BSP\
(`lib/bsp/standalone/src/arm/cortexr5/gcc/boot.S`, one file for both cores) and Zephyr's `reset.S` show them.

1. Mask interrupts with `cpsid if`.
2. Cortex-R52 only: write the TCM region registers (`mcr p15, 0, rN, c9, c1, 0` to `2`) with an `isb` after each.
3. Cortex-R52 only: if `cpsr` mode bits equal `0x1A`, the core is in Hyp mode. Write `HVBAR` and `VBAR`, set `HACTLR`\
   (`mcr p15, 4, rN, c1, c0, 1`) so EL1 may reach the implementation-defined registers, write an SPSR whose mode is\
   Supervisor (`0x13`), write `ELR_hyp` (`msr elr_hyp, rN`) with the EL1 entry point, and run `eret`. The Cortex-R52\
   manual adds that code which will never return to EL2 also sets `HCR.HCD` to disable `hvc`.
4. Zero `r0` to `r12`, then set the stack pointer of each mode in turn with `msr cpsr_c, #mode` or `cps` followed by\
   `mov sp, rN` or `ldr sp, =sym`. Six mode switches in a row, covering FIQ (`0x11`), IRQ (`0x12`), Supervisor (`0x13`),\
   Abort (`0x17`), Undefined (`0x1B`), and System (`0x1F`), are the fingerprint, and the loaded values give the stack\
   regions.
5. Enable the floating-point unit: set the CP10 and CP11 fields of `CPACR` (`mcr p15, 0, rN, c1, c0, 2`, value\
   `0xF << 20`), set `FPEXC.EN` (bit 30), and zero `d0` to `d15` (`d0` to `d31` on the Cortex-R52).
6. Clear `SCTLR` bits `M`, `C`, and `I` (`0x1005` is those three), program the MPU as above, and set the three bits\
   again with one `mcr p15, 0, rN, c1, c0, 0` between `dsb` and `isb`. The AMD BSP writes the literal `0x1005`.
7. Enter C: zero `.bss`, copy `.data`, run constructors, call `main`. Zephyr uses `z_prep_c` and calls\
   `z_arm_relocate_vector_table` first.

The AMD BSP also reads `MPIDR` (`mrc p15, 0, rN, c0, c0, 5`) to learn which core it runs on, and the Cortex-R5 path\
sets the `ACTLR` branch-prediction policy field (`BP`, bits 16 to 15) and invalidates the instruction cache with\
`mcr p15, 0, rN, c7, c5, 0` before it enables the caches. Mark the sequence as the vendor template where firmware\
matches it, and report where the binary departs from it.

## Lockstep and multi-core startup

Redundant configurations run two copies of the core on the same inputs and compare their outputs. The Cortex-R5 offers\
a redundant CPU and a split/lock pair, and the Cortex-R52 offers dual-core lock-step (DCLS). The mode of a split/lock\
pair changes only while the group is held in reset, so software only reads it. Two startup traits follow from the\
comparison.

First, every register must hold a defined value before the comparator sees it, because undefined values diverge. Zephyr\
with `CONFIG_DCLS` zeroes `r0` to `r14` and the banked `sp`, `lr`, and `spsr` of every mode through a run of `cps`\
transitions, and then zeroes the floating-point registers. This long run of `mov rN, #0` across `cps` changes at the\
reset vector, before any stack exists, marks a lockstep build. Second, the AMD BSP for the Cortex-R5 reads a SoC-level\
RPU control register at `0xFF9A0000`, tests bit 3 to tell split mode from lock mode, and enables fault logging only in\
lock mode. That register is SoC specific, so name it by the vendor device and not by the architecture.

For several cores, Zephyr elects a primary core by voting. Each core reads its `MPIDR`, writes a vote byte, and waits\
until every vote is clear. The winner continues to `z_prep_c`. The others spin on a shared boot-parameter word until\
the primary writes their `MPIDR` into it, then load their own mode stacks and enter `arch_secondary_cpu_init`.

## RTOS service calls

### FreeRTOS

Read from FreeRTOS-Kernel V11.3.3, `portable/GCC/ARM_CR5/` (`port.c`, `portASM.S`, `portmacro.h`) and\
`portable/GCC/ARM_CRx_No_GIC/portASM.S`. The `ARM_CR5` port assumes a generic interrupt controller CPU interface\
(registers named `ICCIAR`, `ICCEOIR`, and `ICCPMR`) and not the VIC. The application supplies its own vector table,\
which routes the Supervisor Call slot to `FreeRTOS_SWI_Handler` and the IRQ slot to `FreeRTOS_IRQ_Handler`\
(an inference from the exception types; the port declares `vPortInstallFreeRTOSVectorTable` but defines no table).\
`portYIELD` is `swi 0`.

`xPortStartScheduler` refuses to run in User mode, masks IRQ, calls the tick setup, and jumps to\
`vPortRestoreTaskContext`. That routine switches to System mode with `cps #0x1f` and runs the restore macro, so tasks\
run in System mode on their own stacks. The saved context is the key to the port:

- `portSAVE_CONTEXT` runs `srsdb sp!, #0x1f` to push the return address and SPSR onto the System-mode stack, switches\
  to System mode, and pushes `r0` to `r12` and `r14`. It then pushes the critical-nesting count. With floating point,\
  it pushes `FPSCR` and `d0` to `d15` when the task owns an FPU context, then the flag that says so. It stores `sp` into\
  the first word of the task control block.
- `portRESTORE_CONTEXT` loads `sp` from that word, pops the flag and the FPU registers, restores the nesting count,\
  recomputes the GIC priority mask from it (255 at nesting zero, else the API-call ceiling), pops `r0` to `r12` and\
  `r14`, and ends with `rfeia sp!`, which loads the PC and CPSR together.
- The new-task stack mirrors that layout. From the top it holds three zero words, the initial status `0x1F` (System\
  mode, ARM state, IRQ and FIQ enabled, with bit 5 added for a Thumb entry address), the entry address, `r14` as the\
  task-exit routine, `r12` to `r1` as `0x12121212` down to `0x01010101`, the argument as `r0`, a zero nesting count,\
  and then the FPU state, which `configUSE_TASK_FPU_SUPPORT` sets. Value 0 (a build without `__ARM_FP`) adds no flag.\
  Value 1 adds a flag of zero, so the task starts without an FPU context. Value 2 adds 33 zeroed words for `FPSCR` and\
  `d0` to `d15`, then a flag of 1, so the task starts with one. The saved-register offsets differ between these three.

`FreeRTOS_SWI_Handler` runs `portSAVE_CONTEXT`, aligns `sp` to eight bytes, calls `vTaskSwitchContext`, and runs\
`portRESTORE_CONTEXT`, so every `swi` in this port is a yield. `FreeRTOS_IRQ_Handler` subtracts 4 from `lr`, pushes it\
and the SPSR, switches to Supervisor mode with `cps #0x13` so IRQs can nest, and pushes `r0` to `r4` and `r12`. It\
bumps `ulPortInterruptNesting`, reads `ICCIAR`, aligns `sp`, and calls `vApplicationIRQHandler`. It then masks IRQ,\
writes the acknowledged value to `ICCEOIR`, restores the nesting count, and returns with `movs pc, lr` when no switch\
is due. If `ulPortYieldRequired` is set at nesting zero, it clears the flag, unwinds to IRQ mode, and runs\
`portSAVE_CONTEXT` for the switch. The tick routine `FreeRTOS_Tick_Handler` raises the GIC mask to the API-call\
ceiling, calls `xTaskIncrementTick`, and sets `ulPortYieldRequired` when that returns true. The `ARM_CRx_No_GIC`\
variant keeps the save and restore shape with three differences. Its IRQ handler does not read `ICCIAR` before it calls\
`vApplicationIRQHandler`; afterwards it loads the EOI register address from the `ulICCEOIR` variable and writes to that\
address. Its save macro always pushes the FPU flag, with no `__ARM_FP` condition. When the task has an FPU context, the\
macro pushes `d0` to `d15`, then `d16` to `d31` if `configFPU_D32` is 1, and `FPSCR` last, so `FPSCR` sits at the lowest\
address of the block, where `ARM_CR5` puts it highest. Its `FreeRTOS_SVC_Handler` reads the SVC number from the\
instruction (testing the SPSR\
Thumb bit as above): 0 yields, and any other number calls `vApplicationSVCHandler`. The MPU variant `ARM_CRx_MPU` was\
not read.

### Zephyr

Read from Zephyr v4.5.0, `arch/arm/core/cortex_a_r/`. `z_arm_reset` carries the sequence in "Startup code". On a\
Cortex-R52 build it starts at a 32-byte boundary (the `RVBAR` rule) and, in Hyp mode, runs `eret` to EL1. The vector\
table puts `z_arm_svc` at 0x08, `z_arm_prefetch_abort` at 0x0C, `z_arm_data_abort` at 0x10, `_isr_wrapper` at 0x18, and\
`z_arm_nmi` at 0x1C for a build without `CONFIG_USE_SWITCH`. `z_arm_svc` reads the number from the SPSR Thumb bit, then\
the instruction: 0 is a context switch, 1 is IRQ offload, 2 is a kernel panic or oops, and 3 is a user-mode system\
call. These are the numbers the Cortex-M port also uses. RTX5 on the R profile was not read.

## Complete the reconstruction

Produce the table base and form (`SCTLR.V` or `VBAR`/`HVBAR`, or a VIC), the MPU region list with base, limit, and\
attributes, the TCM regions, the stack of each mode, and the entry stub if the core starts in Hyp mode. Name the core\
before naming a TCM register. For an RTOS, give the SVC numbers, the context layout, and the release or strings that\
identified it. Mark claims that rest on a vendor template and not on the binary.
