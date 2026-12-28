# Attributions

- Author: Joonas Onatsu
- License: `MIT`

## First-party Sources

### Arm: Procedure Call Standard for the Arm Architecture

- Source: <https://github.com/ARM-software/abi-aa/blob/main/aapcs32/aapcs32.rst>
- License: `CC-BY-SA-4.0 AND LicenseRef-Arm-Patent-License`
- Version: embedded release `2025Q4`, issued 23 January 2026

Informed independently expressed ABI interpretation guidance, including argument allocation, the soft-float and VFP\
calling variants, and platform-dependent register roles. The source adds a patent grant with defensive termination. No\
prose, tables, or artwork were copied or adapted.

### Arm: Run-time ABI for the Arm Architecture

- Source: <https://github.com/ARM-software/abi-aa/blob/main/rtabi32/rtabi32.rst>
- License: `CC-BY-SA-4.0 AND LicenseRef-Arm-Patent-License`
- Version: embedded release `2025Q4`, issued 23 January 2026

Informed the independently expressed catalog of `__aeabi_*` compiler-runtime helpers and their register conventions.\
The source adds a patent grant with defensive termination. No prose, tables, or artwork were copied or adapted.

### Arm: Cortex-A Series Programmer's Guide

- Source: <https://developer.arm.com/documentation/den0013/d>
- License: `LicenseRef-Proprietary`
- Version: DEN0013D (ID012214), version 4.0, issue D, 22 January 2014

Formerly supplied a distilled programmer-model reference; the current package replaces that expression with\
independently written analysis procedures. Its Linux SVC example corroborates the system-call number register. The\
guide requires prior written permission for reproduction; no guide prose or tables are carried.

### Arm: ARM Architecture Reference Manual, ARMv7-A and ARMv7-R edition

- Source: <https://developer.arm.com/documentation/ddi0406/latest>
- License: `LicenseRef-Proprietary`
- Version: DDI 0406C.c (ID051414) for the interworking guidance, DDI 0406C.d (ID040418) for the Cortex-R guidance

Its writes-to-PC rules and pseudocode in section A2.3 grounded the independently expressed guidance on which\
instructions interwork, in which state, and from which architecture version. Its exception-handling chapter, the PMSA\
system-register chapter, and the register summaries grounded the independently expressed ARMv7-R guidance: the exception\
base address and `SCTLR.V` and `SCTLR.VE`, the link-register offsets, and the MPU region registers and their CP15\
encodings. The manual requires prior written permission for reproduction; no prose, tables, or pseudocode are carried.

### Arm: ELF for the Arm Architecture

- Source: <https://github.com/ARM-software/abi-aa/blob/main/aaelf32/aaelf32.rst>
- License: `CC-BY-SA-4.0 AND LicenseRef-Arm-Patent-License`
- Version: embedded release `2025Q4`

Informed the independently expressed rule for reading the EABI version from the ELF header flags. No prose, tables, or\
artwork were copied or adapted.

### Arm: Armv7-M Architecture Reference Manual

- Source: <https://developer.arm.com/documentation/ddi0403/latest>
- License: `LicenseRef-Proprietary`
- Version: DDI 0403E.e (ID021621)

Grounded the independently expressed ARMv7-M exception-model guidance: the vector table layout, the stacked frames, the\
EXC_RETURN values, the stack pointers, the exception return addresses, the `BKPT` debug-event behaviour, and the system\
register addresses. The manual\
requires prior written permission for reproduction; no prose, tables, or pseudocode are carried.

### Arm: Armv6-M Architecture Reference Manual

- Source: <https://developer.arm.com/documentation/ddi0419/e>
- License: `LicenseRef-Proprietary`
- Version: DDI 0419E (ID070218)

Grounded the independently expressed ARMv6-M guidance: the exception numbers and vector table, the table alignment, the\
optional VTOR, the reset state of `lr`, the absent fault handlers and status registers, the `EXC_RETURN` values and\
return instructions, the stack alignment, the Thumb subset, the special registers, and the system register addresses.\
The manual requires prior written permission\
for reproduction; no prose, tables, or pseudocode are carried.

### Arm: Armv8-M Architecture Reference Manual

- Source: <https://developer.arm.com/documentation/ddi0553/bz>
- License: `LicenseRef-Proprietary`
- Version: DDI 0553B.z (ID06022026)

Grounded the independently expressed ARMv8-M guidance: the Baseline and Mainline differences, the exception numbers and\
the two vector tables, the `EXC_RETURN` and `FNC_RETURN` payload fields, the exception-return stack selection and\
unstacking rules, the stacked frame and the Additional state context with its integrity signature, the stack-limit and\
`_NS` special-register encodings, the `SG`, `BXNS`, and\
`BLXNS` encodings, and the PACBTI and low-overhead-loop instruction names and encodings. The manual requires prior\
written permission for reproduction; no prose, tables, or pseudocode are carried.

