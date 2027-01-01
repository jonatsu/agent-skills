# How to check that code is dead or duplicated

Use this before you call code dead or duplicated in a finding.

1. Confirm it in the version under review, with the language server's references and a text search over the whole
   repository, including hidden files.
2. Then search the ignored files in the folder. `git grep` skips them, `grep -rn` does not. A use in an ignored file can
   show that code is not dead, but proves no other finding, because ignored files belong to no version.
3. Call a public API dead only when its outside users are known.
