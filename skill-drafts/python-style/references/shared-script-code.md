# How to share code between standalone scripts

When you run `python tools/report.py`, Python searches for imports in the folder of the script first, here `tools/`. It
does not search the folder where you typed the command. With `python -m tools.report`, it is the other way round: Python
searches the current folder first. The options `-P` (from Python 3.11) and `-I` switch both off.

## Choose how to share the code

Use the first way that fits:

1. **Keep the shared module beside the scripts.** Then `from report_format import format_row` works without any setup.
   Do not give the module the name of a module that the scripts import, such as `json.py`, because it would hide it.
2. **Make the folders a package, if the scripts must be in different folders.** Put an `__init__.py` into each folder.
   Start each script from the top folder of the repository, such as `python -m tools.reports.monthly`. File and folder
   names need underscores instead of hyphens, because they are now module names.
3. **Move the shared code into an installed package,** or into a local package that each script depends on by its path.
   This fits if scripts in several places or projects need it.
4. **Add the shared folder to the import path in the script.** Do this only if a program must start the script by its
   path and the folders cannot change, as with a script that a host application starts.

If the scripts list their dependencies in a `# /// script` block, each script also needs the dependencies of the shared
module in its own block. Runners read only the block of the script that they start.

A host application can start several scripts in one Python process. A module that one of them has loaded is then reused
for the next one, even if that script has a module of the same name in another folder. Give the shared module a name
that no other script uses for a module of its own.

## How to add a folder to the import path

```python
import sys
from pathlib import Path

# The host application starts this file by its path, so the shared folder is not on the import path.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

from report_format import format_row
```

- Change the number in `parents[1]` to match the folders. `parents[0]` is the folder of the script.
- Ruff accepts an import below a change of `sys.path`. Other code above the import, such as an assignment, triggers its
  rule E402. If the project's linter reports the import, add `# noqa: E402` with the reason.
- Add the shared folder to the import roots in the configuration of the type checker. Otherwise, the editor and the
  checker report the import as unresolved. The skill `python-typing` has more on this, if you have it.

## Check the imports

Start each script once in the way that its users or its host application start it, and from another folder if that can
happen. A script that only imports well in a test can still fail there.

## Sources

- [How Python sets the import path](https://docs.python.org/3/library/sys_path_init.html)
- [Python's command line](https://docs.python.org/3/using/cmdline.html)
- [Ruff rule E402](https://docs.astral.sh/ruff/rules/module-import-not-at-top-of-file/)
- [Scripts with inline metadata in uv](https://docs.astral.sh/uv/guides/scripts/)
