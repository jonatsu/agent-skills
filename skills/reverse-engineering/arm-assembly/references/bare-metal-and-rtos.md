# Reading bare-metal and RTOS AArch32 code

Use this reference for firmware that runs without an operating system, or under a small RTOS, on a Cortex-M core: ARMv7-M\
(Cortex-M3, M4, M7), ARMv6-M (Cortex-M0, M0+), and ARMv8-M Baseline and Mainline (Cortex-M23, M33, M35P, M55, M85). The\
sections up to "Startup code" describe ARMv7-M, and apply to the other two profiles except where "ARMv6-M differences"\
and "ARMv8-M" say otherwise. Cortex-R cores have a different exception model, which the [Cortex-R\
reference](cortex-r-firmware.md) covers. The semihosting section also covers the A and R profiles. The architecture\
facts come from the ARMv7-M, ARMv6-M, and ARMv8-M Architecture Reference Manuals. Facts about an RTOS name the release\
they were read from, because port code changes between releases.

## Contents

- Recognise the target
- Locate the vector table
- Exception entry and the stacked frame
- EXC_RETURN and the two stacks
- Recognise handlers and system registers
- Startup code
- ARMv6-M differences
- ARMv8-M
- Semihosting
- RTOS service calls
- Complete the reconstruction

## Recognise the target

An M-profile core executes Thumb code only. Bit zero of every vector must be 1, and a vector with bit zero clear raises\
an INVSTATE UsageFault on its first instruction, or a HardFault on ARMv6-M. Every code address in a working image is\
therefore a Thumb address. There are no processor modes with banked registers. The core has Thread mode and Handler\
mode, and the system registers are memory mapped, so the coprocessor-tuple decoding of the ARMv7-A reference does not\
apply.

A raw flash dump has no headers or symbols. A vector table in it gives candidate absolute addresses for the entry\
points and the RAM top, not the file's load address. Place the file at each candidate base and keep the one where the\
handler addresses land on function prologues. Allow for relocation (a table copied to RAM, or a second table) and for\
boot aliases (flash also visible at address zero), which show the same code at two addresses.

Tell the profile from the binary before applying a section. These signs separate the three:

| Sign in the dump | Profile |
| -- | -- |
| Vector slots 4 to 10, 12, and 13 are zero, no `it` blocks, no 32-bit encodings except `bl`, `dmb`, `dsb`, `isb`, `mrs`, `msr` | ARMv6-M |
| Same zero slots, but `cbz`, `movw`, `movt`, `sdiv`, `sg`, `bxns`, or `msr msplim` appear | ARMv8-M Baseline |
| Slots 4 to 6 hold handlers, with `it` blocks and wide data processing | ARMv7-M or ARMv8-M Mainline |
| `sg`, `bxns`, `blxns`, a `sysm` of `0x88` or higher on `mrs`/`msr` (`_NS` registers), or `msplim`/`psplim` | ARMv8-M, with the Security Extension if `sg`, `bxns`, or an `_NS` register shows |

## Locate the vector table

The table is an array of 32-bit words. Word zero is the initial value of the main stack pointer. The word at index `n`\
is the handler for exception number `n`, so its byte offset is `4n`. External interrupt `i` has exception number\
`16 + i`.

| Index (offset) | Entry |
| -- | -- |
| 0 (0x00) | Initial main stack pointer |
| 1 (0x04) | Reset |
| 2 (0x08) | NMI |
| 3 (0x0C) | HardFault |
| 4 (0x10) | MemManage |
| 5 (0x14) | BusFault |
| 6 (0x18) | UsageFault |
| 7 to 10 (0x1C to 0x28) | Reserved |
| 11 (0x2C) | SVCall |
| 12 (0x30) | DebugMonitor |
| 13 (0x34) | Reserved |
| 14 (0x38) | PendSV |
| 15 (0x3C) | SysTick |
| 16 and up (0x40 + 4i) | External interrupt `i` |

The architecture allows up to 496 external interrupts. The count for one device comes from its vendor header, not from\
the binary. The table ends where the entries stop being valid code pointers.

Test a candidate table with these checks. Word zero points into RAM, or just past its end, and normally has its low two\
bits clear, which the core ignores. Every non-zero entry after it has bit zero set and points into the code region.\
Vendor templates leave the reserved slots zero and alias every unused interrupt to one default handler that loops\
forever, so a table with many identical entries is typical.

The table must sit on a power-of-two boundary at least as large as four bytes times the number of exceptions, with a\
minimum alignment of 128 bytes. The VTOR register at `0xE000ED08` holds bits 31 to 7 of the table address. The manual\
leaves the reset value of the table address implementation defined, and the Cortex-M4 guide gives it as `0x00000000`. A\
bootloader plus an application often means two tables. Find the active one from the code that writes VTOR, and expect a\
copy in RAM when the firmware relocates its table.

## Exception entry and the stacked frame

Before the first handler instruction runs, the hardware pushes a frame onto the stack that was in use. It then sets\
`lr` to an EXC_RETURN value, leaves `r0` to `r3` and `r12` undefined, switches to Handler mode, and selects the main\
stack. The frame layout, by offset from the new stack pointer:

| Offset | Word |
| -- | -- |
| 0x00, 0x04, 0x08, 0x0C | `r0`, `r1`, `r2`, `r3` |
| 0x10 | `r12` |
| 0x14 | `lr` |
| 0x18 | Return address |
| 0x1C | `xPSR` |
| 0x20 to 0x5C | `s0` to `s15` (extended frame only) |
| 0x60 | `FPSCR` (extended frame only) |
| 0x64 | Reserved (extended frame only) |

The basic frame has eight words. The extended frame has 26 words. A core with floating-point hardware pushes it when\
the interrupted code has an active floating-point context. With lazy stacking enabled, the hardware reserves the\
extended frame but leaves the `s0` to `s15` and `FPSCR` slots unwritten until floating-point code runs. The\
architecture leaves `r0` to `r3` and `r12` undefined at handler entry, so read the interrupted code's values from the\
frame.

The return address depends on the exception. For SVCall, PendSV, SysTick, NMI, and external interrupts it is the next\
instruction. For MemManage and UsageFault it is the faulting instruction. For BusFault and HardFault it is the faulting\
instruction when the fault is synchronous, and the next instruction when it is not. An escalated fault keeps the return\
address of the original fault.

The core aligns the stack to eight bytes on entry when `CCR.STKALIGN` is set. It then records the padding as bit 9 of\
the stacked `xPSR`. The stack pointer before the exception is the frame address plus 0x20 on a basic frame and plus\
0x68 on an extended frame, with four more bytes when bit 9 is set. Code that reads arguments from the interrupted stack\
applies this correction.

