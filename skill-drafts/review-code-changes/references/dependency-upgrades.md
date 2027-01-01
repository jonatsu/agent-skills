# How to review a dependency upgrade

An upgrade is a change of code that nobody in the project wrote. Do these steps in the first pass, including when a
package is new or only the lock file changed. They replace the rule for generated files, which checks only whether a
lock file matches its source.

1. **List what changes.** Read the whole difference in the lock file and in the manifest. The lock file decides what
   is installed, so a version can change there while the manifest stays the same, and one upgrade can bring in many
   packages that the manifest does not name. List each package that is new, gone, or has another version, with both
   versions, and mark the direct dependencies. Without a lock file, use the manifest. Look for:
   - a new package, or an upgrade that has nothing to do with this one;
   - a package that now comes from another address or registry;
   - a checksum that changed while the version stayed the same;
   - a version that is lower than before;
   - a hand edit, or an entry that does not fit the manifest.
2. **Read the changelog of every version in between,** not only of the newest one, for each package on the list that has
   another version. Start with the direct dependencies. The version number proves nothing: a patch release can change
   behavior too. If a project has no changelog, read its release notes or compare the source of the two versions.
3. **Check each new direct dependency,** which has no old version to compare. Confirm that its name and address are
   those in its official documentation, because a fake package can have a similar name. Check that its license fits
   the project, and that the functions that the change calls do what the code assumes. The second pass asks whether
   the project needs it.
4. **Look for each change in this project.** Note each removed or renamed function, changed default, changed result, and
   new minimum version of the language or platform. Search the project for its uses, and check them like the callers of
   a changed function. For a package that is gone, search for what still uses it.
5. **Check what the tests prove.** Find the tests that run the project's code together with the real dependency. If a
   behavior that the project relies on changed and only a mock covers it, a test is missing.
6. **Look at the size.** If the change upgrades several packages that do not belong together, suggest one change for
   each, because a failure otherwise does not show which package caused it.

If you cannot open a changelog or the source, or there are too many to read, do not guess what changed. Name the
packages in the scope, and name what somebody has to read under "Next checks".

Recommend `security-review`, or a security review of another kind, when a package is new and its origin is unclear, its
address changed, or the upgrade is meant to close a security hole.

## Example of a finding

The project and the package are invented.

```markdown
**F1. Must fix, confidence High:** `package-lock.json:2140`

- **Problem:** `date-parts` goes from 3.4.1 to 3.5.0, which reads dates without a time zone as UTC and not as local
  time. `reports/daily.ts:22` passes such dates. In New York, an entry at 00:30 lands in the report of the day before.
- **Evidence:** the entry for 3.5.0 in the changelog, and the call in line 22. The tests use only dates with a time
  zone.
- **Fix:** Pass the time zone in `reports/daily.ts`. Add a test that runs with the time zone `America/New_York`: an entry
  at `2026-03-02T00:30` stays on March 2. With the bug, it lands on March 1. Without a fixed time zone, the test passes
  with the bug on a computer that is set to UTC or to a time zone east of it.
```
