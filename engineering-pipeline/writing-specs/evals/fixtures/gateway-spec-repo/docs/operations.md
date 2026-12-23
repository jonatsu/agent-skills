# Office Network Operations

The office network has three machines that matter here: the gateway, the file server, and the backup server.

- The gateway connects the office to the internet and routes traffic between the office machines.
- The file server holds the office file share.
- The backup server copies the file share every night and keeps its own backup logs. Only the backup server and the
  IT lead's laptop can read those logs; the gateway routes the backup traffic but cannot see its contents or results.
