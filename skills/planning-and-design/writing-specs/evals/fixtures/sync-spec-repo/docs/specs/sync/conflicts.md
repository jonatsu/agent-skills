# File Sync: Conflicts

Status: accepted, revision 2. Owner: the product lead. Part of the [File Sync overview](index.md).

This part covers what members see and can do when a file is conflicted, as SYNC-31 defines it.

## Requirements

- **CONF-1 (Must).** When SYNC-31 marks a file as conflicted, the service shall show both versions to every member
  of the folder, each labelled with the member who saved it and when.
- **CONF-2 (Must).** A member with the editor role, as SYNC-13 defines it, can resolve a conflict by choosing one
  version or saving a merged one; a member with the viewer role, as SYNC-12 defines it, cannot.
- **CONF-3 (Should).** When a conflict is resolved, the service shall keep the version that was not chosen among the
  file's previous versions.