## EXC_RETURN and the two stacks

A handler returns by loading an EXC_RETURN value into `pc` while in Handler mode, with `bx lr`, a `pop` that includes\
`pc`, an `ldm`, or an `ldr` to `pc`. The top nibble is 0xF, and the low bits select the return state. The same value in\
Thread mode is a plain address in execute-never memory and faults.

| EXC_RETURN | Returns to | Stack after return | Frame |
| -- | -- | -- | -- |
| `0xFFFFFFF1` | Handler mode | Main | Basic |
| `0xFFFFFFF9` | Thread mode | Main | Basic |
| `0xFFFFFFFD` | Thread mode | Process | Basic |
| `0xFFFFFFE1` | Handler mode | Main | Extended |
| `0xFFFFFFE9` | Thread mode | Main | Extended |
| `0xFFFFFFED` | Thread mode | Process | Extended |

The three bits that matter are bit 4, clear for an extended frame, bit 3, set for a return to Thread mode, and bit 2,\
set when the return stack is the process stack. The last three rows exist only on cores with floating-point hardware.\
Any other value is reserved and raises a UsageFault. Handler code tests these bits directly with `tst lr, #4` and\
`tst lr, #0x10`.

The main stack pointer (MSP) and the process stack pointer (PSP) are two banks of `sp`. Handler mode always uses MSP.\
Thread mode uses the stack that bit 1 of the CONTROL register selects, where 0 is MSP and 1 is PSP. Reset selects MSP.\
A kernel typically runs tasks on PSP and its own handlers on MSP. Read `mrs rN, psp`, `msr psp, rN`, `mrs rN, msp`, and\
`msr control, rN` as stack-switching code. A write to CONTROL must be followed by `isb`. Bit 0 of CONTROL (`nPRIV`)\
makes Thread mode unprivileged, so a write that sets it points to unprivileged tasks.

## Recognise handlers and system registers

A handler is an ordinary function that hardware calls, and the stacked context lets it follow AAPCS. A function\
referenced from a vector slot is a handler. Its `bx lr` or `pop {..., pc}` is an exception return, which the loaded\
value confirms. A handler written in assembly that must reach the frame starts by choosing the stack from EXC_RETURN\
bit 2, usually `tst lr, #4`, then `ite eq`, then `mrseq r0, msp` and `mrsne r0, psp`.

These memory-mapped registers mark system code. The fault registers are the first thing to look for in a HardFault handler.

| Address | Register | Use |
| -- | -- | -- |
| `0xE000E010` | SysTick control and status | Tick timer setup |
| `0xE000E100` | NVIC set-enable, first word | Enabling interrupts |
| `0xE000E400` | NVIC priority, first byte | Interrupt priorities |
| `0xE000ED04` | ICSR | Bit 28 (`0x10000000`) pends PendSV |
| `0xE000ED08` | VTOR | Vector table address |
| `0xE000ED1C` | SHPR2 | Bits 31 to 24 SVCall priority |
| `0xE000ED20` | SHPR3 | Bits 23 to 16 PendSV priority, bits 31 to 24 SysTick priority |
| `0xE000ED24` | SHCSR | Fault enables and active flags |
| `0xE000ED28` | CFSR | MemManage, BusFault, and UsageFault status |
| `0xE000ED2C` | HFSR | HardFault status |
| `0xE000ED34`, `0xE000ED38` | MMFAR, BFAR | Faulting addresses |
| `0xE000ED88` | CPACR | Floating-point access |
| `0xE000EF34` | FPCCR | Bit 31 `ASPEN`, bit 30 `LSPEN` for automatic and lazy FP stacking |

Interrupt masking uses `cpsid i`, `cpsie i`, and `msr`/`mrs` on `primask`, `faultmask`, and `basepri`. A non-zero\
`basepri` value changes the priority an exception needs to preempt, and 0 disables the mask. `msr basepri_max` writes\
only when the new value raises the level. RTOS critical sections use `basepri`.

## Startup code

On reset the hardware loads the main stack pointer from vector word zero and branches to the address in word one, in\
Thread mode. On a core with the Main Extension (ARMv7-M and ARMv8-M Mainline) `lr` is `0xFFFFFFFF`. ARMv6-M and\
ARMv8-M Baseline leave `lr` unknown, so any `lr` value a reset handler uses there comes from its own code. From the\
core's view, nothing runs before the reset handler. Its first job is to make C code safe to run.

A CMSIS device template writes the reset handler in C. It sets `psp` to the initial stack pointer, calls `SystemInit`,\
and then calls the program start routine. The default start routine reads a copy table and a zero table from the linker\
script, then calls the C library's `_start`. Each copy entry holds a source address, a destination address, and a word\
count. Each zero entry holds a destination address and a word count. A table can hold more than one entry, for example\
for code placed in RAM.

The GCC startup file for an STM32 part writes the same job in assembly. It loads `sp`, calls `SystemInit`, copies\
`.data`, zeroes `.bss`, calls `__libc_init_array`, and calls `main`. The copy step compiles to a loop of this shape. A\
compiler's own choice of registers and labels varies.

```text
        ldr   r0, =data_ram_start
        ldr   r1, =data_ram_end
        ldr   r2, =data_flash_start
        b     test
body:   ldr   r3, [r2], #4
        str   r3, [r0], #4
test:   cmp   r0, r1
        bcc   body
```

The zeroing loop has the same shape. It stores a register that holds zero, advances by 4, and compares the pointer with\
the end address. Use the loop bounds to define regions. The source operand sits in flash and the destination in RAM, so\
the pair gives the load address and the run address of the initialised data. The zeroing range is `.bss`. Both loops\
work in words, so their bounds are four-byte aligned. A startup written in C can compile the loops into `memcpy` and\
`memset` style calls.

`SystemInit` is device specific. The ST template writes VTOR and sets the CP10 and CP11 fields of CPACR to full access\
(a value of `3 << 20 | 3 << 22`), which turns on the floating-point unit. It may also set up the clock tree and\
external memory, which this reference does not decode. After the copy and zero steps, control reaches `main` through\
the library start routine, or directly with `bl main`.

An RTOS can run its own start sequence. Zephyr's reset code sets MSP to the top of its main stack, sets `basepri`, then\
points PSP at the interrupt stack and sets the CONTROL stack-select bit before it calls `z_prep_c`. That routine\
relocates the vector table, initialises the floating-point unit, zeroes `.bss`, copies `.data`, initialises the\
interrupt controller, and calls `z_cstart`. Early boot code in Zephyr therefore runs on PSP, and MSP becomes the\
interrupt stack later.

