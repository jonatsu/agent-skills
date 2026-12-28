# Office Backup Design

Status: draft, revision 2, revised after review. Governing spec: [Office Backup Spec](../spec.md), revision 2.
See also the [operations notes](../operations.md).

## Decisions

- **Backup disk (BK-1).** The backup disk is a USB disk attached to the NAS, so the copy never crosses the network.
- **Nightly copy (BK-1).** A backup job on the NAS starts at 02:05, copies the shared files to the backup disk, and
  retries twice, two minutes apart, when the copy fails.
- **Failure alerts (BK-3).** A log collector on the gateway reads the backup job's log and sends the IT lead an email
  when the job reports a failure.
- **Clean shutdown (BK-4).** When the power fails, the switch tells the NAS to shut down within 5 minutes.

## Evidence

- **BK-1 and BK-2 (Must).** The backup job exits with status 0 each night.
- **BK-4 (Must).** Pulling the UPS plug in a test makes the NAS shut down cleanly within 5 minutes.
