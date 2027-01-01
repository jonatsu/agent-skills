# How to change the layout of instruction files

The default layout is a real `AGENTS.md` with a link `CLAUDE.md` beside it, in the root and in each folder with its own
file. Rules are in `.agents/rules`, and `.claude/rules` is a link to that folder.

Change the layout only if the user asked for it, or if a file otherwise does not load. Never use `ln -f` or `mv -f`,
because they replace an existing file without asking. For a file that Git does not track, use `mv -n` instead of
`git mv`.

After a move to another folder, correct the relative links and `@` imports in the file, and every mention of its old
path. Then do "Check the files and report" in `SKILL.md`.

## The project has only a `CLAUDE.md`

```sh
git mv CLAUDE.md AGENTS.md
ln -s AGENTS.md CLAUDE.md
```

If a line is only for Claude Code, such as one about a slash command, keep it, and start it with "In Claude Code".

Codex does not follow an `@` import, and sees only the path. So decide for each import in the text that you move,
including those inside imported files:

- **Only Claude Code needs the text:** keep the import.
- **Other agents need it too:** write each rule that must not be missed into the root `AGENTS.md` itself. Replace the
  import with a row for the file in the table of the root file.

An `@` inside backticks or a fenced code block is not an import.

## The project has an `AGENTS.md` and a real `CLAUDE.md`

Use the first case that fits:

- **`AGENTS.md` is a link to `CLAUDE.md`:** leave both. Deleting `CLAUDE.md` would delete the only text.
- **`CLAUDE.md` holds only `@AGENTS.md`:** leave it. According to the documentation, it loads the same text.
- **`CLAUDE.md` holds `@AGENTS.md` and lines of its own:** leave the lines that are only for Claude Code. Codex does not
  get them. If all agents need a line, propose to move it into `AGENTS.md`.
- **`cmp AGENTS.md CLAUDE.md` finds no difference:** delete `CLAUDE.md`, and create the link.
- **They differ:** change neither yet. Tell the user what stands only in `AGENTS.md`, what stands only in `CLAUDE.md`,
  and where they contradict each other. Say that Claude Code follows `CLAUDE.md` and Codex follows `AGENTS.md`.
  Recommend one result, and ask. If nobody can answer, leave both, and report it.

## The project has a `.claude/CLAUDE.md`

Because of this file, Claude Code skips the root `AGENTS.md`. It loads the file together with a `CLAUDE.md` in the root,
so a link there makes both load. Before you create the link, follow the case that fits:

- **The root has no `AGENTS.md` and no `CLAUDE.md`:** do "The project has only a `CLAUDE.md`", but with
  `git mv .claude/CLAUDE.md AGENTS.md` as the first command.
- **The root has an `AGENTS.md`:** use the first case above that fits, with `.claude/CLAUDE.md` in place of `CLAUDE.md`.
  In this folder, the import is written `@../AGENTS.md`. If the file keeps it, create no link in the root.

## The rules are in `.claude/rules`

If `.agents/rules` does not exist:

```sh
mkdir -p .agents
git mv .claude/rules .agents/rules
ln -s ../.agents/rules .claude/rules
```

If it exists, move the files one by one. If two files have the same name and differ, ask the user. Create the link only
after `.claude/rules` is gone, because `ln -s` otherwise puts the link inside that folder and shows no error.

## The root file is split

Move a line only if all work that needs it is in one folder or on one kind of file. Leave a rule in the root file if a
miss does harm, or if an agent can break it from outside that folder. Move its details only. Add a row to the table in
the root file for each new file.

## The project is used on Windows

On Windows, Git can write a link as a small text file that holds the path, and Claude Code does not get the
instructions. Use no links if one of these is true:

- Anyone who clones the project works on Windows. The user can say so, or the project shows it, such as with setup steps
  for Windows.
- `git config core.symlinks` prints `false` on this computer. Any other result says nothing about other computers.

If nothing shows either, use links. Without links, do this:

- **Instead of each `CLAUDE.md` link,** write a real `CLAUDE.md` that holds only `@AGENTS.md`.
- **For rules,** keep the real files in `.claude/rules`, and name them there in the table of the root file. Do not
  import them from `.agents/rules`, because imported text loads in every session.
