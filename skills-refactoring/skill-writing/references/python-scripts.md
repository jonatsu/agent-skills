# Python 3 scripts

**Contents:** [Set up the runtime and packages](#set-up-the-runtime-and-packages),
[Handle arguments, files, errors, and output](#handle-arguments-files-errors-and-output), [Call another program](#call-another-program),
[Replace a file safely](#replace-a-file-safely), [Example of a Python script](#example-of-a-python-script).

## Set up the runtime and packages

- **Start every Python script with the line `#!/usr/bin/env python3`.** On Linux and macOS, it says which program runs
  the file when it is started by its path: the first `python3` in the user's `PATH` ([source][unix]). The only exception
  is a script that runs with `uv`, as described below.
- **Set the executable bit only if something starts the script by its path alone,** as in `'./scripts/<name>.py'`. Use
  `chmod +x 'scripts/<name>.py'` ([source][unix]). `SKILL.md` can call a script that needs no packages as
  `python3 'scripts/<name>.py'`, which works without the bit. Prefer that call in a skill, because the bit can get lost
  when the folder is copied or downloaded (judgement).
- **Declare Python 3 in `SKILL.md` and check for it, except in a skill that is only for Linux.** There, `python3` is a
  common tool. If the script needs a newer version than a typical Linux desktop has, or you are not sure, declare and
  check that version there too.
- To check on Linux and macOS, run `python3 --version`. If Python is missing or too old on any system, recommend an
  installation from [python.org][downloads].
- **To check on [Windows][windows],** run `py --list`, which only lists the installed versions. Do not start with
  `py --version`, because a command that starts Python can install it when none is there.
  - If the list has a supported version, call the script with that version, for example with `py -3.12` before the path
    of the script.
  - If the list is empty, do not run `python` either, because it can install Python too.
  - If `py` is missing, run `python --version`. If the version is supported, call the script with `python`.
- Name the oldest Python version that the script works with. In the script, check `sys.version_info` before you import
  anything that needs that version, and say in the error which version to use. Write the file in syntax that older
  versions can read too. Otherwise, they stop with a syntax error before they reach the check.
- Use only the standard library by default. For YAML, PDF, or spreadsheets, a package can be worth it, because Python
  has no standard reader for them. If the task allows it, prefer an input that Python can read, such as CSV for tables.
- If the script needs a package, name it in a [PEP 723][pep] block at the top of the script. This one is for a script
  that reads PDF files and runs with `uv`:

  ```python
  #!/usr/bin/env -S uv run --script
  #
  # /// script
  # requires-python = ">=3.11"
  # dependencies = ["pypdf>=5,<6"]
  # ///
  ```

  With this first line, the script also runs with `uv` when it is started by its path ([source][uv-scripts], tested
  with uv 0.13.13 on Linux). That needs the executable bit, but `uv run 'scripts/<name>.py'` does not. If the skill
  uses `pipx run`, keep `#!/usr/bin/env python3` as the first line.

  Allow only package versions that the script works with. Run the script with `uv run` or `pipx run`. Plain `python3`
  ignores the block, and the import then fails if the package is missing. In `SKILL.md`, declare `uv` or `pipx`, and
  the network access for the first run. `uv lock --script` with the path of the script also fixes the exact versions of
  all packages, in a file next to the script. The commands `uv run`, `pipx run`, and `uv lock` are from the
  [agentskills.io guide][scripts] and were not tested.
- Give your own modules names such as `report_format.py`. A file next to the script with the name `json.py` or
  `argparse.py` can hide the standard module, because Python [looks in the script's folder first][imports].

## Handle arguments, files, errors, and output

- Use [`argparse`][argparse]. Set `allow_abbrev=False`, so that a shortened option cannot select another one. The
  parser reports wrong usage on standard error and ends with 2. If only certain values make sense, use `choices` or
  check them yourself.
- Use [`pathlib.Path`][pathlib] for paths. Find bundled files with `Path(__file__).resolve().parent`, the real folder
  of the script. Use `encoding="utf-8"` for text unless the format needs another encoding. Open files that are not text
  in binary mode.
- Catch the errors that you expect, such as a missing file, a permission error, or bad input data. Name the input and
  the fix. Do not catch other errors, so that a bug shows its full error message.
- For structured results, print one JSON value and a newline with [`json`][json]. If a result can be infinity or NaN
  ("not a number"), set `allow_nan=False` and handle the error, because JSON has no such values.

## Call another program

Use [`subprocess.run`][subprocess] with a list of arguments, `shell=False`, `check=True`, and a timeout in seconds
that fits the work. Set `stdin=subprocess.DEVNULL` if the program needs no input. Capture its output if that would get
mixed into your result. Catch `FileNotFoundError`, `subprocess.CalledProcessError`, and `subprocess.TimeoutExpired`
where they can occur. Report which program failed and what to do next. On Windows, do not pass user input to batch
files, because the system can run them through a shell even with `shell=False`.

## Replace a file safely

To replace a file, make a [`TemporaryDirectory`][tempfile] with `dir=destination.parent` in a `with` block. Write the
new file inside it and close it, so that you see a failed write before the old file is replaced. Check the contents, and
set the file permissions that it needs. Then move it to the destination with [`os.replace`][replace], which needs both
on the same filesystem. The temporary folder is removed when the block ends, even after an error. If the old file must
survive a power failure, or several programs can write it at the same time, this is not enough.

## Example of a Python script

Save this as `scripts/count-keys.py`. It reads a small TOML 1.0 file and reports the number of top-level keys. It needs
Python 3.11 or newer for [`tomllib`][tomllib].

```python
#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
import sys


def main():
    if sys.version_info < (3, 11):
        print("Python 3.11 or newer is required. Select a newer Python and retry.", file=sys.stderr)
        return 3

    import tomllib

    parser = argparse.ArgumentParser(
        description="Count top-level keys in a small UTF-8 TOML file.",
        epilog='Example: python3 scripts/count-keys.py "input file.toml". '
               "Exit: 0 success, 1 unreadable or invalid file, 2 usage, 3 old Python.",
        allow_abbrev=False,
    )
    parser.add_argument("file", type=Path, help="path to a TOML 1.0 file")
    args = parser.parse_args()
    try:
        if not args.file.is_file():
            raise OSError("expected a regular file")
        data = tomllib.loads(args.file.read_text(encoding="utf-8"))
    except OSError as error:
        print("Cannot read {!r} ({}). Check the path and read access.".format(
            str(args.file), error), file=sys.stderr)
        return 1
    except (UnicodeError, tomllib.TOMLDecodeError) as error:
        print("Invalid TOML in {!r} ({}). Pass a valid UTF-8 TOML file.".format(
            str(args.file), error), file=sys.stderr)
        return 1

    print(json.dumps({"top_level_keys": len(data)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

[argparse]: https://docs.python.org/3/library/argparse.html
[downloads]: https://www.python.org/downloads/
[imports]: https://docs.python.org/3/library/sys_path_init.html
[json]: https://docs.python.org/3/library/json.html
[pathlib]: https://docs.python.org/3/library/pathlib.html
[pep]: https://peps.python.org/pep-0723/
[replace]: https://docs.python.org/3/library/os.html#os.replace
[scripts]: https://agentskills.io/skill-creation/using-scripts
[subprocess]: https://docs.python.org/3/library/subprocess.html
[tempfile]: https://docs.python.org/3/library/tempfile.html
[tomllib]: https://docs.python.org/3/library/tomllib.html
[unix]: https://docs.python.org/3/using/unix.html#miscellaneous
[uv-scripts]: https://docs.astral.sh/uv/guides/scripts/
[windows]: https://docs.python.org/3/using/windows.html