## ARMv6-M differences

An ARMv6-M core (Cortex-M0 and M0+) is a subset of ARMv7-M. The Cortex-M1 manual was not read. The facts come from the\
ARMv6-M Architecture Reference Manual (DDI 0419E) and the Cortex-M0 and Cortex-M0+ Devices Generic User Guides (DUI\
0497A and DUI 0662B).

**Vector table.** The format is the same, with fewer exceptions: Reset (1), NMI (2), HardFault (3), SVCall (11), PendSV\
(14), and SysTick (15, optional). Slots 4 to 10, 12, and 13 are reserved, so a table zero in those slots is ARMv6-M or\
ARMv8-M Baseline. The NVIC priority registers at `0xE000E400` to `0xE000E41C` are eight words, which limits the core to\
32 external interrupts. The Cortex-M0 table is fixed at `0x00000000`. The Cortex-M0+ starts at `0x00000000` and has an\
optional VTOR at `0xE000ED08`. Without it VTOR reads zero and ignores writes, so a write to VTOR relocates nothing\
until the core is known to implement it. The table is at least 128 bytes (32 words) aligned. A relocatable table for\
17 to 32 external interrupts has 33 to 48 entries, so it needs 256-byte alignment to stay naturally aligned.

**Exceptions.** MemManage, BusFault, UsageFault, and DebugMonitor do not exist. Every fault is a HardFault, and there\
are no fault status or address registers (`CFSR`, `HFSR`, `MMFAR`, `BFAR`) apart from the debug fault status register.\
A HardFault handler can only read the stacked frame, so expect `ldr rN, [r0, #24]` for the faulting PC and little else.\
A `bkpt` with no debug connection escalates to HardFault or lockup. Entry always aligns the stack to eight bytes and\
records it in stacked `xPSR` bit 9, with no `CCR.STKALIGN` switch. The frame is always the basic eight words. EXC_RETURN\
is `0xFFFFFFF1`, `0xFFFFFFF9`, or `0xFFFFFFFD`, and the only return forms are `bx` and `pop {..., pc}`.

**Registers.** Only PRIMASK masks interrupts. There is no BASEPRI or FAULTMASK, and `mrs` and `msr` reach only the PSR\
fields, MSP, PSP, PRIMASK, and CONTROL. Critical sections therefore use `cpsid i` and `cpsie i`, or save PRIMASK with\
`mrs rN, primask`. Priorities use two bits. `SHPR2` (`0xE000ED1C`) holds the SVCall priority in bits 31 to 30. `SHPR3`\
(`0xE000ED20`) holds PendSV in bits 23 to 22 and SysTick in bits 31 to 30. An optional MPU, if present, is at\
`0xE000ED90`, with `RBAR` at `0xE000ED9C` and `RASR` at `0xE000EDA0`.

**Instructions.** The core runs the 16-bit Thumb set minus `cbz`, `cbnz`, and `it`, plus six 32-bit instructions: `bl`,\
`dmb`, `dsb`, `isb`, `mrs`, and `msr`. Any other 32-bit encoding means a different core. Conditional execution exists\
only as `b<cond>`. Most 16-bit instructions reach only `r0` to `r7`, and arithmetic and logic instructions set flags\
(`movs`, `adds`, `subs`). Code moves the high registers `r8` to `r11` through low registers with `mov`, so a handler or\
context switch saves them as `mov r4, r8` followed by `stmia`. There is no `tst rN, #imm`, so the stack choice that\
ARMv7-M code writes as `tst lr, #4` becomes `movs r0, #4`, `mov r1, lr`, `tst r0, r1`, or a shift of `lr` that moves\
bit 2 into the carry flag (`lsrs r0, r0, #3` then `bcc`).

**Startup.** The CMSIS Cortex-M0 startup in the CMSIS_6 v6.4.0 validation layer (`startup_ARMCM0.c`) has a reset\
handler that calls only `SystemInit` and the program start routine. It sets no PSP, no stack limit, and no VTOR. Its\
vector table holds `0` in the reserved positions.

## ARMv8-M

ARMv8-M has two profiles, Baseline and Mainline, and the optional Security Extension (TrustZone for M-profile). The\
facts come from the ARMv8-M Architecture Reference Manual (DDI 0553B.z), the Cortex-M23 manual (DDI 0550D), the\
Cortex-M33 manual (100230, issue 08), the Cortex-M55 manual (101051, issue 03), and the Cortex-M85 manual (101924,\
issue 07). Values marked "computed" follow from a bit layout in the manual and were not printed there.

### Baseline and Mainline

The Cortex-M23 implements Baseline. The Cortex-M33 implements Mainline, which the manual calls the Main Extension.\
Baseline lacks parts of the ARMv7-M exception and instruction model:

| Feature | Baseline | Mainline |
| -- | -- | -- |
| Fault handlers | HardFault only (slots 4 to 10 reserved) | MemManage 4, BusFault 5, UsageFault 6, and SecureFault 7 with the Security Extension |
| DebugMonitor (slot 12) | Never implemented | Always implemented |
| Priority bits | 2 | 3 to 8 |
| `BASEPRI`, `FAULTMASK` | Absent | Present |
| `it`, `tbb`, `tbh`, conditional `b.w` | Absent | Present |
| `cbz`, `cbnz`, `sdiv`, `udiv`, `movw`, `movt`, `lda`, `ldrex` | Present | Present |
| Non-secure `PSPLIM` | Reserved, reads zero | Works |

A stack-limit violation raises a UsageFault with `UFSR.STKOF` set on Mainline. The vector table is `VTOR` where\
configurable, with the same 128-byte minimum alignment as ARMv7-M. A core without the Security Extension resets into\
Non-secure state with one table. A core with the extension resets into Secure state.

### Security states, vector tables, and startup

With the Security Extension there are two vector tables and two banks of most special registers. `VTOR_S` is at\
`0xE000ED08`, and Secure code reaches the Non-secure bank at the `0xE002xxxx` alias: `VTOR_NS` at `0xE002ED08`. Non-secure\
code sees only its own bank at `0xE000ED08`. The Cortex-M33 sets the reset values of the two from its `INITSVTOR` and\
`INITNSVTOR` inputs. The special-register encodings for `mrs` and `msr` add the stack limits and the `_NS` bank:\
`MSPLIM` is `SYSm` `0x0A`, `PSPLIM` is `0x0B`, `MSP_NS` is `0x88`, `PSP_NS` is `0x89`, and `CONTROL_NS` is `0x94`.\
The PAC key registers are `SYSm` `0x20` to `0x27`.

