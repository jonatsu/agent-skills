# AAPCS64 and the Linux system-call interface

Use this reference to recover arguments, results, stack frames, and variadic calls, and to read a Linux system call.\
Facts come from the Procedure Call Standard for the Arm 64-bit Architecture (AAPCS64, release 2026Q3), the Linux kernel\
at tag `v7.3`, and the platform documents named in each section.

## Contents

- Register roles
- Arguments and results
- Variadic functions
- Stack frames
- Apple and Windows differences
- Linux system calls
- The vDSO

## Register roles

| Registers | Role under AAPCS64 |
| -- | -- |
| `x0`-`x7` | Arguments and results; caller-saved |
| `x8` | Address of the caller's result buffer; caller-saved |
| `x9`-`x15` | Caller-saved temporaries |
| `x16`, `x17` | Linker veneer and PLT scratch (IP0, IP1); also usable as temporaries between calls |
| `x18` | Platform register: a platform-defined role, otherwise caller-saved |
| `x19`-`x28` | Callee-saved |
| `x29` | Frame pointer; callee-saved |
| `x30` | Link register; every `bl` and `blr` overwrites it |
| `sp` | Callee-saved; 16-byte aligned |
| `v0`-`v7` | Floating-point and vector arguments and results; caller-saved |
| `v8`-`v15` | Callee-saved in their low 64 bits only |
| `v16`-`v31` | Caller-saved |

Condition flags are undefined on entry to and return from a public interface. A function that stores `x19`-`x28` in its\
prologue tells you how many callee-saved registers its body uses.

## Arguments and results

Allocate arguments in source order, using these rules. Name the argument registers only after you test a rule against\
the callers.

- An integer or pointer of at most 8 bytes takes the next free `x` register. The caller need not extend a value\
  narrower than 64 bits, so the callee extends or truncates it. Expect `sxtw`, `uxtb`, or a `w` register on entry.
- A 16-byte integer takes an `x` register pair. An argument with 16-byte alignment starts at an even register number.
- A composite of at most 16 bytes goes in consecutive `x` registers, as if loaded with `ldr` from a doubleword-aligned\
  address. `struct { long a, b; }` arrives in `x0` and `x1`.
- A composite larger than 16 bytes that is not an HFA or HVA is copied to caller memory. A pointer to the copy takes\
  the next `x` register or stack slot.
- A float, double, or short vector takes the next `v` register in its `s`, `d`, or `q` view.
- A homogeneous floating-point aggregate (HFA) has at most four members of one floating-point type, and a homogeneous\
  short-vector aggregate (HVA) has at most four of one short-vector type. Each member takes one `v` register, so a\
  struct of two doubles arrives in `d0` and `d1`.
- When registers run out, the argument goes on the stack in 8-byte units, with larger alignment where the type needs\
  it. After one argument of a register class goes to the stack, no later argument of that class returns to a register.\
  The first stacked argument sits at `sp` on entry, which is `[sp, #16]` after a `stp x29, x30, [sp, #-16]!` prologue.

A callee that returns a value too large for registers writes it through the pointer in `x8`, which the caller supplied.\
Treat a function that reads incoming `x8` before setting it as a large-struct returner, and treat the `x8` setup before\
a call as the result buffer. Otherwise the result uses the registers that the same type would use as an argument: `x0`,\
or `x0` and `x1`, or `v0`-`v3` for an HFA.

Do not count registers to find the argument count. A callee may ignore an argument, spill it, or forward it, and a\
variadic callee may take more than it names. Check each caller and each use of every incoming register before you fix a\
prototype.

## Variadic functions

Under AAPCS64 named and anonymous arguments follow the same rules as non-variadic calls, so a variadic call looks like\
an ordinary call. The callee shows itself by its prologue. It typically saves the unnamed `x` registers to a\
general-register save area and `v0`-`v7` to a vector save area in its frame, then fills a `va_list` of five fields:

| Offset | Field | Role |
| -- | -- | -- |
| 0 | `stack` | Next argument on the caller's stack |
| 8 | `gr_top` | End of the saved `x` register area |
| 16 | `vr_top` | End of the saved `v` register area |
| 24 | `gr_offs` | Negative offset from `gr_top` to the next `x` argument |
| 28 | `vr_offs` | Negative offset from `vr_top` to the next `v` argument |

A `va_arg` fetch loads one of the offset fields. A value of zero or more means the save area is empty and the argument\
lives on the stack. A negative value is not enough on its own, because the fetch first aligns the offset (a 16-byte\
aligned general-register argument rounds it up to a multiple of 16) and adds the argument's size, in 8-byte units for\
`x` registers and 16-byte units for `v` registers. It stores the advanced offset back, and when that result is above\
zero the argument overflowed the save area and also lives on the stack. A branch on the sign of a `w` value loaded\
from the `va_list`, followed by a second test after the add, marks a `va_arg`. The register path reads from the\
`gr_top` or `vr_top` pointer plus the offset as aligned before the add, and the stack path reads through the `stack`\
pointer.

