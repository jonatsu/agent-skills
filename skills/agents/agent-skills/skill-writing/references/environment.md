# What a skill needs from its environment

The commands here are examples and were not tested. Where no source is named, the advice is judgement. "All four points"
means the four points of "Skill types and what they may rely on" in `SKILL.md`: list it, check for it, recommend an
installation, and ask the user if it is missing.

**Contents:** What self-contained means, What counts as a dependency, How to declare and check a dependency, How to
handle dependencies in a project-specific skill, How to install one skill in several agents, How to find hidden
assumptions, Sources.

## What self-contained means

A skill for general use is self-contained, including scripts and other bundled material. It works when its folder is
installed alone on another computer or in another environment.

- **The skill's own files are all in its folder.** If the skill needs a file from your project, put a copy in
  the folder. Do this only if the license allows it. A symbolic link that leads out of the folder is not enough, because
  its target can be missing on the other computer.
- **Files that belong to the user's task are inputs.** The skill may use them, wherever they are.
- **Tools and other skills are declared, not bundled.** A self-contained skill can still need them, as "How to declare
  and check a dependency" says. This also holds for their files: declare a file of another skill, or the settings file
  of a tool, and do not copy it.

A project-specific skill does not have to be self-contained. For example, one that runs its repository's commands can be
agent-agnostic, but it is not self-contained.

## What counts as a dependency

Anything that must exist outside the skill folder: a program, a language runtime, a package, an environment variable, a
path, a setting, a signed-in account, a running service, network access, a connected tool, or another skill.

| Example | Common tool, or declare it? |
| -- | -- |
| `cp`, `sort`, `sed`, `jq`, `python3` in a skill for Linux | Common |
| PowerShell in a skill for Windows | Common |
| `git`, `curl` | Common. Nearly everyone who works with agents has them |
| Python in a skill that is not only for Linux, Node.js, and any package for them | Declare. They can be missing |
| `gh`, `docker`, `kubectl` | Declare. They need an account, a service, or a setup |
| `uv`, `mise`, `pandoc` | Declare. Many computers do not have them |
| An internal company tool | Declare the tool, the account, and the access that it needs, such as the company network. The skill can still be for general use |

Decide in this order:

1. **Always declare and check** the skill's own special tool, and each version, package, account, service, variable,
   path, or setting that it needs. This also holds for a common tool: if a step needs a specific version of `git`, or an
   account for it, declare and check that part.
2. **A common tool needs no check.** You would expect to find it installed on a common desktop OS install. `git` and
   `curl` count as common too, although some desktop systems do not include them. If one is missing, the command fails
   with a clear error, and the agent can ask the user to install it or how to proceed.
   The Linux examples above are in the default desktop images of Ubuntu 24.04 and 26.04
   ([package lists][ubuntu], checked on 2026-12-28). Fedora and Windows were not checked, but the same rule holds there.
3. **If in doubt,** declare it.

A common tool must be common on every system that the skill is for. Its options can also differ: `sed -i` does not work
the same way on Linux and macOS. Name the system in the skill, or use only options that work on all of them. If an
agent runs skills on its vendor's servers instead of the user's computer, look in its documentation for the tools that
are there.

## How to declare and check a dependency

Put a short list near the top of the skill, and the check before the first step that needs the item. This example is for
Linux and macOS. For Windows, give the checks for PowerShell, such as `Get-Command pandoc` and
`Test-Path Env:REPORT_API_TOKEN`.

```markdown
## What this skill needs

This skill is for Linux and macOS.

- **`pandoc`**, to convert the report. Check: `command -v pandoc`. Recommended installation: the `pandoc` package of the
  system's package manager.
- **`REPORT_API_TOKEN`**, an environment variable with an access token. Check that it is set, without showing its value:
  `test -n "$REPORT_API_TOKEN"`. The user creates the token in the account settings of the report service.

Check both before step 2. If one is missing, do not work around it. Tell the user what is missing and why it is needed.
Ask them to set it up, or, for `pandoc`, to allow you to install it. If they decline, stop before step 2 and report what
remains.
```

- Check what the step really needs. If the version matters, check the version. If the tool needs an account, check that
  the user is signed in.
- For another skill, the check is to look for its name in the agent's list of skills. Say where to install it from. Once
  that skill is declared, you may name one of its files together with the skill, such as "`references/api.md` of the
  skill `call-billing-api`". Do not write a fixed path to it.
- Give one recommended installation, not a list. Prefer the tool's own instructions or the system's package manager.
- An installation changes the user's computer, so make the agent ask first. The settings of Claude Code, Codex, or
  another agent can also block commands or the network. If they block the installation, make the agent report that and
  not try to get around the limit.
- For a requirement such as a package or network access, also fill in the `compatibility` field, which holds up to 500
  characters.

## How to handle dependencies in a project-specific skill

A project-specific skill is made for one repository and kept in it. It may use the repository's tools without declaring
them. If a tool that the repository already declares is missing, make the agent use the repository's documented setup.
Let it add or change a dependency only if the user asked for that or agreed. Both hold only within the permissions of
the session and the repository's rules. If those do not allow it, make the agent ask the user first. After an
installation, make the agent say which files changed, because such commands can edit files in the repository.

**For a tool that the repository already declares,** look for the documented setup, for example in its `README.md` or
`CONTRIBUTING.md`, and write that command into the skill.

**For a dependency change that the user asked for or agreed to,** the table has examples. The lock file or configuration
file shows which tool the repository uses. Make the agent use that tool and not add a second one, such as an npm lock
file in a pnpm repository.