Two images result. The Secure image runs first. Its reset handler sets the stack limits (the CMSIS startup writes\
`MSPLIM` and `PSPLIM` from `__STACK_LIMIT`) and seals the Secure main stack. The seal is two words of `0xFEF5EDA5` at\
the stack top, written by `__TZ_set_STACKSEAL_S` in CMSIS_6 v6.4.0 and as `STACK_SEAL_PATTERN` in TF-M. Secure init\
code then programs the security attribution unit (`SAU_CTRL` at `0xE000EDD0`), the interrupt targets, and `AIRCR` at\
`0xE000ED0C` (the FreeRTOS Secure init writes `0x05FA` in the top half and sets `PRIS`, bit 14, to deprioritise\
Non-secure interrupts). Finally it gives the Non-secure side its vector table and stack, and jumps. TF-M v2.3.1 writes\
`SCB_NS->VTOR`, calls the CMSIS intrinsic `__TZ_set_MSP_NS`, and then, in `ns_agent_tz_main`, takes the Non-secure entry\
address in `r0`. It clears the general registers and the flags with one register-clearing instruction (`clrm`), clears\
bit 0 of the address, and branches with `bxns`. The Armv8.0-M build has no `clrm`, so it overwrites the other registers\
with copies of the cleared address before the `bxns`. Clearing bit 0 is what makes the branch leave Secure state.

### Crossing between the states

An `sg` instruction marks the entry points that Non-secure code may call. Its encoding is the two halfwords `0xE97F`,\
`0xE97F`, so a dump holds the bytes `7F E9 7F E9`. The Secure linker places `sg` followed by a `b.w` to the real\
function in a Non-secure-callable (NSC) region, and the Non-secure image calls the `sg` address as an ordinary function.\
A run of eight-byte `sg`, `b.w` pairs in an otherwise empty region is a veneer table. The CMSE specification aligns the\
table to 32 bytes and pads it with zero bytes to a 32-byte boundary, so the zeros after the last pair end the table.\
`sg` also clears bit 0 of `lr`, which marks the return as a Secure-to-Non-secure transition.

The compiler marks the target. A function declared `__attribute__((cmse_nonsecure_entry))` carries two symbols, its own\
name and `__acle_se_<name>`. The plain name labels the function's inline `sg` if it has one, and otherwise its first\
instruction. The `__acle_se_` name labels the first instruction after any `sg`. The linker tests the two addresses. If\
they are equal, the function has no gateway of its own, so the linker generates a veneer that takes the plain name. If\
they differ, the function already starts with an inline `sg`, and the linker generates no veneer. Check for an `sg` at\
the plain-name address, and for a veneer, before concluding that a function is not an entry point. The function body's\
tail clears every caller-saved register that is not the result and ends with `bxns lr`. A call through a function\
pointer declared `__attribute__((cmse_nonsecure_call))` clears bit 0 of the target (TF-M does it with a `bic` on the\
target register), clears registers that may hold secrets, and uses `blxns rN`. The ACLE CMSE specification (version\
1.4, tag `r2026Q1`) states these rules. Their encodings, computed from the bit layout, are `bxns lr` as `0x4774`,\
`bx lr` as `0x4770`, and `blxns rN` as `0x4784` plus `N` shifted left by 3. Both `bxns` and `blxns` are undefined in\
Non-secure state, so either one marks Secure code.

`blxns` puts `FNC_RETURN` into `lr` before the Non-secure code runs. Its payload is `0xFE` in bits 31 to 24, ones in\
bits 23 to 1, and a Secure flag in bit 0, so it reads `0xFEFFFFFF` (computed). When the Non-secure function returns to\
it with `bx lr`, the hardware resumes the Secure caller, and the architecture ignores bit 0 of the value.

### EXC_RETURN and the stack frame

The ARMv8-M `EXC_RETURN` keeps `0xFF` in bits 31 to 24 and ones in bits 23 to 7. Bit 6 `S` says which Security state's\
stack holds the frame (1 Secure), bit 5 `DCRS` is the default-callee-register-stacking flag, bit 4 `FType` is 1 for a\
standard frame and 0 for an extended one, bit 3 `Mode` is 1 for Thread mode, and bit 2 `SPSEL` is the `CONTROL.SPSEL`\
value of the state that took the exception (1 for the process stack). Bit 1 is zero, and bit 0 `ES` says which state\
took the exception (1 Secure). The values below are computed from those fields. Each row lists Handler mode, Thread\
mode with bit 2 clear, and Thread mode with bit 2 set, in that order. Extended-frame values exist only on a core with\
the Floating-point Extension or MVE; on any other core `FType` is 1.

| Values (standard frame) | Extended frame | Meaning |
| -- | -- | -- |
| `0xFFFFFFB0`, `B8`, `BC` | `0xFFFFFFA0`, `A8`, `AC` | Non-secure code and a Non-secure exception; also every ARMv8-M core without the Security Extension |
| `0xFFFFFFB1`, `B9`, `BD` | `0xFFFFFFA1`, `A9`, `AD` | Non-secure code interrupted by a Secure exception (`S` 0, `ES` 1, `DCRS` 1) |
| `0xFFFFFFF1`, `F9`, `FD` | `0xFFFFFFE1`, `E9`, `ED` | Secure code and a Secure exception; the same values as ARMv7-M |
| `0xFFFFFFF0`, `F8`, `FC` | `0xFFFFFFE0`, `E8`, `EC` | Secure code interrupted by a Non-secure exception |
| `0xFFFFFFD1`, `D9`, `DD` | `0xFFFFFFC1`, `C9`, `CD` | A Secure exception whose frame carries the additional state context (`DCRS` clear) |

Bit 2 locates the frame only when `S` equals `ES`. When they differ, as in the second and fourth rows, bit 2 belongs to\
the state that took the exception. The frame sits on a stack of state `S`, and that state's own `CONTROL.SPSEL` picks\
between its main and process stacks, so read that bank to find the frame. For example, `0xFFFFFFB9` returns to\
Non-secure Thread mode with bit 2 clear, and the Non-secure code can still be running on its process stack (computed\
from DDI 0553B.z, B3.22).

`DCRS` clear is valid only with `ES` set. Software tests `DCRS` to learn whether the callee registers are already on the\
stack: TF-M v2.3.1 saves `r4` to `r11` itself in its context switch when `DCRS` is set. A FreeRTOS port for a core with\
no Security Extension starts tasks with `0xFFFFFFBC`, not `0xFFFFFFFD`, and the TrustZone ports start Non-secure tasks\
the same way. A `0xFFFFFFFD` in task setup on an ARMv8-M port therefore means a task that runs in Secure state.

