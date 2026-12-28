# Update Lifecycle

The service starts in Idle. Every hour it moves to Checking. When the server has no update, it returns to Idle; when
the server offers one, the download phase starts.

The download phase has two steps. In Fetching, the service downloads the image; when the image is complete, it
moves to Verifying. When the signature is valid, the download phase ends and the install phase starts. When the
signature is invalid, or the download times out in Fetching, the update goes to Failed.

The install phase also has two steps. In Writing, the service writes the image to the inactive slot; when the slot
is written, it moves to Switching, which marks the inactive slot to boot next. A write error in Writing sends the
update to Failed. When the battery runs low during the install phase, the update goes to Paused; when the device is
charging again, it returns to Writing.

After Switching, the device reboots into TrialBoot. When the health check passes, the update is Committed. When the
health check fails or times out, the bootloader falls back and the update is RolledBack. Committed, RolledBack, and
Failed all return to Idle; Failed does so only after a retry delay.

While the service is anywhere in the download or install phase, a health monitor runs at the same time. It starts in
Healthy, moves to Degraded when a probe fails, and back to Healthy when a probe passes.
