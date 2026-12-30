# Shell scripts

**Contents:** [Choose a shell](#choose-a-shell), [Rules for both shells](#rules-for-both-shells),
[Rules and example for POSIX sh](#rules-and-example-for-posix-sh), [Rules and example for Bash](#rules-and-example-for-bash), [Sources](#sources).

Choose a shell first. Then read "Rules for both shells" and the one section for your shell. You do not need the other
one.

## Choose a shell

- Use POSIX `sh` for a short script that must run on systems with only a basic shell, such as small containers. If the
  script must also run in older shells, use only features that they have.
- Choose Bash if its features make the work simpler. You can expect it on a typical Linux or macOS desktop. Check for it
  if a system that the skill is for may lack it. The Bash that comes with macOS is 3.2. Indexed arrays, `[[ ... ]]`, and
  process substitution, `<(command)`, work there. Associative arrays and `mapfile` need Bash 4.0 or newer. If the script
  needs a newer version than 3.2, declare and check it.
- Put the matching first line in the file, `#!/bin/sh` or `#!/usr/bin/env bash`, and call the script with the same
  shell. POSIX `sh` has no arrays, `[[ ... ]]`, or process substitution.

## Rules for both shells

### Check failures

- If the failure of a command matters, check it with `if`, or say with `||` what happens then. Save `$?` at once if you
  need the exit code. After `if ! command`, `$?` is 0 in the failure branch, because `!` has reversed it. Print the
  error with `printf`, a fixed format, and `>&2`, and then exit with the code that you chose.
- `set -e` stops the script only at some failures. It ignores a failure in a condition, in most parts of `&&` and `||`
  lists, after `!`, and in every command of a pipeline except the last. In a function that is called in a condition, it
  can be off for the whole function, so check the important commands there yourself.
- `set -u` stops at a variable that is not set, but not at one that is empty. Use `${value-}` or `${1-}` for optional
  values, and check required values separately.
- A pipeline normally returns the exit code of its last command. If an earlier command matters, write its output to a
  temporary file, check it, and then read the file. The section for your shell says when `set -o pipefail` can do this
  instead.
- A loop at the end of a pipeline can run in a separate shell, and its changes to variables are then lost. If you need
  them, redirect a file into the loop instead.
- For command substitution, check an assignment of its own, such as `if result=$(tool); then ...`, because a command
  around it can hide the failure.

### Keep paths intact

- Quote each value, as in `"$path"`. Avoid `eval` and commands that you build as text from input. The section for your
  shell says how to keep a list of values.
- Some tools read an argument that is only `-` as standard input, even after `--`. Use `./-` for a file named `-`.
- To read text lines, use `while IFS= read -r line`, with the file redirected into the loop. If the last line may lack a
  newline, use `IFS= read -r line || [ -n "$line" ]` as the condition.
- Pass file names as arguments, for example with [`find`][posix-find] and `-exec ... {} +`, because a name can contain
  spaces and newlines. Do not collect names from the output of `ls` or in one string. Command substitution removes
  newlines at the end, and a shell variable cannot hold the NUL character.
- When the caller runs the script by its full path, `${0%/*}` is the folder of the script. If that path is a symbolic
  link to the script file, it is the folder of the link instead.

### Replace files safely

1. Check the exact destination. Decide what to do with links and which file permissions to keep. If another program
   could exchange files in that folder, use a folder that only you control.
2. Create the temporary file in the destination folder. Use `mktemp` where it exists, and check that it succeeded. The
   POSIX standard does not include it, so declare it if a system that the skill is for may lack it. Without it, create a
   private folder there with `mkdir -m 700`, which fails if the name exists, and put the file in it.
3. Once the temporary path is set, add a `trap` that cleans up when the script exits (condition `0`). In it, save the
   exit code first, and exit with that code at the end. Remove only files that this run created. If an interruption can
   leave files behind, handle it too.
4. Write and check the whole result in the temporary file, and set its permissions. Make sure that the destination is
   not a folder or a link to one. Then rename the file with `mv -f`, which asks no questions, on the same filesystem.

### Choose options of tools

Choose options that work on every system that the skill is for. GNU and macOS tools differ even when the shell is the
same.

| Tool | What to use |
| -- | -- |
| [`sed`][posix-sed] | After `-i`, GNU takes an optional suffix without a space, and macOS expects a suffix as a separate argument, which can be empty. Write the edit to standard output instead, and use the steps above. |
| [`date`][posix-date] | GNU reads a date with `-d`, and macOS with `-j` and `-f`. For the current UTC time, use `-u` and a format. To read a date, choose a tool that works on all the systems. |
| [`readlink`][posix-readlink] | The option `-f` differs between systems and versions. Check it if you need to follow links. |

### Check the script

Check the syntax with the command in the section for your shell. If [ShellCheck][shellcheck] is installed, run it too.
These checks cannot tell whether an option of a tool exists on another operating system.

## Rules and example for POSIX sh

- **Keep a list in the script's own arguments.** Add to it with `set -- "$@" "$path"`, and pass it as `"$@"`.
- **Use `set -o pipefail` only if each `sh` that the skill is for has it.** The option is in POSIX.1-2024
  ([source][posix-sh]), but an older `sh` may lack it. With it, a pipeline returns the code of the last command that
  failed, or 0 if none did.
- **Check the syntax** with `sh -n`, and use `-s sh` for ShellCheck. For the example, run these in the skill folder:
  `sh -n scripts/count-bytes.sh` and `shellcheck -s sh scripts/count-bytes.sh`.

**Example:** save this as `scripts/count-bytes.sh`. It checks its argument, its tool, and the result.

```sh
#!/bin/sh

if [ "${1-}" = --help ] && [ "$#" -eq 1 ]; then
    printf '%s\n' 'Count bytes in one regular file.' \
        'Usage: sh scripts/count-bytes.sh [--] <file>' \
        'Example: sh scripts/count-bytes.sh "input file.txt"' \
        'Exit: 0 success, 1 read failure, 2 bad arguments, 3 missing wc.'
    exit 0
fi

case ${1-} in
    --) shift ;;
    -*)
        printf '%s\n' 'Unexpected option. See --help or put -- before <file>.' >&2
        exit 2
        ;;
    *) ;;
esac
if [ "$#" -ne 1 ] || [ -z "$1" ]; then
    printf '%s\n' 'Pass one file path. See --help.' >&2
    exit 2
fi
if ! command -v wc >/dev/null 2>&1; then
    printf '%s\n' 'Missing wc. Install it with your system package manager and retry.' >&2
    exit 3
fi
if [ ! -f "$1" ]; then
    printf 'Cannot read "%s". Pass the path to a regular file.\n' "$1" >&2
    exit 1
fi
if wc -c < "$1"; then
    exit 0
fi
printf 'Could not count bytes in "%s". Check read access and retry.\n' "$1" >&2
exit 1
```

## Rules and example for Bash

- **Keep a list in an array.** Add to it with `args+=("$path")`, and pass it as `"${args[@]}"`, which gives the command
  one argument for each element ([source][bash-arrays]).
- **Do not combine `set -u` with an empty array** before Bash 4.4, because `"${args[@]}"` is then an error
  ([source][bash-changes]). This affects the Bash of macOS. Put an element that every run needs into the array first, or
  leave out `set -u`.
- **Use `set -o pipefail`** if an earlier command in a pipeline matters. The pipeline then returns the code of the last
  command that failed, or 0 if none did ([source][bash-set]).
- **Check the command inside a process substitution separately.** `done < <(command)` keeps a loop in the current shell,
  but the command runs at the same time as the loop ([source][bash-process]), and the loop does not report its failure.
- **To read a stream of file names,** separate them with the NUL character, which no name can contain, and read them
  with `IFS= read -r -d '' path` ([source][bash-read]). Check that the tool that writes the names can do this.
- **Check the syntax** with `bash -n`, in the Bash version that you support, and use `-s bash` for ShellCheck. For the
  example, run these in the skill folder: `bash -n scripts/list-files.sh` and
  `shellcheck -s bash scripts/list-files.sh`.

**Example:** save this as `scripts/list-files.sh`. It builds the arguments for `find` in an array, so that a folder or a
pattern with spaces stays one argument. It was tested on Linux with Bash 5.3.9: with spaces in names, a folder that
starts with a hyphen, a link to a folder, a missing folder, and no argument. ShellCheck 0.12.0 found no error. The
Bash 3.2 of macOS was not tested.

```bash
#!/usr/bin/env bash

if [[ ${1-} == --help && $# -eq 1 ]]; then
    printf '%s\n' 'List the files in a folder and its subfolders. Leave out names that match a pattern.' \
        'Usage: bash scripts/list-files.sh <folder> [<skip_pattern>...]' \
        "Example: bash scripts/list-files.sh 'my folder' '*.tmp' 'draft *'" \
        'Exit: 0 success, 1 read failure, 2 bad arguments.'
    exit 0
fi
if [[ -z ${1-} || ! -d $1 ]]; then
    printf 'Not a folder: "%s". Pass the path of a folder first. See --help.\n' "${1-}" >&2
    exit 2
fi

folder=$1
shift
# A name such as "-old" must not look like an option of find.
if [[ $folder != /* ]]; then
    folder=./$folder
fi

args=(-H "$folder" -type f)
for pattern in "$@"; do
    args+=(! -name "$pattern")
done

if find "${args[@]}"; then
    exit 0
fi
printf 'Could not read all of "%s". Check read access and retry.\n' "$folder" >&2
exit 1
```

## Sources

The [POSIX standard][posix-sh] and the [Bash manual][bash-manual], as of 2026-12-29, describe the options and features
named above.

Adapted from Joonas Onatsu's `bash-shell` and `posix-shell` material (MIT). Their topic outlines credit
[Yudhi Armyndharis][armyndharis], [wshobson/agents][wshobson], and [sickn33][sickn33].

[bash-manual]: https://www.gnu.org/software/bash/manual/bash.html
[bash-arrays]: https://www.gnu.org/software/bash/manual/bash.html#Arrays
[bash-changes]: https://tiswww.case.edu/php/chet/bash/CHANGES
[bash-process]: https://www.gnu.org/software/bash/manual/bash.html#Process-Substitution
[bash-read]: https://www.gnu.org/software/bash/manual/bash.html#Bash-Builtins
[bash-set]: https://www.gnu.org/software/bash/manual/html_node/The-Set-Builtin.html
[posix-sh]: https://pubs.opengroup.org/onlinepubs/9799919799/utilities/V3_chap02.html
[posix-find]: https://pubs.opengroup.org/onlinepubs/9799919799/utilities/find.html
[posix-sed]: https://pubs.opengroup.org/onlinepubs/9799919799/utilities/sed.html
[posix-date]: https://pubs.opengroup.org/onlinepubs/9799919799/utilities/date.html
[posix-readlink]: https://pubs.opengroup.org/onlinepubs/9799919799/utilities/readlink.html
[shellcheck]: https://www.shellcheck.net/
[armyndharis]: https://github.com/rmyndharis/antigravity-skills
[wshobson]: https://github.com/wshobson/agents
[sickn33]: https://github.com/sickn33/antigravity-awesome-skills
