# Privileged code and bare-metal firmware

Use this reference for A-profile code at EL1, EL2, or EL3, and for A-profile boot code that runs before an operating\
system. Identify the profile and the execution state before you apply it. An Armv8-R AArch64 core such as the\
Cortex-R82 runs in a single Security state, uses an MPU at EL2, and uses an MPU or an MMU at EL1, so the\
Security-state, EL3, TF-A, and early-MMU sections below need that core's own documentation. Facts come from the Arm\
Architecture Reference Manual for A-profile (DDI 0487 issue M.d), the SMC Calling Convention (DEN0028 1.7-EAC1), PSCI\
(DEN0022 1.3 issue F.b), Trusted Firmware-A (TF-A) `v2.16.0`, Linux `v7.3`, and U-Boot `v2026.10`. Register field\
positions are for the AArch64 registers named; confirm any other register in the manual.

## Contents

- Exception levels and Security states
- Find the exception level of a piece of code
- Exception vectors and entry
- Decode ESR_ELx, SPSR_ELx, and ERET
- System registers as a disassembler prints them
- Early MMU setup
- SMC and HVC calls
- PSCI function IDs
- TF-A boot stages
- Linux boot header and U-Boot hand-over

## Exception levels and Security states

EL0 is the lowest level and EL3 the highest. EL0 runs applications, EL1 an operating system kernel, EL2 a hypervisor,\
and EL3 the secure monitor. EL2 and EL3 are optional unless Realm Management Extension support exists. An exception\
cannot enter EL0, and it never enters a lower level. Only taking an exception, returning from one, reset, or debug\
actions change the level. If a level runs AArch32, every lower level does too.

The Security states are Secure, Non-secure, and, with the Realm Management Extension, Realm and Root. EL3 is Secure\
without that extension and Root with it. `SCR_EL3.NS` (bit 0) and `SCR_EL3.NSE` (bit 62) select the state of EL2 and\
below. Two views of the same memory address can name different physical address spaces, so label each address with its\
state.

## Find the exception level of a piece of code

- An access to an `_el1`, `_el2`, or `_el3` register shows the code runs at that level or higher. Accessing an `_el3`\
  register from EL1 or EL2 is undefined.
- `mrs xN, CurrentEL` puts the level in bits 3:2, so the value is 0x4 for EL1, 0x8 for EL2, and 0xC for EL3. The\
  sequence `mrs x1, CurrentEL; cmp x1, #8; b.eq` selects EL2 code, and U-Boot's `switch_el` macro branches on `#0x8`\
  with `b.gt`, `b.eq`, and `b.lt` to reach its EL3, EL2, and EL1 paths.
- With virtualization host support (FEAT_VHE) and `HCR_EL2.E2H` set, EL2 code that names an `_el1` register reaches the\
  `_el2` register. The `_el12` names then reach the real EL1 register. Seeing `_el12` names marks a host kernel running\
  at EL2.

## Exception vectors and entry

`VBAR_ELx` holds the vector base address, with bits 10:0 reserved as zero. The table is 16 entries of 0x80 bytes each,\
so it is 0x800 bytes and 2 KiB aligned. Disassembly shows `.align 11` for the table and `.align 7` for each entry, and\
a raw image shows sixteen 128-byte slots that mostly hold a branch to a handler.

| Taken from | Synchronous | IRQ or vIRQ | FIQ or vFIQ | SError |
| -- | -- | -- | -- | -- |
| Current level, `SP_EL0` in use | 0x000 | 0x080 | 0x100 | 0x180 |
| Current level, `SP_ELx` in use | 0x200 | 0x280 | 0x300 | 0x380 |
| Lower level using AArch64 | 0x400 | 0x480 | 0x500 | 0x580 |
| Lower level using AArch32 | 0x600 | 0x680 | 0x700 | 0x780 |