| The repository has | Example |
| -- | -- |
| `uv.lock` | `uv add --dev <package>` ([source][uv-add]) |
| `package-lock.json`, `pnpm-lock.yaml`, or `yarn.lock` | `npm install --save-dev <package>` ([source][npm-install]), `pnpm add -D <package>` ([source][pnpm-add]), or `yarn add --dev <package>` ([source][yarn-add]) |
| `Cargo.toml` | `cargo add --dev <crate>` ([source][cargo-add]) |
| `go.mod` | `go get -tool <package>@<version>`, then `go tool <name>`, from Go 1.24. `<package>` is the full package path, such as `golang.org/x/tools/cmd/stringer` ([source][go-tool]) |
| A .NET tool manifest, `dotnet-tools.json` | `dotnet tool install <name> --version <version>` ([source][dotnet-tool]) |
| `flake.nix` with a development shell | Add the package to the shell in `flake.nix`. Make the agent run each command that needs it as `nix develop --command <command>`, because `nix develop` alone opens an interactive shell ([source][nix-develop]) |
| `.devcontainer/` or a `Dockerfile` | Add the tool to that file, and ask the user to rebuild the container. A tool installed by hand is lost at the next rebuild ([source][dev-container]) |
| `mise.toml` | `mise use <tool>@<version>` ([source][mise-use]) |

The options `--dev`, `--save-dev`, and `-D` are for a package that only the development needs. Leave them out for a
package that the project's own code uses.

If the skill is later copied out of the repository, it becomes a skill for general use, and all of the rules above
apply.

## How to install one skill in several agents

This section is for a skill that several agents use, such as Claude Code and Codex.

Keep one source folder, so that the agents do not get different versions. If the project already has a folder for
skills, the source goes there, and the other agents still need a link or a copy. "Where skills live" in each agent's
file names the folder where that agent looks.

- **In a repository:** put a relative symbolic link to the source folder where each other agent looks. An absolute path
  would work on only one computer. The link reaches other computers only after a commit. Tell the user so, and commit it
  only if they asked for a commit. This example is for a Unix shell and starts in the root of the repository. The source
  folder is the one that Codex reads, and the link is for Claude Code:

  ```sh
  mkdir -p .claude/skills
  ln -s ../../.agents/skills/my-skill .claude/skills/my-skill
  ```

- **Where Git does not create links:** if `core.symlinks` is false, Git checks out a link as a small text file
  ([source][git-config]). The skill is then missing in that agent. If this can happen on a computer that uses the
  repository, put a copy in each place instead. Tell the user that both must stay the same.

- **For general use:** tell the user, for each agent that they named, in which folder to install the skill. On one
  computer, a link to one source folder works there too.

## How to find hidden assumptions

In points 3 and 4, always use safe inputs and a disposable target, because the commands can otherwise change real data.
Neither a container nor a short `PATH` protects a real database or service. Skip each command that you cannot confine to
such a target, and report it.

1. **Read it as someone on a new desktop computer.** Go through `SKILL.md`, the reference files, and the scripts. List
   every command, import, environment variable, path, address, account, and setting. Each one must be bundled with the
   skill, given by the user, a common tool, or declared and checked with all four points.
2. **Look for traces of your own computer:** absolute paths, a user name, shell aliases, personal settings, and tools
   that you installed for something else. In a skill for general use, also look for anything that leaves the skill
   folder and is neither an input nor declared: a path to your project or to another skill, `..` in a path, and a search
   through parent folders.
3. **Run it in a minimal environment,** such as a fresh container, virtual machine, or user account with only the
   operating system. Copy only the skill folder and the inputs there. A session that follows the skill there is a test
   run, so agree on it with the user first. Check that the run notices what is missing and asks, and does not fail
   halfway. Then install the item in the recommended way, and check that the skill works.
   Such an environment can also lack common tools, such as `git` in a container. That is not a fault of the skill, so
   install them and run it again.
4. **If you have no such environment,** run the commands of the skill with few variables and a short `PATH`. In a Unix
   shell: `env -i HOME="$(mktemp -d)" PATH=/usr/bin:/bin sh -c '<command>'`. This is weaker, because it still finds
   every program in those two folders.

Validators do not replace these steps.

## Sources

[Using scripts in skills][scripts] (agentskills.io, CC-BY-4.0), and the section on installed tools in [Anthropic's best
practices][anthropic-best]. Both say to state what a skill needs instead of assuming it. The table of installation
examples follows the pages linked there, as of 2026-12-29.

[anthropic-best]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
[cargo-add]: https://doc.rust-lang.org/cargo/commands/cargo-add.html
[dev-container]: https://code.visualstudio.com/docs/devcontainers/create-dev-container
[dotnet-tool]: https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-tool-install
[git-config]: https://git-scm.com/docs/git-config
[go-tool]: https://go.dev/doc/modules/managing-dependencies
[mise-use]: https://mise.jdx.dev/cli/use.html
[nix-develop]: https://nix.dev/manual/nix/latest/command-ref/new-cli/nix3-develop
[npm-install]: https://docs.npmjs.com/cli/v11/commands/npm-install
[pnpm-add]: https://pnpm.io/cli/add
[scripts]: https://agentskills.io/skill-creation/using-scripts
[ubuntu]: https://releases.ubuntu.com/
[uv-add]: https://docs.astral.sh/uv/concepts/projects/dependencies/
[yarn-add]: https://yarnpkg.com/cli/add
