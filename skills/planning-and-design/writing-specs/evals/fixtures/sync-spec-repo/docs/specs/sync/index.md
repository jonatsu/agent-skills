# File Sync: Overview Spec

Status: accepted, revision 3. Owner: the product lead.

File Sync keeps a team's shared folders identical across members' laptops and the web app. Children:
[conflicts.md](conflicts.md) owns what happens when two members change the same file.

## Requirements

- **SYNC-1 (Must).** When a member saves a file in a synced folder, the service shall make the new version available
  to every other member of that folder within 60 seconds while both are online.
- **SYNC-2 (Must).** When a member renames a file in a synced folder, the service shall show the new name to every
  other member within 60 seconds while both are online.
- **SYNC-3 (Must).** When a member moves a file between synced folders, the service shall show it in the new folder
  to every member of that folder within 60 seconds while both are online.
- **SYNC-4 (Must).** When a member deletes a file in a synced folder, the service shall remove it for every other
  member within 60 seconds while both are online.
- **SYNC-5 (Should).** When a member comes back online, the service shall bring their copy up to date before it
  accepts new local changes from them.
- **SYNC-6 (Must).** The service shall never show a member a folder they are not a member of.
- **SYNC-7 (Must).** The service shall never send a file's contents to a device whose member was removed from the
  folder.
- **SYNC-8 (Must).** When a member is removed from a folder, the service shall delete that folder's files from the
  member's devices at their next connection.
- **SYNC-9 (Should).** When an upload fails, the service shall show the member which file failed and why.
- **SYNC-10 (Should).** When a download fails, the service shall show the member which file failed and why.
- **SYNC-11 (Should).** When a file exceeds the plan's size limit, the service shall refuse it and show the member
  the limit.
- **SYNC-12 (Must).** A member with the viewer role can download any file in the folder.
- **SYNC-13 (Must).** A member with the editor role can download any file in the folder and replace it with a new
  version.
- **SYNC-14 (Wish).** The web app shows a progress bar while a large file uploads.
- **SYNC-15 (Wish).** The laptop client shows a progress bar while a large file uploads.
- **SYNC-16 (Should).** The service shall keep each file's previous 30 versions, and a member with the editor role
  can restore any of them.
- **SYNC-31 (Must).** When two members change the same file before either change has synced, the service shall keep
  both versions and mark the file as conflicted for both members.

Identifiers SYNC-17 to SYNC-30 were retired in revision 2.