The State context is the eight words of the ARMv7-M frame. A frame holds an Additional state context below it, with\
the callee registers, when `S` is 1 and either `ES` is 0 or `DCRS` is 0, because that is the condition under which the\
return unstacks it. `DCRS` alone is not a frame test: a Secure frame with `ES` clear holds the context while `DCRS` is\
set. The hardware stacks the context when Secure code takes a Non-secure exception. For a Secure exception taken from\
Secure code, an implementation may skip the step and set `DCRS`, or stack the context and clear it (B3.19). The entry\
pseudocode of the same manual clears `DCRS` only when a Secure exception is tail-chained after a Non-secure one, so the\
prose and the pseudocode disagree for direct Secure-to-Secure entry. Decode a frame from the return rule above, not\
from entry behaviour. From the new stack pointer (offsets computed from the architecture's frame figure and\
pseudocode) the full frame is:

| Offset | Word |
| -- | -- |
| 0x00 | Integrity signature: `0xFEFA125B`, or `0xFEFA125A` with `FType` in bit 0 when floating point is present |
| 0x04 | Reserved |
| 0x08 to 0x24 | `r4` to `r11` |
| 0x28 to 0x44 | The State context: `r0` to `r3`, `r12`, `lr`, return address, `xPSR` |
| 0x48 and up | Floating-point context, when present: `s0` to `s15`, `FPSCR`, the `VPR` word, then `s16` to `s31` |

When the Additional state context is absent, every later section moves down by 0x28, so the State context starts at the\
stack pointer and `FPSCR` is at 0x60, as in ARMv7-M. The `VPR` word is the one after `FPSCR` that ARMv7-M reserves, and\
it holds `VPR` only on a core with MVE. The words `s16` to `s31` are in the frame only when the frame is Secure, the\
floating-point context is active, and `FPCCR_S.TS` is 1; otherwise the frame ends after the `VPR` word. Returning to\
Secure state checks the signature, and a mismatch raises a Secure fault (`INVIS`). The signature is an execute-never\
address. It and the stack seal `0xFEF5EDA5` are fingerprints to search for in a RAM dump of a TrustZone image.

### Helium and pointer authentication

M-profile Vector Extension (MVE, also called Helium) code shows `v`-prefixed vector instructions, predication blocks\
opened by `vpt` or `vpst` (up to four instructions, masked by `VPR.P0`) and `vpnot`, and low-overhead loops built from\
`dls`, `wls`, and `le` (tail-predicated `dlstp`, `wlstp`, `letp`). The Cortex-M55 and M85 manuals list MVE. TF-M's jump\
to Non-secure code clears the vector state with `vscclrm {s0-s31, vpr}`.

The PACBTI Extension is an optional feature of the Cortex-M85, and the Cortex-M55 manual does not mention it. Four of\
its instructions use hint encodings that older cores execute as no-ops: `pac r12, lr, sp` signs the return address into\
`r12`, `aut r12, lr, sp` checks it, `pacbti r12, lr, sp` signs and also acts as a landing pad, and `bti` marks a valid\
indirect-branch landing pad. `bxaut` checks and branches, and it is not a hint: it has its own 32-bit encoding, which a\
core without PACBTI does not run as a no-op (the manual calls it not backwards compatible). Expect a compiler to store\
`r12` beside `lr` across a call and to check it on return. That placement is inference; the manual only says `pac`\
writes `r12`. A failed check raises an INVSTATE UsageFault. The encodings of the four hints,\
computed from the bit layouts with the should-be-zero bits taken as zero, are `0xF3AF 0x800F` for `bti`, `0x801D` for\
`pac`, `0x800D` for `pacbti`, and `0x802D` for `aut` (second halfword shown). The `CONTROL` register enables the\
features with `BTI_EN` (bit 4), `UBTI_EN` (5), `PAC_EN` (6), and `UPAC_EN` (7), and the key registers are the four\
`PAC_KEY_P_n` and `PAC_KEY_U_n`. FreeRTOS saves and restores the four privileged key words with each task when\
`configENABLE_PAC` is set.

## Semihosting

Semihosting lets target code ask a debugger or emulator on the host to perform input and output. The code executes a\
trap instruction, and the debug agent handles the trap and returns. On ARMv7-M, a `bkpt` escalates to a HardFault, with\
`HFSR.DEBUGEVT` set, when halting debug is disabled and the DebugMonitor exception is disabled or has a priority no\
higher than the running code. Firmware with semihosting calls left in can therefore fault on a board with no debugger\
attached. ARMv6-M has no DEBUGEVT status bit, and a `bkpt` there escalates to HardFault or lockup without a debugger.

| Profile and state | Trap | Encoding |
| -- | -- | -- |
| M profile, Thumb | `BKPT #0xAB` | `0xBEAB` |
| A and R profile, ARM | `SVC #0x123456` | `0xEF123456` |
| A and R profile, ARM | `HLT #0xF000` | `0xE10F0070` |
| A and R profile, Thumb | `SVC #0xAB` | `0xDFAB` |
| A and R profile, Thumb | `HLT #0x3C` | `0xBABC` |

An ARM-state `svc` with immediate `0x123456` is a semihosting call. It is not an OABI Linux call, which encodes\
`0x900000` plus the call number.

The convention is the same in every state. `r0` holds the operation number, `r1` holds the parameter, and `r0` returns\
the result. For most operations `r1` points to a block of 32-bit words in memory, often on the stack. The table lists\
the fields in order. A few operations take no block, so `r1` is 0 or holds one value. Some operations also write `r1`.\
Numbers `0x100` to `0x1FF` are reserved for user applications.

| Number | Name | Block fields in order, and result |
| -- | -- | -- |
| `0x01` | `SYS_OPEN` | Name pointer, mode, name length. Returns a handle or -1. Mode 0 to 11 is `r`, `rb`, `r+`, `r+b`, `w`, `wb`, `w+`, `w+b`, `a`, `ab`, `a+`, `a+b`. The name `:tt` is the console. |
| `0x02` | `SYS_CLOSE` | Handle. Returns 0 or -1. |
| `0x03` | `SYS_WRITEC` | No block: `r1` points to one character. |
| `0x04` | `SYS_WRITE0` | No block: `r1` points to a null-terminated string. |
| `0x05` | `SYS_WRITE` | Handle, buffer, length. Returns the count of bytes not written, so 0 means success. |
| `0x06` | `SYS_READ` | Handle, buffer, length. Returns the count of bytes not filled. |
| `0x07` | `SYS_READC` | No block: `r1` is 0. Returns one console byte. |
| `0x08`, `0x09` | `SYS_ISERROR`, `SYS_ISTTY` | One word: a status code, or a handle. |
| `0x0A` | `SYS_SEEK` | Handle, absolute position. Returns 0 on success. |
| `0x0C` | `SYS_FLEN` | Handle. Returns the length or -1. |
| `0x0D` | `SYS_TMPNAM` | Buffer pointer, target identifier 0 to 255, buffer length. |
| `0x0E` | `SYS_REMOVE` | Name pointer, name length. |
| `0x0F` | `SYS_RENAME` | Old name pointer, old length, new name pointer, new length. |
| `0x10`, `0x11` | `SYS_CLOCK`, `SYS_TIME` | No block: `r1` is 0. Centiseconds since start, and seconds since 1970. |
| `0x12` | `SYS_SYSTEM` | Command pointer, command length. The host runs the command. |
| `0x13` | `SYS_ERRNO` | No block: `r1` is 0. Returns the host `errno`. |
| `0x15` | `SYS_GET_CMDLINE` | Buffer pointer, buffer length. The agent fills the buffer and the length. |
| `0x16` | `SYS_HEAPINFO` | `r1` holds the address of a pointer to a four-field block that the agent fills: heap base, heap limit, stack base, stack limit. |
| `0x18` | `SYS_EXIT` | No block in 32-bit code: `r1` is the reason code. `0x20026` reports normal exit. |
| `0x20` | `SYS_EXIT_EXTENDED` | Reason code, then exit status. |
| `0x30` | `SYS_ELAPSED` | A two-word block that receives the tick count, low word first. |
| `0x31` | `SYS_TICKFREQ` | No block: `r1` is 0. Returns ticks per second, or -1 if unknown. |

An implementation advertises optional features through a pseudo file. Code that opens `:semihosting-features` and reads\
it is probing for `SYS_EXIT_EXTENDED` and the separate `stdout` and `stderr` streams. The file starts with the four\
magic bytes `0x53 0x48 0x46 0x42`.

To recover a call, resolve the constant in `r0` before the trap, name the operation, then follow `r1` to the block and\
label its words by that operation's fields. Strings passed to `SYS_WRITE0` and `SYS_WRITE` reveal the firmware's\
diagnostic messages. A `SYS_SYSTEM` call asks the host to run a command, so report it as a finding.

## RTOS service calls

A kernel built on ARMv7-M uses three exceptions. SVCall is a synchronous entry for kernel services, and it starts the\
first task. PendSV is a low-priority interrupt that performs the context switch. SysTick is the tick interrupt. A\
service request or tick that needs a switch pends PendSV by writing `0x10000000` to ICSR. Each RTOS section below names\
the release it was read from.

### FreeRTOS

Read from FreeRTOS-Kernel V11.3.3, `portable/GCC/ARM_CM4F/port.c`. The port provides `vPortSVCHandler`,\
`xPortPendSVHandler`, and `xPortSysTickHandler`. An application installs them in vector slots 11, 14, and 15, or routes\
to them from its own handlers. A vendor startup file names those slots `SVC_Handler`, `PendSV_Handler`, and\
`SysTick_Handler`, so the application maps the FreeRTOS functions onto those names or calls them from handlers of those\
names.

`xPortStartScheduler` raises PendSV and SysTick to the lowest priority by ORing into SHPR3, clears SHPR2 so SVCall has\
the highest priority, starts SysTick, and sets `ASPEN` and `LSPEN` in FPCCR. It then calls the first-task routine. That\
routine reads the vector table address from VTOR, reads word zero of the table, and writes it to `msp`. This resets the\
main stack, and the double load is a good fingerprint. It then clears CONTROL, runs `cpsie i`, `cpsie f`, `dsb`, and\
`isb`, and executes `svc 0`. The SVC handler ignores the number. It loads the top-of-stack pointer from the first\
member of the current task control block, runs `ldmia r0!, {r4-r11, r14}`, writes `psp`, clears `basepri`, and returns\
through `r14`.

A new task's stack holds a prepared frame, so the first return looks like a return from an interrupt. From the top it\
holds an unused word, `xPSR` set to `0x01000000`, the task entry address with bit 0 cleared, the task-exit routine as\
`lr`, space for `r12`, `r3`, `r2`, and `r1`, the task argument as `r0`, the EXC_RETURN value `0xFFFFFFFD`, and space\
for `r11` to `r4`. The EXC_RETURN value is stored per task, so each task chooses its own return state.

The PendSV handler is the context switch. It reads `psp`, loads the address of the current task control block, and\
tests EXC_RETURN bit 4 with `tst r14, #0x10`. If the task used the FPU, it saves `s16` to `s31` with `vstmdb`. It then\
runs `stmdb r0!, {r4-r11, r14}`, stores the new top of stack into the task control block, raises `basepri`, calls\
`vTaskSwitchContext`, clears `basepri`, and reverses the steps for the next task. A yield from task code writes ICSR\
bit 28 and then runs `dsb` and `isb`. The tick handler raises `basepri`, calls `xTaskIncrementTick`, and pends PendSV\
when that call returns true.

The MPU variant, `portable/GCC/ARM_CM4_MPU`, gives SVC real numbers. Its handler picks the stack from EXC_RETURN bit 2,\
reads the stacked return address at word index 6, and loads the number from the byte two before it. The numbers are 100\
to start the scheduler, 101 to yield, 102 to raise privilege, and 103 to leave a system call. This port yields with\
`svc 101` instead of writing ICSR.

The ARMv6-M port, `portable/GCC/ARM_CM0` (`port.c`, `portasm.c`, `portmacro.h`), keeps the three handlers and changes\
what the instruction set forces. `vStartFirstTask` does not reload MSP from VTOR, because VTOR is optional on that\
profile. It runs `cpsie i`, `dsb`, `isb`, and `svc 100`. The numbers are 100 to start the scheduler, 101 to raise\
privilege, 102 to leave a system call, and 103 to yield. `SVC_Handler` picks the stack with `movs r0, #4`, `mov r1, lr`,\
`tst r0, r1`, and passes the frame to `vPortSVCHandler_C`, which reads the number from the byte two before the stacked\
return address. The non-MPU build yields by writing ICSR bit 28. Its `PendSV_Handler` reads `psp`, makes 36 bytes of room\
below it, stores EXC_RETURN and `r4` to `r7` with one `stmia r0!, {r3-r7}`, copies `r8` to `r11` through low registers,\
and brackets `vTaskSwitchContext` with `cpsid i` and `cpsie i` in place of BASEPRI. A new task's stack holds, from the\
lowest address, EXC_RETURN `0xFFFFFFFD`, space for `r4` to `r11`, and the hardware frame. The first-task routine loads\
that EXC_RETURN with `ldm r0!, {r2}`, writes CONTROL with 2, skips eight words, sets `psp`, and ends with `bx r2`.

The ARMv8-M ports sit in `portable/GCC/ARM_CM23` and `ARM_CM33`. Each has a `non_secure` directory (`port.c`,\
`portasm.c`, and for `ARM_CM33` `portmacrocommon.h`) and a `secure` directory. The `_NTZ` variants, for cores without\
TrustZone, hold only the non-secure part. The `port.c` of `ARM_CM23` and `ARM_CM33` is the same file in V11.3.3, and\
`portasm.c` differs. `ARM_CM33` numbers its SVCs 100 to allocate a secure context, 101 to free one, 102 to start\
the scheduler, 103 to raise privilege, 104 to leave a system call, and 105 to yield. `vPortAllocateSecureContext` is a\
bare `svc 100` with the stack size in `r0`. The Mainline `SVC_Handler` uses `tst lr, #4` and `mrseq`/`mrsne`. The\
Baseline one uses the `movs`, `mov`, `tst` sequence from ARMv6-M. `vStartFirstTask` reloads MSP through VTOR in both,\
and the Mainline one also runs `cpsie f`.

The `ARM_CM33` PendSV saves more than the ARMv7-M one. It reads `xSecureContext` and, if the task has a Secure context,\
calls `SecureContext_SaveContext`. It tests EXC_RETURN bit 6 (`lsls r3, r3, #25` then `bmi`) to learn whether the frame\
sits on the Secure stack, and skips the Non-secure register save if it does. Otherwise it saves `s16` to `s31` when bit\
4 is clear and `r4` to `r11`. It then stores `xSecureContext`, `PSPLIM`, and EXC_RETURN, raises `basepri`, and calls\
`vTaskSwitchContext`. The restore reverses the sequence, writes `psplim` and `psp`, and ends with `bx lr`. The\
`ARM_CM23` PendSV follows the same plan with `stmia` and low-register moves for `r8` to `r11`, masks with `cpsid i`,\
and stores zero in the `PSPLIM` slot. The initial task context depends on the configuration. Without the MPU wrappers\
(`configENABLE_MPU` 0), a new task's stack holds, from the lowest address, the `xSecureContext` slot (present only when\
`configENABLE_TRUSTZONE` is 1), the `PSPLIM` slot (the stack end), EXC_RETURN `0xFFFFFFBC`, space for `r4` to `r11`, and\
the hardware frame. With `configENABLE_PAC` the four PAC key words sit below all of these. With the MPU wrappers\
(`configENABLE_MPU` 1), the port builds no frame on the task stack. It fills the `ulContext` array of the task's MPU\
settings, in the task control block, with `r4` to `r11`, `r0` to `r3`, `r12`, `lr`, the entry address, `xPSR`, the\
`xSecureContext` slot when TrustZone is on, `PSP` (the stack top less eight words), `PSPLIM`, `CONTROL`, and EXC_RETURN,\
then the PAC keys. The `secure` directory supplies the Secure half as\
`cmse_nonsecure_entry` functions (`SecureContext_Init`, `SecureContext_AllocateContext`, `SecureContext_FreeContext`,\
`SecureContext_LoadContext`, and `SecureContext_SaveContext`), so the Non-secure port calls them through `sg` veneers.\
The Secure load routine skips its work in Thread mode (`mrs r1, ipsr` and `cbz`), then writes `psplim` and `psp` from\
the context.

### TF-M

Read from Trusted Firmware-M tag TF-Mv2.3.1 (`secure_fw/spm/core`, `secure_fw/partitions/ns_agent_tz`, and\
`secure_fw/spm/include/interface/svc_num.h`). TF-M is the Secure firmware of an ARMv8-M part. Non-secure clients reach\
it through `sg` veneers named `tfm_psa_*_veneer`, and its own partitions reach it through `svc`. Each veneer is\
declared `cmse_nonsecure_entry`, and the build path decides its shape. The Armv8.0-M build\
(`psa_api_veneers_v80m.c`) writes the veneers as `naked` assembly, because hardware re-entry detection starts with\
Armv8.1-M. Each one first compares the word at `[sp]` with `0xFEF5EDA5` as a re-entry check and calls `psa_panic` on a\
mismatch. The `psa_call` veneer pushes `r2` and `r3` first, so it reads the seal at `[sp, #8]`. It then pushes `r4` and\
`lr`, calls the PSA function (`tfm_psa_call_pack` for `psa_call`), calls `clear_caller_context`, restores both\
registers, and ends with `bxns lr`. With `TFM_TZ_REENTRANCY_CHECK` set, the seal compare gives way to a call to a\
flag-test routine. Other architectures use ordinary C veneers (`psa_api_veneers.c`), so the compiler writes their\
prologue and return, and no seal compare appears in them.

The SVC number is a bit field: bit 7 marks a platform call, bit 6 marks a call from Handler mode, bit 5 marks a PSA API\
call, and bits 4 to 0 are the index. The PSA numbers are therefore `0x20` plus the index (computed): `0x20` is\
`psa_framework_version`, `0x21` is `psa_version`, `0x22` is `psa_call`, `0x23` is connect, `0x24` is close, `0x25` is\
`psa_wait`, `0x26` is `psa_get`, `0x27` is `psa_set_rhandle`, `0x28` is `psa_read`, `0x29` is `psa_skip`, `0x2A` is\
`psa_write`, and `0x2B` is `psa_reply`. The remaining PSA numbers continue in the order of `svc_num.h`, up to `0x3A`.\
SPM-internal calls use `0` to `4` and, from Handler mode, `0x40`. Each user-side wrapper is `svc N`\
followed by `bx lr`. `SVC_Handler` is a naked function that passes MSP in `r0`, pushes EXC_RETURN, PSP, and `PSPLIM`,\
and calls `spm_svc_handler`, which reads the number from the byte two before the stacked return address. The IPC\
backend's PendSV calls `ipc_schedule`, checks `DCRS`, saves `r4` to `r11` and subtracts 8 for the reserved word and the\
integrity signature, and loads the next thread's `PSPLIM`.

### Zephyr

Read from Zephyr v4.5.0, `arch/arm/core/cortex_m/`. The vector table starts with the top of the main stack, then\
`z_arm_reset`, `z_arm_nmi`, and `z_arm_hard_fault`. For ARMv7-M it continues with the MemManage, BusFault, and\
UsageFault handlers, then `z_arm_svc` at slot 11 and `z_arm_debug_monitor` at slot 12. Slot 14 holds `z_arm_pendsv`\
when multithreading is on and the newer switch-based path (`CONFIG_USE_SWITCH`) is off.

`z_arm_svc` chooses the stack from EXC_RETURN bit 2, loads the stacked return address from offset 24, and reads the\
byte two before it. On ARMv6-M and ARMv8-M baseline cores it runs `subs r1, r1, #2` and then `ldrb r1, [r1]` instead.\
The numbers are 1 for IRQ offload, 2 for a kernel panic or oops, and 3 for a user-mode system call. The header also\
names number 0 as the context switch, but the handler treats it as unused. A system call carries its call identifier in\
`r6`, with arguments in `r0` to `r5`.

`z_arm_pendsv` stores `r4` to `r11` and `psp` into the thread object with `stmia`, not onto the task stack. It reads\
the next thread from the ready-queue cache in the `_kernel` structure, writes it as the current thread, and then clears\
the pending PendSV by writing ICSR bit 27. It masks with `msr BASEPRI_MAX`. With FPU sharing, it tests EXC_RETURN bit 4\
and saves `s16` to `s31` into the thread object. Zephyr's semihosting call is `bkpt 0xab` with the operation in `r0`\
and the block in `r1`.

On ARMv6-M and ARMv8-M Baseline, slots 4 to 10 and 12 of the table are `0`, and `z_arm_svc` sits at slot 11. On\
Mainline, slots 4 to 6 hold the MemManage, BusFault, and UsageFault handlers. Slot 7 holds `z_arm_secure_fault` in a\
Secure firmware build, `z_arm_exc_spurious` with the Security Extension otherwise, and `0` without it. The reset code\
writes zero to CONTROL and, on a core with stack-limit registers, to `MSPLIM` and `PSPLIM`, then locks interrupts with\
`cpsid i` on Baseline and `basepri` on Mainline. The Baseline PendSV stores `r4` to `r7` with `stmea`, copies `r8` to\
`r12` through low registers, and masks with `cpsid i` where Mainline uses `msr BASEPRI_MAX`. When PACBTI is configured,\
the reset code sets CONTROL bits 7 to 4 together with the stack-select bit.

### CMSIS-RTOS2 with RTX5

Read from CMSIS-RTX v5.9.1, `Source/GCC/irq_armv7m.S` and `Source/rtx_core_cm.h`. `SVC_Handler` picks the stack from\
EXC_RETURN bit 2, loads the stacked return address, and reads the SVC number from the byte two before it. Number 0 is\
an indirect call. The caller puts the service function's address in `r12` and its arguments in `r0` to `r3`, then runs\
`svc 0`. The handler reads those words from the frame, calls the function with `blx r12`, and writes the result back to\
the stacked `r0`. On ARMv6-M and ARMv8-M baseline the function address travels in `r7` instead.

A non-zero number indexes the user SVC table `osRtxUserSVC`. Its first word is the highest valid number, and the\
function pointers follow, indexed by number. A number above the maximum returns without a call. A service call,\
`PendSV_Handler`, and `SysTick_Handler` all end in one shared piece of code. It compares the running thread with the\
next thread in `osRtxInfo`. When they differ, it pushes `r4` to `r11` (and `s16` to `s31` for an extended frame) onto\
the old thread's stack, stores the stack pointer, and restores the next thread's registers. `PendSV_Handler` and\
`SysTick_Handler` first call `osRtxPendSV_Handler` and `osRtxTick_Handler`.

The ARMv6-M and ARMv8-M Baseline files (`irq_armv6m.S`, `irq_armv8mbl.S`) select the stack by shifting EXC_RETURN right\
by 3 (`mov r0, lr`, `lsrs r0, r0, #3`, `bcc`), so bit 2 lands in the carry flag. They read the SVC number with\
`ldr r1, [r0, #24]`, `subs r1, r1, #2`, `ldrb r1, [r1]`, and call the service with `blx r7`. The user table call goes\
through `r12`. The ARMv6-M switch saves `r4` to `r11` below the hardware frame and always returns with EXC_RETURN built\
as `movs r0, #2` and `mvns r0, r0`, which is `0xFFFFFFFD`. The Mainline file (`irq_armv8mml.S`) keeps `tst lr, #4`,\
`ldrb r1, [r1, #-2]`, and `blx r12`. On ARMv8-M both files store the low byte of EXC_RETURN at offset 34 of the thread\
control block and rebuild it with a sign-extending load, write `psplim` from the thread's stack base on every switch,\
and call `TZ_StoreContext_S` and `TZ_LoadContext_S` for a thread with a Secure context when built with\
`RTX_TZ_CONTEXT`. The two files differ in how they reach the byte. The Mainline file uses `strb lr, [r1, #34]` and\
`ldrsb lr, [r4, #34]`. The Baseline file puts 34 in `r0` with `movs`, then uses register-offset accesses\
(`strb r3, [r1, r0]` and `ldrsb r3, [r4, r0]`) and moves the value between `r3` and `lr` with `mov`. Those two\
TrustZone routine names mark an RTX image that uses TrustZone.

### Recognising an unknown kernel

Start from vector slots 11, 14, and 15. An SVCall handler that selects a stack from EXC_RETURN bit 2 and reads\
`ldrb rN, [rM, #-2]` dispatches on an SVC number. One that never reads the number only starts the first task. A PendSV\
handler that moves `psp` and saves `r4` to `r11` is a context switch. Check where it stores the registers, on the task\
stack or in a thread object, and which `basepri` value it sets. SysTick calling a tick function and writing ICSR bit 28\
completes the picture. On ARMv6-M and ARMv8-M Baseline, expect `mov rN, r8` style copies around `stmia`, `cpsid i` where\
ARMv7-M uses `basepri`, and a stack test through `lr` shifts. On ARMv8-M, a PendSV that moves `psplim` and tests\
EXC_RETURN bits 6 and 5, or calls a `Secure...` or `TZ_..._S` routine, belongs to a kernel with a TrustZone context. No\
other kernel was read, so name an unfamiliar kernel by its function names or strings and read its port source.

## Complete the reconstruction

Produce the vector table with every slot named, the stack each handler runs on, and the frame offsets its code reads.\
State the profile and how the binary showed it. For a TrustZone image, list the Secure and Non-secure tables, the\
`sg` veneers with their targets, and the `bxns` and `blxns` sites. List each semihosting call by operation number, with\
its decoded block. For an RTOS, give the exception roles, the saved-register layout, and the SVC numbers, with the\
release or strings that identified it. Mark any claim that rests on a vendor template rather than on the binary.
