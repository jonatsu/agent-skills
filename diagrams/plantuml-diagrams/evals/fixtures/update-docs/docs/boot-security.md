# Boot Security Alternatives

This document compares three ways to secure the boot chain: firmware-only verification, a verified bootloader, and
measured boot with a TPM. Each alternative involves the boot ROM, the firmware, the bootloader, the kernel, and the
TPM.

## Firmware-only Verification

The firmware checks the bootloader's signature and trusts everything after it.

## Verified Bootloader

The firmware verifies the bootloader, and the bootloader verifies the kernel before starting it.

## Measured Boot with a TPM

Each stage measures the next into the TPM before starting it, and the TPM releases the disk key only when the
measurements match.

## Comparison

The sequence diagrams for the three alternatives are still to be added.
