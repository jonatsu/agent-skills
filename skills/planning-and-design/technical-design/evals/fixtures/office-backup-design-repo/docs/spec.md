# Office Backup Spec

Status: accepted, revision 2. Owner: the office IT lead.

The office keeps its shared files on a network storage box (the NAS). This spec covers backing them up.

## Constraints

- The gateway runs only routing and the firewall. Nothing else is installed on it, because it has little memory and
  every extra service has taken the office offline before.

## Requirements

- **BK-1 (Must).** Every night, the shared files are copied to the backup disk.
- **BK-2 (Must).** A backup can be restored: a file deleted today can be brought back from last night's copy.
- **BK-3 (Should).** When a backup fails, the IT lead gets an alert by the start of the working day.
- **BK-4 (Must).** On a power cut, the NAS shuts down cleanly before its battery runs out.
- **BK-5 (Should).** Copies older than 30 days are deleted from the backup disk, so it never fills up.
