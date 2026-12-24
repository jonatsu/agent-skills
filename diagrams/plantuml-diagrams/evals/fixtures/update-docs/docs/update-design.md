# A/B Update Design

The update client installs a signed bundle into the inactive slot, switches the boot target, and reboots. A health
check after the reboot confirms the new slot; otherwise the bootloader falls back to the old one.

## Install Sequence

The install sequence diagram is still to be added here.
