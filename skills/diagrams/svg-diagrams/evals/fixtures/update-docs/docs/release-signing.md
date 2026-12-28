# Release Signing

A release bundle is built online, signed offline, and published online again. The signing key never touches a
networked machine.

## Build

CI runs on `build-01`, a VM in the office network running GitLab Runner 17.6. Each pipeline builds an unsigned update
bundle and uploads it over HTTPS 9000 to `artifacts-01`, a VM in the same network running MinIO
RELEASE.2026-11-20.

## Signing

The signing laptop sits in a locked room with no network connection, wired or wireless. A release manager copies the
unsigned bundle from the artifact store to a USB stick and carries it to the room. The signing key lives on a
hardware security key kept in the room's safe. The release manager plugs it into the laptop only while signing, then
returns it to the safe. The signed bundle goes back to the office network on the USB stick, and the release manager
uploads it to the update server.

## Publishing

The update server runs in the DMZ on `update-01`, a VM running two containers of hawkBit 0.5.0 behind nginx 1.26 as
the reverse proxy. The office network uploads bundles to it over HTTPS 443. Devices in the field fetch updates from it
over HTTPS 443 from the internet.
