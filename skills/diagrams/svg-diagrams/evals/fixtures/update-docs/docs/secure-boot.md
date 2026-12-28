# Secure Boot Design

The device boots in seven stages. Each stage below says what checks it before it runs.

The boot ROM is the first stage. It is burned into the SoC, so nothing verifies it. It checks the SPL against the
SRK hash fused into the SoC's one-time-programmable fuses.

The SPL then verifies U-Boot with the bootloader key, whose public half is built into the SPL image. U-Boot verifies
the kernel FIT image with the kernel key, whose public half sits in U-Boot's control device tree. The kernel FIT
image carries the initramfs, so the same kernel key covers it.

The initramfs opens the root file system with dm-verity, using the root hash stored in the signed FIT image. The root
file system checks the application bundle with the bundle key, kept in `/etc/keys/bundle.pem` on the verified root
file system.

The last stage is the application data partition. It is mounted read-write, and nothing verifies it today. Closing
that gap is the open item of this design.