The two current-level rows are the EL1t and EL1h style names that Linux and TF-A use (`t` for `SP_EL0`, `h` for\
`SP_ELx`). A synchronous External abort uses the SError column when `EASE` is set, so check that bit before trusting\
the slot. Offset 0x400 is where an `svc` from EL0 lands at EL1, and where an `smc` from a lower AArch64 level lands at\
EL3. The `smc` case holds only when no trap intervenes: with `HCR_EL2.TSC` set, an `smc` at EL1 traps to EL2 and lands\
in the EL2 table instead.

On entry to an AArch64 level the hardware does the following:

- Writes the old `PSTATE` to `SPSR_ELx` and the return address to `ELR_ELx`.
- Writes `ESR_ELx` for a synchronous exception or an SError, and `FAR_ELx` for an instruction abort, data abort, PC\
  alignment fault, or watchpoint.
- Sets the `D`, `A`, `I`, and `F` mask bits and selects `SP_ELx`, so the handler starts with interrupts masked on its\
  own stack.

The return address is the following instruction for `svc`, `hvc`, and `smc`, the faulting instruction for other\
synchronous exceptions, and the next instruction for an interrupt. An unmodified `ELR_ELx` therefore resumes after a\
call instruction and retries a fault.

A first-level handler typically pushes register pairs with `stp x29, x30, [sp, #-16]!`, reads `esr_elN`, extracts the\
class with `ubfx x, x, #26, #6`, compares it against the table below, and ends with `eret`. U-Boot's vectors show this\
shape.

## Decode ESR_ELx, SPSR_ELx, and ERET

`ESR_ELx` holds the class `EC` in bits 31:26, the instruction length `IL` in bit 25, and the syndrome `ISS` in bits\
24:0. The class values below are the binary values in the manual written as hex.

| EC | Cause | EC | Cause |
| -- | -- | -- | -- |
| 0x00 | Unknown reason, including `udf` | 0x18 | Trapped `msr`, `mrs`, or system instruction |
| 0x01 | Trapped `wfi` or `wfe` | 0x19 | Trapped SVE access |
| 0x07 | Trapped floating-point or Advanced SIMD access | 0x1C | Pointer authentication failure |
| 0x0D | Branch target exception (BTI) | 0x20 | Instruction abort from a lower level |
| 0x0E | Illegal execution state | 0x21 | Instruction abort at the same level |
| 0x11 | `svc` from AArch32 | 0x22 | PC alignment fault |
| 0x12 | `hvc` from AArch32 | 0x24 | Data abort from a lower level |
| 0x13 | `smc` from AArch32 | 0x25 | Data abort at the same level |
| 0x15 | `svc` from AArch64 | 0x26 | SP alignment fault |
| 0x16 | `hvc` from AArch64 | 0x2F | SError |
| 0x17 | `smc` from AArch64 | 0x3C | `brk` |

For `svc` and `hvc` the `ISS` carries the 16-bit immediate in bits 15:0. For a data abort, bit 6 is `WnR` (set for a\
write) and bits 5:0 are `DFSC`. The fault status values are `0b0001LL` for a translation fault, `0b0010LL` for an\
access flag fault, and `0b0011LL` for a permission fault, where `LL` is the table level. `0b010000` is a synchronous\
External abort, `0b010001` is a tag check fault, and `0b100001` is an alignment fault. A fault address is in\
`FAR_ELx`, but check that it is valid before you use it. For a synchronous External abort other than one on a\
translation table walk (status `0b010000`), `ISS` bit 10 is `FnV`, and when it is set `FAR_ELx` holds an unknown value.\
When address tagging is enabled for the access, bits 63:56 of `FAR_ELx` are also unknown.

`SPSR_ELx` bits 31:28 are `N`, `Z`, `C`, `V`. Bits 9:6 are `D`, `A`, `I`, `F`, bit 4 is 0 for AArch64, and bits 3:0 are\
the mode:

| Mode value | Level and stack pointer | Mode value | Level and stack pointer |
| -- | -- | -- | -- |
| 0x0 | EL0t | 0x9 | EL2h |
| 0x4 | EL1t | 0xC | EL3t |
| 0x5 | EL1h | 0xD | EL3h |
| 0x8 | EL2t |  |  |

