# Attributions

- Author: Joonas Onatsu
- License: `MIT`

## First-party Sources

### Arm: Arm Architecture Reference Manual for A-profile architecture

- Source: <https://developer.arm.com/documentation/ddi0487/latest>
- License: `LicenseRef-Proprietary`
- Version: DDI 0487 issue M.d, 30 September 2026

Grounded the instruction semantics and aliases, the register and exception model, the vector offsets, the `ESR_ELx`,\
`SPSR_ELx`, `SCTLR_EL1`, `TCR_EL1`, `MAIR_EL1`, and `HCR_EL2` fields, the system-register encodings, and the\
pointer-authentication, branch-target compatibility, and memory-tagging behavior. The manual is proprietary and its\
text is not reproduced; its facts are independently expressed.

### Arm: Procedure Call Standard for the Arm 64-bit Architecture

- Source: <https://github.com/ARM-software/abi-aa/blob/47ff1c95a125e34ada367b497684e5b3fd4670a9/aapcs64/aapcs64.rst>
- License: `CC-BY-SA-4.0 AND LicenseRef-Arm-Patent-License`
- Version: commit `47ff1c95a125e34ada367b497684e5b3fd4670a9`, embedded release `2026Q3`, issued 3 November 2026

Grounded the register roles, the argument and result allocation rules, homogeneous aggregates, the frame record, the\
stack alignment rules, and the variadic `va_list` layout and `va_arg` algorithm. The source adds a patent grant with\
defensive termination. No prose, tables, or artwork were copied or adapted.

### Arm: ELF for the Arm 64-bit Architecture

- Source: <https://github.com/ARM-software/abi-aa/blob/47ff1c95a125e34ada367b497684e5b3fd4670a9/aaelf64/aaelf64.rst>
- License: `CC-BY-SA-4.0 AND LicenseRef-Arm-Patent-License`
- Version: commit `47ff1c95a125e34ada367b497684e5b3fd4670a9`

Grounded the `adrp` pair idioms, the relaxation of a GOT pair into a direct pair, and the branch-target and\
pointer-authentication ELF properties. No prose or code was copied or adapted.

### Arm: SMC Calling Convention

- Source: <https://developer.arm.com/documentation/den0028/latest>
- License: `LicenseRef-Proprietary`
- Version: DEN0028 version 1.7-EAC1 (issue H EAC1), 15 November 2026

Grounded the function identifier bit layout, the owning-entity numbers, the register conventions, the reserved\
subranges, and the Arm Architecture call identifiers. No prose or tables are reproduced.

### Arm: Arm Power State Coordination Interface

- Source: <https://developer.arm.com/documentation/den0022/latest>
- License: `LicenseRef-Proprietary`
- Version: DEN0022F.b, version 1.3 issue F.b

Grounded the PSCI function identifiers, the return codes, the `CPU_ON` parameters, and the state of a core after\
`CPU_ON`. No prose or tables are reproduced.

### Arm: Learn the Architecture, Booting the Cortex-R82 Guide

- Source: <https://developer.arm.com/documentation/109917/0002/About-boot>
- License: `LicenseRef-Proprietary`
- Version: document 109917 version 0002, covering Cortex-R82 r1p1, read 2026-12-04

Grounded the profile boundary: the Cortex-R82 runs in a single Security state, uses an MPU at EL2, and uses an MPU or\
an MMU at EL1. No prose is copied.

### Linux kernel: arm64 boot, system-call, and exception code

- Source: <https://github.com/torvalds/linux>, `include/uapi/asm-generic/unistd.h`, `scripts/syscall.tbl`,\
  `arch/arm64/kernel/head.S`, `arch/arm64/kernel/entry.S`, `arch/arm64/kernel/syscall.c`,\
  `arch/arm64/kernel/smccc-call.S`, `arch/arm64/kernel/vdso/`, `arch/arm64/kernel/hyp-stub.S`, `arch/arm64/mm/proc.S`,\
  `arch/arm64/include/asm/`, `include/uapi/linux/psci.h`, and `Documentation/arch/arm64/`
- License: `GPL-2.0-only AND GPL-2.0-only WITH Linux-syscall-note`
- Version: tag `v7.3`, commit `c03c1a14507dfaf8b856c2608f9ac216021fc222`

Grounded the system-call numbers and register convention, the arm64 absence of legacy calls, the vDSO symbols, the\
Image header and entry conditions, the early boot and MMU-enable sequence, the vector table shape, the SMCCC call\
wrapper, and the pointer-authentication and memory-tagging behavior. The user-space headers carry the syscall note. No\
code or prose is copied.

### Linux man-pages: syscall(2)

- Source: <https://git.kernel.org/pub/scm/docs/man-pages/man-pages.git/tree/man/man2/syscall.2>
- License: `BSD-4-Clause-UC`
- Version: read 2026-12-04

Grounded the arm64 row of the system-call instruction and register table. No prose is copied.

### Arm: Trusted Firmware-A

- Source: <https://github.com/ARM-software/arm-trusted-firmware>, `docs/design/firmware-design.rst`, `bl1/`, `bl2/`,\
  `bl31/`, `common/runtime_svc.c`, `include/lib/smccc.h`, `include/arch/aarch64/`, `Makefile`
- License: `BSD-3-Clause`
- Version: tag `v2.16.0`, commit `87cc230066271910096e025cf07376dba6c361d8`

Grounded the boot-stage roles and entry conditions, the BL2-to-BL1 call, BL2 at EL3, the `entry_point_info` handover,\
the runtime vector shape, and the SMC dispatch and unknown-call behavior. No code or prose is copied.

### Das U-Boot

- Source: <https://github.com/u-boot/u-boot>, `arch/arm/cpu/armv8/start.S`, `arch/arm/cpu/armv8/transition.S`,\
  `arch/arm/cpu/armv8/exceptions.S`, `arch/arm/lib/bootm.c`, `arch/arm/include/asm/macro.h`
- License: `GPL-2.0-or-later`
- Version: tag `v2026.10`, commit `5508406582f6f7120dce0c4b3059819a41788db2`

Grounded the reset sequence, the exception-level switch idiom, the vector table shape, and the hand-over to the Linux\
kernel. No code or prose is copied.

### LLVM Project: ShadowCallStack

- Source: <https://github.com/llvm/llvm-project/blob/llvmorg-23.1.7/clang/docs/ShadowCallStack.md>
- License: `Apache-2.0 WITH LLVM-exception`
- Version: tag `llvmorg-23.1.7`, commit `6532c21545b74e8dbc62183785d397da73e2442e`

Grounded the use of `x18` as the shadow stack pointer and the instruction pair that pushes and pops the return address.\
No prose is copied.

### Apple: Writing ARM64 code for Apple platforms

- Source: <https://developer.apple.com/documentation/xcode/writing-arm64-code-for-apple-platforms>
- License: `LicenseRef-Unspecified`
- Version: page last modified 8 October 2026 per its server header, read 2026-12-04

Informed the independently expressed list of Apple differences from AAPCS64. The page supplies no verified\
redistribution grant, so no prose is copied.

### Microsoft: Overview of ARM64 ABI conventions

- Source: <https://learn.microsoft.com/en-us/cpp/build/arm64-windows-abi-conventions>
- License: `LicenseRef-Unspecified`
- Version: read 2026-12-04

Informed the independently expressed notes on `x18`, variadic calls, and `__chkstk` on Windows. The page supplies no\
verified redistribution grant, so no prose is copied.
