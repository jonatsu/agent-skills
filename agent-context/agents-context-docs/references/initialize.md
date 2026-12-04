# Initialize Repository Context

Initialization succeeds when every target client has a verified path to the smallest useful repository
context, existing knowledge is preserved, and unsupported behavior is reported accurately.

## 1. Establish Requirements

Identify the repository root, target agents, relevant package boundaries, and target filesystem constraints.
Inspect existing context files before creating anything. Read [loading-model.md](loading-model.md) for the
relevant known adapters or capability discovery.

Derive the minimum topology from those facts:

- one vendor-neutral canonical root file;
- filename adapters required by target clients;
- nested `AGENTS.md` files, each with a `CLAUDE.md` symlink, for the subtrees with the most area-only instructions,
  once the root file would pass its budget, about 200 lines;
- vendor-specific files only for behavior that cannot be represented portably; and
- `llms.txt` only when requested as a documentation index.

If two real candidate canonical files diverge, stop before changing them. Show unique sections, shared-section
differences, and client exposure, then ask whether to retain one or merge them.

## 2. Gather Repository Knowledge

Inspect authoritative local sources: manifests, task runners, continuous-integration workflows, toolchain
pins, contributor documentation, repository history, enforcement mechanisms, and the real directory structure.

Write the orientation from these sources first: the stack, the command for each repository-wide task, and one line per
top-level area, as `SKILL.md` describes. Keep what applies to one area in the root until the root would pass its budget;
then give the largest areas their own files, written from the same sources. Beyond it, write only verified facts that
pass the cache and behavior tests. Prioritize non-obvious constraints, reasons, ordering, silent failures,
source-of-truth boundaries, and how existing enforcement affects agent work. Do not copy a runner's full recipe list, a
file tree, a README, generated output, or third-party guidance into context.

When ecosystems disagree or none has been chosen, ask only if the answer changes the context. Otherwise omit
unsupported sections.

## 3. Create Safely

Use [templates.md](templates.md), `../assets/AGENTS.template.md` for the root file, and
`../assets/AGENTS.nested.template.md` for a subtree file, only when their shapes save work. Remove every unused section
and placeholder.

Create the canonical file without replacing existing content. Create each `CLAUDE.md` without force, one beside
the root file and one beside every nested file: a symlink, or the `@AGENTS.md` import where the checkout has no
symlinks. Keep hand-maintained text outside marked generated regions. Link every
nested file from the root with a plain list item, `- [<dir>/AGENTS.md](<dir>/AGENTS.md): <what it covers>.`, because
Codex and Pi never load a file below the working directory. Keep a must-follow rule as one line in the root file when
an agent can break it from outside its subtree, or when breaking it is a security or data-loss defect, and put its
detail in the nested file.

Do not create `.claude/rules` or any comparable client-specific surface unless a target-client requirement and
repository need justify it. Prefer a nested `AGENTS.md` for a rule tied to a subtree. A rule tied to a file type rather
than a directory is such a need. Agents take a route from the always-loaded instruction file (the `AGENTS.md` or
`CLAUDE.md` an agent loads in every session) for a minority of reads, so deliver a must-follow rule by the mechanism
each target client loads by itself (see "What Loads by Itself and What Needs a Route" in
[loading-model.md](loading-model.md)), and keep the link from the always-loaded file as the fallback.

## 4. Verify the Outcome

Verify that:

- every intended client reaches the appropriate context through a documented or observed path;
- every `CLAUDE.md` symlink resolves and remains inside the intended repository boundary, or the file holds only
  `@AGENTS.md`;
- all referenced commands and paths exist;
- the root links every nested file with a list item, because Codex and Pi never load a file below the working directory;
- no conflicting instructions or placeholders remain; and
- `llms.txt`, when requested, contains only resolving documentation links.

Use a live loaded-context command or controlled session when available. Name untested clients, unsupported
filesystem features, and unknown reload behavior in the delivery.
