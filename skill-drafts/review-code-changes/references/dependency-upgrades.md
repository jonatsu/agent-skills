# How to review a dependency upgrade

An upgrade is a change of code that nobody in the project wrote. Do these steps in the first pass. They replace the rule
for generated files, which checks only whether a lock file matches its source.

1. **List what changes.** Take the old and the new version of each direct dependency from the manifest. Then read the
   whole difference in the lock file, because one upgrade can bring in many packages that the manifest does not name.
   Look for:
   - a new package, or an upgrade that has nothing to do with this one;
   - a package that now comes from another address or registry;
   - a checksum that changed while the version stayed the same;
   - a version that is lower than before;
   - a hand edit, or an entry that does not fit the manifest.
2. **Read the changelog of every version in between,** not only of the newest one. The version number proves nothing: a
   patch release can change behavior too. If a project has no changelog, read its release notes or compare the source of
   the two versions.
3. **Look for each change in this project.** Note each removed or renamed function, changed default, changed result, and
   new minimum version of the language or platform. Search the project for its uses, and check them like the callers of
   a changed function.
4. **Check what the tests prove.** Find the tests that run the project's code together with the real dependency. If a
   behavior that the project relies on changed and only a mock covers it, a test is missing.
5. **Look at the size.** If the change upgrades several packages that do not belong together, suggest one change for
   each, because a failure otherwise does not show which package caused it.

If you cannot open a changelog or the source, do not guess what changed. Say so in the scope, and name what somebody has
to read under "Next checks".

Recommend `security-review`, or a security review of another kind, when a package is new and its origin is unclear, its
address changed, or the upgrade is meant to close a security hole.

## Example of a finding

The project and the package are invented.

```markdown
**F1. Must fix, confidence High:** `package-lock.json:2140`

- **Problem:** `date-parts` goes from 3.4.1 to 3.5.0, which reads dates without a time zone as UTC and not as local
  time. `reports/daily.ts:22` passes such dates, so some entries land in the report of the wrong day.
- **Evidence:** the entry for 3.5.0 in the changelog, and the call in line 22. The tests use only dates with a time
  zone.
- **Fix:** Pass the time zone in `reports/daily.ts`. Add a test: an entry at 00:30 local time stays on its day.
```
