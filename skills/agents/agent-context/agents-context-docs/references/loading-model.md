# Client Loading Adapters

Use this reference only when topology or verification depends on client behavior. Treat the known adapters as
maintained defaults for their stated conditions, not as universal rules.

## Contents

- Capability discovery
- Known compatibility default
- What loads by itself and what needs a route
- Known client details: Claude Code, Codex, OpenCode, Pi, Oh My Pi
- Skill and rule directories
- Portable degradation

## Capability Discovery

For each target client, determine:

- canonical repository-local filenames and precedence;
- root and nested-file discovery;
- include or pointer behavior;
- path or glob scoping;
- size limits and truncation;
- reload behavior and any live loaded-context inspection;
- symlink support in both the client and target filesystem.

Prefer current vendor documentation, local help, or a controlled observation. Record the client version and
evidence date when the result can drift. If evidence is unavailable, state what is unknown and use only
verified capabilities. Do not invent an adapter or claim complete coverage.

Refresh an adapter when the client changes materially, evidence conflicts, or setup verification fails.
Ordinary content updates do not require repeated online research.

## Known Compatibility Default

For repositories targeting Claude Code, Codex, OpenCode, Pi, and Oh My Pi on a filesystem with symlinks, use a real
`AGENTS.md` and a sibling `CLAUDE.md` symlink to it. Every client then reads the same content:

| Repository state | Claude Code | Codex | OpenCode | Pi | Oh My Pi |
| -- | -- | -- | -- | -- | -- |
| `AGENTS.md` only | read since 2.1.277 *(documented)* | read *(documented)* | read *(documented)* | read *(source)* | read *(documented)* |
| `CLAUDE.md` only | read *(documented)* | not read unless configured | fallback when `AGENTS.md` is absent *(documented)* | read *(source)* | read *(documented)* |
| Both real and divergent | `CLAUDE.md` only | `AGENTS.md` | `AGENTS.md` | `AGENTS.md` *(source)* | one of them *(unverified which)* |
| One real and one symlink | same content | same content | same content | same content | same content *(unverified)* |

Keep the symlink even though current Claude Code reads `AGENTS.md` alone. Claude Code reads `CLAUDE.md` only on
versions before 2.1.277, in some first sessions after an upgrade, and when its `AGENTS.md` plugin is disabled.

When creating the pair, make `AGENTS.md` real and use `ln -s AGENTS.md CLAUDE.md`. Never use `ln -f` or
replace an existing real file. If symlinks are unsupported, preserve one canonical source and use the least
duplicative verified adapter available; report any synchronization burden. A Windows checkout with `core.symlinks` off
writes the symlink as a small file holding its target path. There, a real `CLAUDE.md` holding only `@AGENTS.md` imports
the full file into Claude Code; keep nothing else in it.