### Arm: Arm Architecture Reference Manual for R-profile AArch32 architecture

- Source: <https://developer.arm.com/documentation/ddi111353/aa>
- License: `LicenseRef-Proprietary`
- Version: DDI 111353 A.a, issued 9 July 2026, which replaces DDI 0568

Grounded the independently expressed ARMv8-R AArch32 guidance: the EL1 and EL2 vector tables, `VBAR`, `HVBAR`, and\
`RVBAR`, the reserved `SCTLR` bits, and the MPU register encodings and field layouts. The manual requires prior written\
permission for reproduction; no prose, tables, or pseudocode are carried.

### Arm: Cortex-M0 and Cortex-M0+ Devices Generic User Guides

- Source: <https://developer.arm.com/documentation/dui0497/a> and <https://developer.arm.com/documentation/dui0662/b>
- License: `LicenseRef-Proprietary`
- Version: DUI 0497A (ID112109) and DUI 0662B (ID011713)

Corroborated that the Cortex-M0 vector table is fixed at address zero and that the Cortex-M0+ has an optional VTOR. The\
guides require prior written permission for reproduction; no prose, tables, or figures are carried.

### Arm: Cortex-M23, Cortex-M33, Cortex-M55, and Cortex-M85 Technical Reference Manuals

- Source: <https://developer.arm.com/documentation/ddi0550/0200>, <https://developer.arm.com/documentation/100230/0100>,\
  <https://developer.arm.com/documentation/101051/0101>, and <https://developer.arm.com/documentation/101924/0101>
- License: `LicenseRef-Proprietary`
- Version: DDI 0550D (document ID DDI0550D_0200_en), 100230 issue 08 (100230_0100_08_en), 101051 issue 03\
  (101051_0101_03_en), and 101924 issue 07 (101924_0101_07_en)

Corroborated which architecture profile and optional extensions each core implements, the banked and configurable\
vector table bases of the Cortex-M33, and that PACBTI is a Cortex-M85 option. The manuals require prior written\
permission for reproduction; no prose, tables, or figures are carried.

### Arm: Cortex-R5 Technical Reference Manual

- Source: <https://developer.arm.com/documentation/ddi0460/d>
- License: `LicenseRef-Proprietary`
- Version: DDI 0460D (ID092411), revision r1p2

Grounded the independently expressed Cortex-R5 guidance: the VIC port and `SCTLR.VE`, the reset value of `SCTLR.V`, the\
TCM region registers and their reset pins, the ECC enable bits in `ACTLR`, and the redundant-CPU and split/lock\
configurations. The manual requires prior written permission for reproduction; no prose, tables, or figures are\
carried.

### Arm: Cortex-R52 Processor Technical Reference Manual

- Source: <https://developer.arm.com/documentation/100026/0104>
- License: `LicenseRef-Proprietary`
- Version: 100026 issue 01 (100026_0104_01_en)

Grounded the independently expressed Cortex-R52 guidance: the Hyp-mode boot and the entry to EL1, the `RVBAR` and\
`CFGVECTABLE` reset address, the EL1 and EL2 memory-attribute and direct MPU region registers with their encodings, the\
`HPRENR` enable bits, the TCM region registers, the TCM ECC initialisation rules, and the DCLS configuration. The\
manual requires prior written permission for reproduction; no prose, tables, or figures are carried.

### Arm: Arm C Language Extensions, Armv8-M Security Extensions (CMSE)

- Source: <https://github.com/ARM-software/acle>, `cmse/cmse.md`
- License: `CC-BY-SA-4.0 AND LicenseRef-Arm-Patent-License`
- Version: document version 1.4, tag `r2026Q1`, commit `c218a6b499897e70d88ceab7c6148d692541929f`

Informed the independently expressed description of entry functions and their two symbols, the address test that\
separates a generated veneer from an inline gateway, secure gateway veneers and their vector padding, the return and\
non-secure call sequences, and the import library. The source adds a patent grant with defensive\
termination. No prose, tables, or code were copied.

### Arm: Cortex-M4 Devices Generic User Guide

- Source: <https://developer.arm.com/documentation/dui0553/b>
- License: `LicenseRef-Proprietary`
- Version: DUI 0553B (ID012616)

Corroborated the vector table offsets, the reset location of the table, and the EXC_RETURN values. The guide requires\
prior written permission for reproduction; no prose, tables, or figures are carried.

### Arm: Semihosting for AArch32 and AArch64

- Source: <https://github.com/ARM-software/abi-aa/blob/main/semihosting/semihosting.rst>
- License: `CC-BY-SA-4.0 AND LicenseRef-Arm-Patent-License`
- Version: embedded release `2026Q3`, issued 3 November 2026, at commit `47ff1c95a125e34ada367b497684e5b3fd4670a9`