A saved value of 0x3C5 therefore means all four masks set and EL1h. The value 0x3C9 means EL2h and 0x3CD means EL3h.\
The `msr daifset, #imm` and `msr daifclr, #imm` instructions take a 4-bit mask in the order `D`, `A`, `I`, `F` (8, 4,\
2, 1), so `msr daifclr, #0x4` unmasks SError.

`eret` restores `PSTATE` from `SPSR_ELx` and branches to `ELR_ELx` for the current level. It is undefined at EL0. Level\
changes during boot are the sequence `msr elr_elN, x; msr spsr_elN, x; eret`, which enters a lower level at a chosen\
address with a chosen state.

## System registers as a disassembler prints them

A tool without the register name prints `S<op0>_<op1>_C<n>_C<m>_<op2>`, such as `S3_0_C1_C0_0`. Decode it with this\
table, which converts the manual's binary encodings to decimal. All use `op0` 3.

| Register | `op1_Cn_Cm_op2` | Register | `op1_Cn_Cm_op2` |
| -- | -- | -- | -- |
| `SCTLR_EL1` | 0_C1_C0_0 | `ESR_EL1` | 0_C5_C2_0 |
| `SCTLR_EL2` | 4_C1_C0_0 | `ESR_EL2` | 4_C5_C2_0 |
| `SCTLR_EL3` | 6_C1_C0_0 | `ESR_EL3` | 6_C5_C2_0 |
| `VBAR_EL1` | 0_C12_C0_0 | `FAR_EL1` | 0_C6_C0_0 |
| `VBAR_EL2` | 4_C12_C0_0 | `SPSR_EL1` | 0_C4_C0_0 |
| `VBAR_EL3` | 6_C12_C0_0 | `ELR_EL1` | 0_C4_C0_1 |
| `TTBR0_EL1` | 0_C2_C0_0 | `CurrentEL` | 0_C4_C2_2 |
| `TTBR1_EL1` | 0_C2_C0_1 | `SPSel` | 0_C4_C2_0 |
| `TCR_EL1` | 0_C2_C0_2 | `SP_EL0` | 0_C4_C1_0 |
| `MAIR_EL1` | 0_C10_C2_0 | `DAIF` | 3_C4_C2_1 |
| `SCR_EL3` | 6_C1_C1_0 | `NZCV` | 3_C4_C2_0 |
| `HCR_EL2` | 4_C1_C1_0 | `TPIDR_EL0` | 3_C13_C0_2 |
| `MIDR_EL1` | 0_C0_C0_0 | `TPIDR_EL1` | 0_C13_C0_4 |
| `MPIDR_EL1` | 0_C0_C0_5 |  |  |

`TPIDR_EL0` is a software thread identifier register, and thread-local access code usually treats it as the thread pointer.

Key fields, with their bit positions:

| Register | Fields |
| -- | -- |
| `SCTLR_EL1` | `M` 0 (stage 1 MMU), `A` 1 (alignment check), `C` 2 (data cache), `SA` 3, `I` 12 (instruction cache), `WXN` 19, `EE` 25, `EnIA` 31, `EnIB` 30, `EnDA` 27, `EnDB` 13, `BT0` 35, `BT1` 36 |
| `TCR_EL1` | `T0SZ` 5:0, `EPD0` 7, `IRGN0` 9:8, `ORGN0` 11:10, `SH0` 13:12, `TG0` 15:14, `T1SZ` 21:16, `A1` 22, `EPD1` 23, `IRGN1` 25:24, `ORGN1` 27:26, `SH1` 29:28, `TG1` 31:30, `IPS` 34:32, `TBI0` 37, `TBI1` 38 |
| `TTBR0_EL1` | `ASID` 63:48, table base address in bits 47:5 for the common layout, `CnP` 0 |
| `SCR_EL3` | `NS` 0, `SMD` 7 (disable `smc`), `HCE` 8 (enable `hvc`), `RW` 10, `NSE` 62 |
| `HCR_EL2` | `TGE` 27, `HCD` 29, `RW` 31, `E2H` 34 |