Sources, read 2026-12-04: Claude Code memory documentation (<https://code.claude.com/docs/en/memory>, latest release
2.1.336), the Codex `AGENTS.md` guide (<https://developers.openai.com/codex/guides/agents-md>) and source at
`rust-v0.174.0`, OpenCode documentation (<https://opencode.ai/docs/rules/>) and source at `v2.4.4` and `v1.19.6`, Pi
source at `v1.8.0`, and Oh My Pi source and documentation at `v19.4.3`. The installed client versions were not checked.

## What Loads by Itself and What Needs a Route

A route in the always-loaded instruction file (the `AGENTS.md` or `CLAUDE.md` an agent loads in every session) is
guidance the agent may ignore. Measured sessions show agents reach most documents by search or by links between
documents, and take a route from the always-loaded file for a minority of reads. So deliver a rule by the strongest
mechanism the target clients share:

- **Every session needs it:** the always-loaded file itself, as one imperative line.
- **Work in one subtree needs it:** a nested `AGENTS.md` with its `CLAUDE.md` symlink, plus a plain list link to it
  from the always-loaded file. Claude Code and OpenCode load a nested file once the agent reads a file in its subtree.
  Oh My Pi lists nested `AGENTS.md` paths to a depth of four in its prompt and tells the agent to read them before
  changes there, when `includeWorkspaceTree` is on, and never for subagents. Codex and Pi never load a file below the
  working directory, so a session started at the root needs the link.
- **Work on matching files needs it, Claude Code only:** a path-scoped rule (below), with the same link as the
  portable fallback.
- **Evidence or reference read at need:** a routed document that is also findable by search.

## Known Client Details

### Claude Code

- Reads `CLAUDE.md` and `CLAUDE.local.md` from the working directory and every directory above it at launch.
  Reads `AGENTS.md` instead, since 2.1.277, only when no `CLAUDE.md`, `.claude/CLAUDE.md`, or `CLAUDE.local.md`
  exists in the working directory or any directory above it; the test is global, not per directory. The **Project
  instructions** setting changes which files load.
- Loads a subdirectory's `CLAUDE.md` once Claude reads, writes, or edits a file in that subdirectory. In a
  subdirectory with no `CLAUDE.md` it loads that subdirectory's `AGENTS.md`. The documentation counts a single-file
  `cat` or `head` through Bash; an issue report for 2.1.250 found only the Read tool triggered loading, and 2.1.336 was
  not tested.
- Skips a launch-time file over 4 MiB. Cuts an on-demand file, such as a subdirectory file, an import of one, or a
  rule, at 40,000 characters, or at 150,000 to 200,000 characters with the 1M-token context, and adds a note to read
  the rest.
- `@path` imports expand recursively to a depth of four hops, relative to the importing file. An import
  organizes a long file but does not reduce its context cost, because the imported file loads with it.
- Path-scoped rules are files under `.claude/rules/` with a `paths` frontmatter field of glob patterns. One loads
  when Claude reads, writes, or edits a matching file, including through a symlinked path. `paths` is the only
  rule-file field Claude Code reads, and a `.claude/rules` directory inside a subdirectory loads on demand.
- The documentation targets "under 200 lines per CLAUDE.md file" because "Longer files consume more context and
  reduce adherence", and warns that of two contradicting instructions, "Claude may pick one arbitrarily".
- `/context` reports the loaded memory files; `/doctor prompt-audit` (2.1.283 and later) reports stale,
  missing-reference, and conflicting instructions without editing them.

### Codex

- Builds the instruction chain once per run, or once per interactive session; restart to pick up edits.
- Reads `~/.codex/AGENTS.override.md`, or else `~/.codex/AGENTS.md`, then walks from the project root down to the
  working directory. The project root is the nearest ancestor holding an entry of `project_root_markers`, which
  defaults to `.git`. In each directory it takes the first of `AGENTS.override.md`, `AGENTS.md`, and any name in
  `project_doc_fallback_filenames`, one file per directory. Files nearer the working directory come later and
  override earlier guidance.
- Does not read files below the working directory, and does not read `CLAUDE.md` unless it is listed as a
  fallback name.
- Shares one budget, `project_doc_max_bytes`, 32 KiB by default, across the chain. It truncates the file that exceeds
  what remains, with a warning, skips later files once the budget is spent, and skips empty files. Runtime
  `@`-include expansion is not documented.
- `.codex/rules` holds execution policy, which controls which commands may run. It does not hold instructions.
- Delivers the chain as a message headed "# AGENTS.md instructions". To list what loaded, run
  `codex --ask-for-approval never "Show which instruction files are active."`.

### OpenCode

Two major versions differ materially. V2 is the current line (2.4.4); the newest 1.x release is 1.19.6. The
documentation describes V2. Whether V2 is already the default install is unverified.

- **V2:** reads `AGENTS.md` per directory, with `CLAUDE.md` as a stand-in only in a directory that has no `AGENTS.md`;
  `OPENCODE_DISABLE_CLAUDE_CODE_PROMPT` turns the stand-in off. At start it stacks one file per directory from the
  workspace directory up to the project root. It loads descendant files as a tool reads a file or lists a directory in
  a subdirectory, nearest first, once per session. The config `instructions` array is implemented: it takes paths,
  globs, and `http(s)` URLs. It skips a file over 512 KiB instead of truncating it. Runtime `@`-reference expansion is
  unverified.
- **V1:** looks up `AGENTS.md`, then `CLAUDE.md`, from the working directory to the worktree root, and stops after the
  first name that matches anywhere, so a high `AGENTS.md` hides a lower `CLAUDE.md`. When its read tool reads a file,
  it attaches the nearest nested `AGENTS.md` or `CLAUDE.md`, once per message. Does not expand file references as
  runtime includes; a list link can tell the model to read another file.
- Neither version has a confirmed command that reports the actual loaded instruction set; a config dump is not
  equivalent.

### Pi

- Takes one file per directory: the first regular file among `AGENTS.override.md`, `AGENTS.md`, `AGENTS.MD`,
  `CLAUDE.md`, and `CLAUDE.MD`.
- Walks from the working directory to the filesystem root, not only to the git root. Injects the global file first,
  then the ancestors from the top down to the working directory, and skips duplicates by path.
- Never loads files below the working directory, and has no size limit. Follows symlinks, and skips a dangling one.
- Trust gating for context files is unverified; project skills load only for a trusted project.

### Oh My Pi

- Reads `AGENTS.md` and `CLAUDE.md` from the working directory up to the repository root. Without a repository the
  boundary is the home directory. It skips empty files and ancestor directories whose names start with a dot. It keeps
  one file per directory depth, and the provider with the higher priority wins at equal depth.
- Also reads `.omp/AGENTS.md`, `.claude/CLAUDE.md` in the working directory only, and `.agents/AGENTS.md` and
  `.agent/AGENTS.md` walking up. Does not read the home configuration of other tools.
- Injects the user file first, then farther ancestors, then closer files, and drops a farther file when a closer one
  contains all its paragraphs. `@path` imports go five levels deep. No size limit was found.
- Does not load descendant files. A startup scan finds `AGENTS.md` files in directories one to four levels down, up
  to 200, and the system prompt lists their paths with the instruction to read them before changes there. The list
  needs `includeWorkspaceTree`, and subagents never receive it.
- How it handles a symlinked context file or a nested file is unverified.

## Skill and Rule Directories

Keep a repository's own skills in `.agents/skills/<name>/`, which Codex, OpenCode, Pi, and Oh My Pi read. Claude Code
reads only `.claude/skills/`, so link that directory to the other one, `.claude/skills` → `../.agents/skills`. Claude
Code 2.1.332 loaded a skill through such a link and wrote nothing into it (observed 2026-12-04). One link covers every
skill, including later ones. Per-skill links, `.claude/skills/<name>` → `../../.agents/skills/<name>`, are the fallback
for a client that does not follow a directory link. Oh My Pi lists a skill found in both places once, because the
copies are identical.

Rule directories do not share a format. Claude Code reads `.claude/rules/` with a `paths` field, and only Oh My Pi reads
`.agents/rules/`, with `globs`. Prefer a nested `AGENTS.md`, which every client reaches. Add a path-scoped rule only for
a rule tied to a file type rather than a directory, in the directory of the client that needs it.

## Portable Degradation

For an unfamiliar client, discover its capabilities before adding an adapter. Keep `AGENTS.md` as the
vendor-neutral canonical source when compatible. Add another filename or vendor-specific directory only when
verified as necessary.

When include expansion or nested discovery is unknown, link each nested file from the canonical root file with a list
item that names the path and what the file covers; add a condition, such as `Read when`, only where the description
does not show when to read it. A link is guidance rather than guaranteed runtime loading, so report that limitation,
and keep any rule the agent must not miss in the always-loaded file itself. Avoid unverified path-scoping frontmatter.

Nested files need their own verified adapters. For the known target clients, place a real `AGENTS.md` and sibling
`CLAUDE.md` symlink in each relevant package, then link each nested file from the root for clients that do not descend.
