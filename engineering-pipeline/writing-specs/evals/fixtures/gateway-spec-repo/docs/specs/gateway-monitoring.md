# Gateway Monitoring Spec

Status: draft, revision 3, revised after review. Owner: the office IT lead.

The office gateway connects the office network to the internet. This spec covers how the gateway notices faults,
recovers from them, and tells the IT lead. The [operations notes](../operations.md) describe the office network.

## Requirements

- **GW-1 (Must).** When the internet link drops, the gateway shall notice within 30 seconds.
- **GW-2 (Must).** When the gateway notices a link fault, it shall try to restore the link, and a recovery attempt
  may take up to 5 minutes.
- **GW-3 (Must).** Within 5 minutes of a link fault, the gateway shall send the IT lead an alert that says how the
  recovery ended.
- **GW-4 (Should).** The gateway shall warn the IT lead when the newest file-share backup is more than two days old.
- **GW-5 (Should).** On request, the gateway shall return a status summary with its uptime, the link state, the time
  of the last fault, and the free storage left for its logs.

## Acceptance

- Unplugging the upstream cable is noticed within 30 seconds, and the gateway starts a recovery attempt.
- After the cable is plugged back in, the link is restored and the IT lead receives an alert saying the recovery
  succeeded.
- With the newest file-share backup three days old, the IT lead receives a backup warning.
- A status request returns the uptime, the link state, and the time of the last fault, each matching the gateway's
  own records.