`TTBR0_EL1` covers a region of 2 to the power of (64 minus `T0SZ`) bytes. `TG0` values 0b00, 0b01, 0b10 mean 4 KiB, 64\
KiB, 16 KiB granules, and `TG1` values 0b10, 0b11, 0b01 mean 4 KiB, 64 KiB, 16 KiB. `MAIR_EL1` holds eight attribute\
bytes, `Attr0` in the lowest byte, and a descriptor selects one by index. Byte 0x00 is Device-nGnRnE, 0x04 is\
Device-nGnRE, 0x44 is Normal non-cacheable, and 0xFF is Normal write-back with read and write allocation.

## Early MMU setup

Before `SCTLR_ELx.M` is set the code runs at physical addresses, so it reaches its own data only through PC-relative\
`adrp` and `adr`. After the write it runs at virtual addresses, and a mapping that covers the running code must already\
exist or the next fetch faults. The Linux `v7.3` boot path shows the usual order:

1. Invalidate the local TLB (`tlbi vmalle1`) and `dsb nsh`.
2. Write `MAIR_EL1` and `TCR_EL1`.
3. Write `TTBR0_EL1` and `TTBR1_EL1` with the table base addresses.
4. Write `SCTLR_EL1` with `M` set, then `isb`, then `ic iallu`, `dsb nsh`, and `isb`.

The code that executes step 4 lies in an identity-mapped section, which Linux places in `.idmap.text`. Label every\
address as physical, intermediate physical, or virtual, because a pointer in a register means different things before\
and after step 4.

## SMC and HVC calls

The SMC Calling Convention (SMCCC) carries a function identifier (FID) in `w0`. The immediate of `smc` and `hvc` is\
zero in every conforming call. Arguments are `x1`-`x17` for the 64-bit convention and `w1`-`w7` for the 32-bit one, and\
results return in `x0`-`x17` or `w0`-`w7`. The callee keeps `x18`-`x30` and the stack pointers. Vector and\
floating-point registers carry no arguments. An unknown FID returns -1 in `w0` or `x0`.

| FID bits | Meaning |
| -- | -- |
| 31 | 1 for a fast call, 0 for a yielding call |
| 30 | 0 for the 32-bit convention, 1 for the 64-bit convention |
| 29:24 | Owning entity number |
| 23:17 | Must be zero for a fast call |
| 16 | Hint that no SVE state is live (SMCCC 1.3 and later) |
| 15:0 | Function number |

Owning entity numbers: 0 Arm Architecture, 1 CPU, 2 SiP (silicon provider), 3 OEM, 4 Standard Secure, 5 Standard\
Hypervisor, 6 Vendor Hypervisor, 7 Vendor EL3 Monitor, 48-49 Trusted Applications, 50-63 Trusted OS. A call from\
`0x84000000` up to `0x8400FFFF` is a 32-bit Standard Secure call, and `0xC4000000` up to `0xC400FFFF` is its 64-bit\
twin. Within 0x84000000-0x8400001F sit the PSCI calls, 0x20-0x3F SDEI, 0x40-0x4F management mode, 0x50-0x5F TRNG,\
0x60-0xEF FF-A, and 0xF0-0x10F errata firmware. Compilers build an FID with `mov w0, #lo` then `movk w0, #hi, lsl #16`,\
or load it from a literal.

The Arm Architecture calls are `SMCCC_VERSION` 0x80000000 (returns major in bits 30:16 and minor in bits 15:0),\
`SMCCC_ARCH_FEATURES` 0x80000001, `SMCCC_ARCH_SOC_ID` 0x80000002 or 0xC0000002, `SMCCC_ARCH_WORKAROUND_1` 0x80008000,\
`_2` 0x80007FFF, `_3` 0x80003FFF, `_4` 0x80000004, and `SMCCC_ARCH_FEATURE_AVAILABILITY` 0xC0000003. The four\
`WORKAROUND` calls mitigate speculation vulnerabilities. An `smc` or `hvc` with one of those IDs is a mitigation hook,\
not a service request.

Recognize the two sides of a call:

