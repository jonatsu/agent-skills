# Receiving Agreement

The receiving desk owns the interchange format. Both readers accept 24-byte records with a final LF byte included in the
24 bytes. A trailing CR makes the older reader reject the whole bundle. Keep both readers in service until the receiving
desk signs off on a format change.

For each exporter release, feed the same exported sample bundle to the two readers. Each must report the original label
count and display the original label text. Also inspect the bytes to confirm each record is 24 bytes and ends in LF with
no CR.
