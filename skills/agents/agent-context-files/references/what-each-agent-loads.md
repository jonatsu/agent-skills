# What each agent loads

"Tried" marks what was tried on 2027-01-01 with Claude Code 2.1.358 and Codex 0.180.0. Everything else was read in the
documentation or source on 2026-12-04, and not tried: Claude Code 2.1.336, Codex 0.174.0, OpenCode 2.4.4 and 1.19.6, Pi
1.8.0, and Oh My Pi 19.4.3. Antigravity's documentation was read on 2027-01-01.

Before you rely on something that was not tried, or for an agent that is not listed, look in the agent's documentation.
Say what you could not check.

| Agent | In the start folder and above | Nested file below the start folder | Rule in `.agents/rules` |
| -- | -- | -- | -- |
| Claude Code | `CLAUDE.md`. `AGENTS.md` only if there is no `CLAUDE.md` | When it reads a file in that folder, with a `CLAUDE.md` link beside the `AGENTS.md` (tried) | Through the link `.claude/rules`: with `paths`, when it reads a matching file, otherwise in every session (tried) |
| Codex | `AGENTS.md`, from the root of the repository down (tried) | No (tried) | No (tried) |
| OpenCode 2 | `AGENTS.md`. `CLAUDE.md` only in a folder without `AGENTS.md` | When it reads a file or lists a folder there | No |
| Pi | `AGENTS.md`, otherwise `CLAUDE.md` | No | No |
| Oh My Pi | Both names, one file for each folder | No, but its prompt can list the paths | Only with the fields `globs` and `description` |
| Antigravity | `AGENTS.md`, up to the root of the repository | No | Skips a rule without the field `trigger` |

An agent that does not load a nested file or a rule by itself depends on the table in the root file. Do not add the
fields of Oh My Pi and Antigravity, because this skill does not support them yet.

To see what an agent loaded, use `/context` in Claude Code. In another agent, start a new session and ask which
instruction files it has.

## Claude Code

- It reads `AGENTS.md` by itself since version 2.1.277, but not if the start folder or a folder above it has a
  `CLAUDE.md`, a `.claude/CLAUDE.md`, or a `CLAUDE.local.md`. So keep the `CLAUDE.md` link.
- `CLAUDE.local.md` holds the personal instructions of one user. Leave it alone.
- It replaces an `@` import, such as `@docs/testing.md`, with the text of that file, including in an `AGENTS.md`. It
  ignores an `@` inside backticks or a fenced code block.
- An `@` import can itself import files, up to four levels deep.

## Codex

- It reads the files once, at the start. Start a new session after a change.
- An `AGENTS.override.md` replaces the `AGENTS.md` in the same folder.
- It does not follow an `@` import, and sees only the path. This was read in the source of 0.180.0.
- All files together may have 32 KiB by default (`project_doc_max_bytes`). Codex cuts the file that goes over, and skips
  the ones after it.
- It reads `CLAUDE.md` only if its setting `project_doc_fallback_filenames` names that file.
- `.codex/rules` says which commands may run. It holds no instructions.

## OpenCode, Pi, and Oh My Pi

- **OpenCode:** the list `instructions` in its configuration can load more files. Version 1 takes all files of the first
  name that it finds, so an `AGENTS.md` in the root hides a `CLAUDE.md` in a folder below.
- **Pi:** an `AGENTS.override.md` comes before the `AGENTS.md` in the same folder. Pi also reads the folders above the
  repository.
- **Oh My Pi:** it also reads `.omp/AGENTS.md`, `.agents/AGENTS.md`, and `.claude/CLAUDE.md`. With the setting
  `includeWorkspaceTree`, its prompt lists each `AGENTS.md` up to four levels down, but not for subagents. How it treats
  a linked file is not known.