## Stack frames

The stack pointer stays 16-byte aligned at every public interface, so `sub sp, sp, #N` uses a multiple of 16.\
Conforming code links a frame record of two 64-bit values on the stack. The lowest address holds the caller's frame\
pointer, the next one holds the entry value of `x30`, and `x29` points at the pair. A chain ends where the saved\
pointer is zero. The record's place inside the frame is not fixed. A typical prologue stores the pair and sets the\
pointer:

```text
stp  x29, x30, [sp, #-N]!
mov  x29, sp
stp  x19, x20, [sp, #16]
```

Track `sp` changes across the function before assigning offsets. A function that never stores `x30` and never calls is\
a leaf. A function that ends in `b` instead of `bl` and `ret` made a tail call. Return-address signing changes what the\
stored `x30` looks like, as the hardening reference describes.

## Apple and Windows differences

Notice a different platform ABI from the binary format or the system-call method, then check these differences:

- Apple platforms reserve `x18`. The caller extends any argument narrower than 32 bits. A 16-byte-aligned argument may\
  start in an odd register, and stack arguments may take slots that are not multiples of 8 bytes. Each variadic\
  argument takes 8-byte stack slots.
- Windows uses `x18` for the thread environment block (user mode) or the processor control region (kernel mode).\
  Variadic functions do not use the floating-point registers. A function that allocates 4 KiB or more of stack calls\
  `__chkstk` with the size divided by 16 in `x15`.

## Linux system calls

A userspace program enters the kernel with `svc #0`. Linux reads the system-call number only from `x8` and ignores the\
instruction's immediate. Arguments are in `x0`-`x5`, and the result is in `x0`. A value in the range -4095 to -1 means\
failure with that errno negated. Decode each site from the registers, because a decompiler shows every `svc #0` as the\
same opaque call.

1. Find the last write to `w8` before the `svc`. A constant (`mov w8, #63`) names the call.
2. If `x8` comes from another register, the code is a generic `syscall()` wrapper. Recover the number at each caller.
3. Name the call from the table, then label `x0`-`x5` from that call's prototype. The number alone does not give the\
   argument types.

arm64 uses the generic numbering, which lacks the legacy calls. There is no `open`, `fork`, `pipe`, `dup2`, `stat`,\
`unlink`, or `access`. Code uses `openat`, `clone`, `pipe2`, `dup3`, `newfstatat`, `unlinkat`, and `faccessat`. The\
numbers below come from `include/uapi/asm-generic/unistd.h` at `v7.3`.

| Number | Call | Number | Call |
| -- | -- | -- | -- |
| 17 | `getcwd` | 134 | `rt_sigaction` |
| 29 | `ioctl` | 135 | `rt_sigprocmask` |
| 35 | `unlinkat` | 139 | `rt_sigreturn` |
| 48 | `faccessat` | 160 | `uname` |
| 56 | `openat` | 167 | `prctl` |
| 57 | `close` | 172 | `getpid` |
| 61 | `getdents64` | 178 | `gettid` |
| 62 | `lseek` | 198 | `socket` |
| 63 | `read` | 200 | `bind` |
| 64 | `write` | 203 | `connect` |
| 65 | `readv` | 206 | `sendto` |
| 66 | `writev` | 207 | `recvfrom` |
| 79 | `newfstatat` | 214 | `brk` |
| 80 | `fstat` | 215 | `munmap` |
| 93 | `exit` | 220 | `clone` |
| 94 | `exit_group` | 221 | `execve` |
| 98 | `futex` | 222 | `mmap` |
| 101 | `nanosleep` | 226 | `mprotect` |
| 113 | `clock_gettime` | 233 | `madvise` |
| 129 | `kill` | 278 | `getrandom` |
| 131 | `tgkill` | 435 | `clone3` |

A call outside this table is in the same header. A 32-bit program on an arm64 kernel uses `svc` with the number in `w7`\
instead. That is AArch32 code, and a different skill covers it. `hvc` and `smc` are not userspace calls, because `smc`\
is undefined at EL0 and both belong to the privileged reference.

## The vDSO

The kernel maps a small shared object that exports `__kernel_gettimeofday`, `__kernel_clock_gettime`,\
`__kernel_clock_getres`, `__kernel_getrandom`, and `__kernel_rt_sigreturn`. The first four are ordinary functions that\
a libc can call in place of a system call. `__kernel_rt_sigreturn` is the signal-return trampoline: it loads `x8` with\
139 and executes `svc #0`. A call through a pointer to a time function, with no `svc` nearby, is therefore probably a\
vDSO call.