Informed the independently expressed description of the trap instructions, the register convention, the operation\
numbers and their parameter blocks, and the feature-reporting file. The source adds a patent grant with defensive\
termination. No prose, tables, or artwork were copied or adapted.

### Arm: CMSIS_6

- Source: <https://github.com/ARM-software/CMSIS_6>, `CMSIS/Core/Template/Device_M/Source/startup_Device.c`,\
  `CMSIS/Core/Include/m-profile/cmsis_gcc_m.h`, and the `startup_ARMCM0.c`, `startup_ARMCM23.c`, and\
  `startup_ARMCM33.c` files under `CMSIS/CoreValidation/Layer/Target/`
- License: `Apache-2.0`
- Version: tag `v6.4.0`, commit `af1b110e46a1720349f6f125e386e126767699bd`

Informed the independently expressed description of a CMSIS reset handler and its copy and zero tables, the vector\
table slots of the ARMv6-M and ARMv8-M example devices, the Secure startup that sets the stack limits and the stack\
seal, and the `_NS` special-register accessors. No code or prose is copied.

### Arm: CMSIS-RTX

- Source: <https://github.com/ARM-software/CMSIS-RTX>, `Source/GCC/irq_armv7m.S`, `Source/GCC/irq_armv6m.S`,\
  `Source/GCC/irq_armv8mbl.S`, `Source/GCC/irq_armv8mml.S`, and `Source/rtx_core_cm.h`
- License: `Apache-2.0`
- Version: tag `v5.9.1`, commit `b566de42a5bf77d8b080f521cefc38ec7c45a3cc`

Informed the independently expressed description of the RTX5 SVC, PendSV, and SysTick handlers and its SVC calling\
convention, and how the ARMv6-M and ARMv8-M variants select the stack, rebuild `EXC_RETURN`, and store its low byte in\
the thread control block. No code or prose is copied.

### FreeRTOS: FreeRTOS-Kernel

- Source: <https://github.com/FreeRTOS/FreeRTOS-Kernel>, `portable/GCC/ARM_CM4F/port.c`,\
  `portable/GCC/ARM_CM4_MPU/port.c`, the `port.c`, `portasm.c`, and `portmacro.h` files of `portable/GCC/ARM_CM0`, the\
  `non_secure` and `secure` sources of `portable/GCC/ARM_CM23` and `ARM_CM33`, `portable/GCC/ARM_CM33_NTZ`, and\
  `portable/GCC/ARM_CR5` and `ARM_CRx_No_GIC`, and their `portmacro.h` headers
- License: `MIT`
- Version: tag `V11.3.3`, commit `89592801dd8b73329a7583719b7e3567b50910e5`

Informed the independently expressed description of the FreeRTOS Cortex-M scheduler start, SVC, PendSV, and SysTick\
code, the initial task stack frame, and the MPU port's SVC numbers. For the ARMv6-M, ARMv8-M, and Cortex-R ports it\
informed the SVC numbers, the saved `EXC_RETURN` and stack-limit words, the per-configuration initial task contexts,\
the secure context calls, and the interrupt controller context save and restore. No code or prose is copied.

### Zephyr Project: Zephyr

- Source: <https://github.com/zephyrproject-rtos/zephyr>, `arch/arm/core/cortex_m/`, `arch/arm/core/cortex_a_r/`, and\
  `include/zephyr/arch/arm/syscall.h`
- License: `Apache-2.0`
- Version: tag `v4.5.0`, commit `41d10b59730406bbab4ca9f1fbbe9e96aafb4966`

Informed the independently expressed description of the Zephyr Cortex-M reset path, vector table, SVC numbers, PendSV\
switch, and semihosting trap, including the slots and masking that differ between ARMv6-M and ARMv8-M. For the R\
profile it informed the vector table, the reset and Hyp-to-EL1 path, the exception entry and exit, and the SVC numbers.\
No code or prose is copied.

### Trusted Firmware: Trusted Firmware-M

- Source: <https://github.com/TrustedFirmware-M/trusted-firmware-m>, `secure_fw/spm/core/`,\
  `secure_fw/partitions/ns_agent_tz/`, `secure_fw/spm/include/interface/svc_num.h`, and `interface/`
- License: `BSD-3-Clause`
- Version: tag `TF-Mv2.3.1`, commit `0b40d7806136baadf489febf8e2f91bf87aca63d`

Informed the independently expressed description of the Secure firmware of an ARMv8-M part: the SVC number bit field\
and the PSA call numbers, the Armv8.0-M assembly veneers that check the stack seal and the C veneers of later\
architectures, the context switch that saves `r4` to `r11`, and the jump into Non-secure code. No code or prose is\
copied.

### Linux kernel: ARM system-call entry

