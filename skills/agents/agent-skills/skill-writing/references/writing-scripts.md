# Scripts in a skill

**Contents:** [Choose a command or a scripting language](#choose-a-command-or-a-scripting-language),
[Give the agent a small interface](#give-the-agent-a-small-interface),
[Keep the script self-contained](#keep-the-script-self-contained),
[Make the script reliable and safe to repeat](#make-the-script-reliable-and-safe-to-repeat),
[Call the script from `SKILL.md`](#call-the-script-from-skillmd), [Try the actual call](#try-the-actual-call), [Sources](#sources).

## Choose a command or a scripting language

Start with a short command for an existing tool. If the command downloads a package, as `uvx`, `pipx run`, and `npx` do,
write a fixed version into it. The program that runs the package and network access are then requirements, and an agent
such as Codex can block the network. Put a script in `scripts/` when the work needs several steps that easily go wrong,
results that are the same each time, or logic that agents keep rewriting.

- Choose shell for a few calls to existing tools or simple file work, on systems that have the right shell.
- Choose Python 3 for structured data, for checks with many rules, or for file work on several operating systems.
- For a project-specific skill, use the repository's language and tools if they make the script easier to run. For
  general use, prefer the language that makes the work clear and needs the least on the user's systems.
- For a language other than shell or Python, use its official documentation and the project's conventions.

## Give the agent a small interface

- Take input from arguments, files, named environment variables, or standard input. Read standard input only in calls
  that ask for it. Do not let the script ask questions while it runs, because nobody can answer and it will hang. Leave
  out progress displays, colors, and shell completion.
- Let `--help` show the purpose, the usage, what each argument means, the defaults that matter, one example call, and
  the exit codes that the caller needs. Make it end with 0, and work without task input or optional packages.
- Print results to standard output, and errors and other messages to standard error. Keep the output short and its
  format stable. Use JSON or CSV for data that another tool will read. For a large result, write a file that the caller
  names, or print a summary of limited length. Treat the output of a failed run as incomplete.
- End with 0 for success and another code for failure. Use separate codes when the agent needs different next steps,
  such as correcting an argument or setting up a missing tool. Say what failed, what was expected, and what to do next.
- Check the inputs, paths, and required tools before the script changes anything. Reject unclear input instead of
  guessing.
- Choose commands and options in the code, and pass each input value to a tool as a separate argument. A value that
  starts with `-` can be taken for an option. Put `--` before it if the tool supports that, or start a path with a
  folder, as in `./-name`.
- Before a write or deletion, check where the path really leads, including through symbolic links. Also check that the
  target is part of what the user asked for.

## Keep the script self-contained

A script in a skill for general use works when the skill's folder is installed alone on another computer or in another
environment. Otherwise, it can work for its author for months and fail for the first person who installs the skill
elsewhere.

- **Files:** use only the files in the script's own skill folder, the inputs that it is given, and files that the skill
  declares, such as a file of another skill or the settings file of a tool. Do not copy a declared file into the folder.
  Take its path, and the project's folder or file, as an argument. Do not search through parent folders for the project.
- **The author's project:** do not rely on its virtual environment, lock file, task runner, settings, or fixed
  interpreter version. Make each setting that the script needs an option, and name its default in `--help`.
- **Packages:** use only what the language brings with it, or name each package and its version inside the script. Then
  one command can install the packages and run the script. Python, Ruby, Deno, and Bun have a way to do this
  ([source][scripts]).

A script in a project-specific skill may use the files, tools, settings, and packages of its repository, so most of
these three rules do not bind it. Two things still hold: it gets the project's folder or file as an argument, and it
does not search through parent folders for the project.

## Make the script reliable and safe to repeat

- Find the script's own files from the location of the script, not from the current folder.
- Let the script check for each tool that it needs, unless the caller has already done so. If a tool is missing, let
  the error name it and the recommended way to install it. Check the version when a feature needs one. Fix the version
  of a package or tool when the result depends on it.
- Make a second call with the same input safe where possible. If a timeout or a failure halfway could mean that the
  change already happened, give the agent a way to check before it tries again.
- For a risky change, offer a preview, such as `--dry-run`, that uses the same inputs and rules as the real run.

## Call the script from `SKILL.md`

- At the step that needs the script, say whether to run it or to read it. For a run, give the command, its inputs, the
  folder to start in if that matters, the expected result, and what to do if it fails.
- In a skill for general use, the script's packages are requirements, and so is the program that runs it, such as Python
  or Node.js, unless that is a common tool. List the requirements near the top, with a way to install them, and check
  for them before the step that needs them. Also name them in `compatibility`. Common tools need no check in `SKILL.md`.
- If a requirement is missing, make the agent ask the user to install it or to allow the installation. If the user
  declines, give a tested fallback, or tell the agent to stop that step and report what remains.
- Name files relative to the skill folder, as in `scripts/count-keys.py`. But a session usually starts in the user's
  project, where that path does not exist (judgement). So let the agent put the full path into the command itself. Do
  not set a shell variable in one command and use it in the next, because some agents run each command in a new shell.

Single quotes protect spaces and `$` in a path, but an apostrophe in the path ends them. This example says what to do:

```markdown
This skill needs Python 3.11 or newer. Check with `python3 --version`. If it is missing or older, ask the user to
install it from python.org or with the system's package manager, or to allow you to do it.

To count the keys, run `python3 '<skill_dir>/scripts/count-keys.py' '<toml_file>'`. Replace `<skill_dir>` with the full
path of the folder that holds the `SKILL.md` you are reading, and `<toml_file>` with the full path of the file. Keep the
single quotes around each path, and write an apostrophe inside a path as `'"'"'`. The script prints the number of keys
as JSON. If it fails, its error says what to correct.
```

The example is for a Unix shell on Linux and macOS. For Windows, give a check and a command for PowerShell.

A command of this form worked once in Claude Code 2.1.358 and once in Codex CLI 0.180.0, with a space in the path
(2026-12-28). A path with an apostrophe was not tested in either.

## Try the actual call

From the folder where a session starts, try a normal call, `--help`, wrong input, a missing requirement, and a path with
spaces. Look at the exit code, at standard output and standard error, and at every file that the script touched. If the
script changes data, also try a second call and a failure before it finishes.

Try the systems, versions, and agents, such as Claude Code and Codex, that you can reach. Use the permissions that the
script will have, and report what you could not try. If the skill folder is a symbolic link, it can lead outside the
folders that a session may read.

## Sources

Adapted from [Using scripts in skills][scripts] and the [Agent Skills specification][spec] ([CC BY 4.0][cc]).
The section on executable skills in [Anthropic's best practices][anthropic] also covers clear errors, requirements, and
when to run a script.

[anthropic]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
[cc]: https://creativecommons.org/licenses/by/4.0/
[scripts]: https://agentskills.io/skill-creation/using-scripts
[spec]: https://agentskills.io/specification