- **Caller (EL1 or EL2).** Code loads `x0` with an FID and `x1`-`x3` with arguments, runs `smc #0` or `hvc #0`, and\
  stores `x0`-`x3` into a result structure. Linux's `__arm_smccc_smc` wrapper runs `smc #0` and then does the stores.
- **Handler (EL3).** The slot at `VBAR_EL3` + 0x400 serves a lower AArch64 level and compares `EC` with 0x17. The slot\
  at +0x600 serves a lower AArch32 level and compares it with 0x13. TF-A checks both values in its shared exception\
  code. The handler reads `esr_el3`, saves general registers, tests FID bit 31 and the owning-entity bits, picks a\
  service, calls it, writes results to the saved `x0`-`x3`, and ends with `eret`. TF-A treats a fast FID with non-zero\
  bits 23:17 as unknown, then returns -1 in `x0`. The `eret` goes back to the instruction after the `smc`.

## PSCI function IDs

The Power State Coordination Interface rides on SMCCC calls in the Standard Secure range. Each ID below is the 32-bit\
value. Functions marked 64 also have a 64-bit twin with bit 30 set, such as `CPU_ON` 0xC4000003.

| ID | Function | ID | Function |
| -- | -- | -- | -- |
| 0x84000000 | `PSCI_VERSION` | 0x8400000C | `CPU_DEFAULT_SUSPEND` (64) |
| 0x84000001 | `CPU_SUSPEND` (64) | 0x8400000D | `NODE_HW_STATE` (64) |
| 0x84000002 | `CPU_OFF` | 0x8400000E | `SYSTEM_SUSPEND` (64) |
| 0x84000003 | `CPU_ON` (64) | 0x8400000F | `PSCI_SET_SUSPEND_MODE` |
| 0x84000004 | `AFFINITY_INFO` (64) | 0x84000010 | `PSCI_STAT_RESIDENCY` (64) |
| 0x84000005 | `MIGRATE` (64) | 0x84000011 | `PSCI_STAT_COUNT` (64) |
| 0x84000006 | `MIGRATE_INFO_TYPE` | 0x84000012 | `SYSTEM_RESET2` (64) |
| 0x84000007 | `MIGRATE_INFO_UP_CPU` (64) | 0x84000013 | `MEM_PROTECT` |
| 0x84000008 | `SYSTEM_OFF` | 0x84000014 | `MEM_PROTECT_CHECK_RANGE` (64) |
| 0x84000009 | `SYSTEM_RESET` | 0x84000015 | `SYSTEM_OFF2` (64) |
| 0x8400000A | `PSCI_FEATURES` |  |  |
| 0x8400000B | `CPU_FREEZE` |  |  |

Return codes: 0 success, -1 not supported, -2 invalid parameters, -3 denied, -4 already on, -5 on pending, -6 internal\
failure, -7 not present, -8 disabled, -9 invalid address. `PSCI_VERSION` returns the major number in bits 30:16 and the\
minor in bits 15:0. `CPU_ON` takes the target's affinity fields (the `MPIDR` layout) in `x1`, a physical entry-point\
address in `x2`, and a context value in `x3`. The new core starts at the entry point with the context value in `x0`,\
with the MMU and data cache off, and at the highest implemented Non-secure level, which is EL2 if `hvc` is enabled and\
EL1 otherwise.

## TF-A boot stages

Trusted Firmware-A splits a cold boot into stages. Each stage looks different in a disassembly, and a stage's role\
follows from the level it runs at and the registers it hands on.

| Stage | Runs at | Recognition |
| -- | -- | -- |
| BL1 | EL3, from ROM | Reset entry, cold or warm boot choice, simple vectors that report an exception code in `x0`, loads BL2, then enters Secure EL1. Later it services an `smc` from BL2 |
| BL2 | Secure EL1, or EL3 when built to run there (`BL2_RUNS_AT_EL3`) | Loads BL31, BL32, and BL33 images. At Secure EL1 it ends with an `smc` whose `x0` is 4 and `x1` points to an entry-point record. At EL3 it jumps to the next image directly, with no `smc` |
| BL31 | EL3, stays resident | `bl31_entrypoint`, then `bl31_main`, then `el3_exit`. Installs the runtime vectors and runs PSCI and SMC services |
| BL32 | Secure EL1 | Optional trusted OS, started from BL31 through a dispatcher, called by SMC afterward |
| BL33 | EL2 if present, else EL1 | Normal-world firmware or bootloader, such as U-Boot, entered by `eret` from BL31 |