- Source: <https://github.com/torvalds/linux>, `arch/arm/kernel/entry-common.S`, `arch/arm/kernel/traps.c`, the ARM\
  `asm/unistd.h` header, and the arm64 compat system-call code
- License: `GPL-2.0-only AND GPL-2.0-only WITH Linux-syscall-note`
- Version: tags `v3.0`, `v3.18`, `v4.0`–`v4.4`, `v4.9`, `v4.14`–`v4.19`, `v5.4`, `v5.10`, `v5.15`, `v6.1`, and commit\
  `65ba8f34ec886ec72b2c07ddc8cf3d815c32869d`

Informed the independently expressed system-call convention: the EABI and OABI number encodings, argument and result\
registers, the ARM-private calls and the kernel versions that provide them, and the arm64 compat limits. The\
user-space `asm/unistd.h` header carries the syscall note. No code or prose is copied.

### Linux man-pages: syscall(2)

- Source: <https://git.kernel.org/pub/scm/docs/man-pages/man-pages.git/tree/man/man2/syscall.2>
- License: `BSD-4-Clause-UC`
- Version: read 2026-10-28

Informed the even-register-pair rule for 64-bit system-call arguments under EABI. No prose is copied.

### National Security Agency: Ghidra

- Source: <https://github.com/NationalSecurityAgency/ghidra>, the ARM and Thumb SLEIGH instruction definitions and\
  `ResolveX86orX64LinuxSyscallsScript.java`; the GhidraClass advanced course on improving decompilation
- License: `Apache-2.0`
- Version: `Ghidra_12.2_build` for the source files, Ghidra 12.1.4 for the course

Informed the description of how Ghidra renders `svc` and its documented repair for system-call sites. No code or prose\
is copied.

## Third-party Sources

### mohitmishra786: low-level-dev-skills

- Source: <https://github.com/mohitmishra786/low-level-dev-skills/tree/bdc58472fa9f309ed1b3f7d985a0d8e9bd8f4608>,\
  `skills/low-level-programming/assembly-arm/SKILL.md`
- License: `MIT`
- Version: commit `bdc58472fa9f309ed1b3f7d985a0d8e9bd8f4608`

Supplied the original workflow structure linking disassembly, register interpretation, calling conventions, and frame\
recovery. Its concrete examples concern AArch64; this package's AArch32 guidance is independently written. The upstream\
notice accompanies the package in `LICENSE.upstream`.

### Ye, Zhang, Shi, Aafer, and Zhang: D-ARM

- Source: "D-ARM: Disassembling ARM Binaries by Lightweight Superset Instruction Interpretation and Graph Modeling",\
  IEEE Symposium on Security and Privacy 2023, <https://doi.org/10.1109/SP46215.2023.10179307>
- License: `LicenseRef-No-License-Declared`
- Version: author-hosted PDF, <https://qingkaishi.github.io/public_pdfs/SP23DARM.pdf>, read 2026-10-28

Informed the independently expressed guidance that ARM and Thumb state carries along fall-through, that an interworking\
target can pass through memory, and that a wrong-mode decode does not resynchronise. No prose, figures, or tables are\
copied.

### Advanced Micro Devices: embeddedsw

- Source: <https://github.com/Xilinx/embeddedsw>, `lib/bsp/standalone/src/arm/cortexr5/gcc/asm_vectors.S`, `boot.S`,\
  `cpu_init.S`, and `xil-crt0.S`
- License: `MIT`
- Version: tag `xilinx_v2026.2`, commit `2cb143858a0140d616252fe3ca6b53c70871a843`

Informed the independently expressed description of a vendor Cortex-R5 startup: the vector table of `ldr pc` slots, the\
IRQ context save, the TCM and ECC setup, the `SCTLR` value, and the core and mode checks. Each file carries an MIT\
SPDX identifier. No code or prose is copied.

### STMicroelectronics: cmsis-device-f4

- Source: <https://github.com/STMicroelectronics/cmsis-device-f4>, `Source/Templates/gcc/startup_stm32f407xx.s` and\
  `Source/Templates/system_stm32f4xx.c`
- License: `Apache-2.0`
- Version: commit `8c79dcf2f1d866d139a5d66240083ae6194b6dd1`

Informed the independently expressed description of a GCC startup sequence for an STM32 part, its data copy and bss\
zeroing loops, and the vector table and CPACR writes in `SystemInit`. The loop example in the reference is written\
afresh. No code or prose is copied.

### University of Washington CSE469 materials: ARMv7 Quick Reference

- Source: <https://courses.cs.washington.edu/courses/cse469/20wi/armv7.pdf>
- License: `LicenseRef-Unspecified`
- Version: embedded ARMv7 version 8

Formerly supplied a distilled instruction reference; the current package replaces that expression with independently\
written interpretation guidance. The publication supplies no verified redistribution grant, so its prose and tables are\
not copied.