BL1's cold-boot code decides cold or warm boot from a platform function, parks secondary cores, and prints the string\
"Booting Trusted Firmware". The BL2-to-BL1 call is a private convention, not an SMCCC FID: `x0` is 4. BL1 then turns\
off the MMU, flushes caches, clears `SCTLR_EL3` bits `M`, `I`, and `C`, and branches to BL31 at EL3.

BL31 expects EL3, AArch64, little endian, and all of `DAIF` masked on entry. `x0` and `x1` carry platform data, and a\
`bl31_entrypoint` that copies `x0`-`x3` into `x20`-`x23` before any call shows this. The entry-point record that BL2\
builds holds a header, the `pc`, the `spsr`, and the argument registers `x0`-`x7`. The transfer of control is the\
standard handover: `msr elr_el3, x0`, `msr spsr_el3, x1`, a load of `x0`-`x7` from the record, then `eret` followed by\
a speculation barrier. When BL2 runs at EL3, which the build selects with `RESET_TO_BL2` or with the realm management\
feature, the same handover appears in BL2 itself, after the MMU is disabled and `tlbi alle3` runs, and BL2 contains no\
`smc` to BL1.

## Linux boot header and U-Boot hand-over

A Linux arm64 `Image` starts with a 64-byte header:

| Offset | Size | Field |
| -- | -- | -- |
| 0x00 | 4 | `code0`, usually `ccmp x18, #0, #0xd, pl` for the "MZ" signature, or `nop` |
| 0x04 | 4 | `code1`, a branch to `primary_entry` |
| 0x08 | 8 | `text_offset` |
| 0x10 | 8 | `image_size` |
| 0x18 | 8 | `flags`: bit 0 endianness, bits 2:1 page size (1 for 4 KiB, 2 for 16 KiB, 3 for 64 KiB), bit 3 placement |
| 0x20-0x37 | 24 | Three reserved 8-byte fields |
| 0x38 | 4 | Magic `0x644d5241`, the bytes "ARM\\x64" |
| 0x3C | 4 | Offset to the PE header for UEFI, or reserved |

The offsets follow from the field sizes. The kernel is entered with `x0` holding the physical address of the device\
tree blob and `x1`-`x3` zero, the MMU off, all of `DAIF` masked, and the CPU at Non-secure EL2 or EL1. Its\
`primary_entry` calls `record_mmu_state` and `preserve_boot_args`, builds an identity map, runs `init_kernel_el`, then\
`__cpu_setup`, then switches the MMU on. `init_kernel_el` reads `CurrentEL` and compares it with 8. At EL2 it sets up\
the hypervisor state and drops to EL1 with `eret`. A kernel that stays at EL2 installs a stub vector table at\
`VBAR_EL2` and answers `hvc` calls with `x0` set to 0 (set vectors), 1 (soft restart), 2 (reset vectors), 3 (finalise\
EL2), or 4 (return `ICH_VTR_EL2`). Any other value returns an error code, so an `x0` of 4 is part of the stub and does\
not mark a different stage.

U-Boot's `_start` is `b reset`, a Linux-style image header, or a SoC-specific boot0 sequence. Then `reset` first\
branches to `save_boot_params`, which keeps `x0`-`x3` only when a bloblist is configured. It then uses `switch_el` to\
set `VBAR_ELn` to its `vectors`, sets `SCR_EL3` bits 3:0 and clears `CPTR_EL3` when at EL3, and branches to its C\
entry. To boot Linux it calls `armv8_switch_to_el2` with the device tree address as the first argument, which ends in\
`br x4` to the kernel entry when already at EL2, so the kernel gets `x0` equal to the device tree and `x1`-`x3` equal\
to zero. As TF-A's BL33, U-Boot is entered at EL2 by an `eret` from BL31.
