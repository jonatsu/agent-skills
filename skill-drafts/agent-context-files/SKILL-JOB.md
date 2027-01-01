# The job of `agent-context-files`

## Agreed job

`agent-context-files` sets up and maintains a project's instructions for agents, so that they are short, true, and
loaded when needed. People can read them too.

- **Say what needs to be said, and drop everything else.** A line stays if agents would do worse without it, such as an
  exact command, a trap, a limit, or a decision of the user. One short code example can show a style. The project gets
  one plain sentence, no marketing.
- **Put each line where it is needed:** the root file for all work, a nested file for one folder, a rule for one kind of
  file. A table says what to read before which task, and why. What a check, a hook, or a skill does better goes there.
- **Keep it true.** Agents correct, add, and remove facts in the same change, without asking, and mention it in one
  line. They ask before they change a rule that the user decided.
- **Clean up old files.** Agents fix what is provably outdated, duplicated, or never loaded. They remove filler without
  asking, and name it in their reply: advertising and long descriptions of the project, file trees, feature lists, plain
  lists of commands, general advice, and the story behind a rule. Anything else that only looks unnecessary is a
  proposal with a reason, and the user decides.

It works for Claude Code, Codex, and other agents. It does not cover global instructions.

## Decisions

- The old method spent its effort on section order, line limits, and placement, which have the least evidence behind
  them. In my experience, too much text gives no gain, costs more, and sometimes makes agents erratic.
- Instruction files also go stale quickly. An approval for each edit keeps them stale, because I may miss the question.
  So facts need no approval. What I decided does.
- "Say what needs to be said, drop everything else" is measured by the effect on an agent's work, not by the number of
  words. It means no elaborate page on what the project is about.
- A skill is not loaded for an ordinary code change, so it cannot keep the files true by itself. Each root `AGENTS.md`
  therefore gets this: "If your change makes a fact in this project's instruction files wrong or missing, correct it in
  the same commit. Ask before you change a rule." My first wording, "If your change makes something here wrong", could
  have made an agent "correct" a decision of mine, and did not clearly cover nested files.
- Reading shows that a line is outdated, duplicated, or never loaded. It does not show that agents do fine without the
  line. So a line that only looks unnecessary is a proposal. Filler is the exception, since 2027-01-01: with the strict
  rule, two of four models left all of it in the file, which was worse than a cleanup without the skill. The rule behind
  a story stays, with its reason.
- Nobody drops a line silently. I have had to put back points that were dropped without telling me.
- I read these files myself to see whether they are good, so they have to be clear to a person too. Links between
  documents are useful for people. For an agent, a pointer has to say when to open the file, and a rule that must not be
  missed stands in the root file itself.
- Rules for one kind of file belong in the project that needs them, in `.agents/rules`, with `.claude/rules` as a
  symbolic link to that folder. The global rule files otherwise take up context in projects that do not need them.
- A rule file must not break other agents. The `paths` field of Claude Code is fine, because others skip it or see plain
  text.
- Nested files are an application of progressive disclosure, and the skill uses them.
- 200 lines is a guideline, not a limit.
- Support for the rule fields of Antigravity and Oh My Pi comes later. Antigravity skips a rule without `trigger`, and
  Oh My Pi needs `globs` and `description`.
- Moving rules out of my global files is separate work, and so is shrinking the global files.
- Old jobs that stay: creating, updating, and auditing instruction files, moving between layouts, which agent loads
  what, the `CLAUDE.md` link, and never overwriting two files that differ.
- Old jobs that change: the script checks mainly for missing files, broken links, and files that never load. The
  templates shrink to one short example.
- Old jobs that go: the fixed order of sections, the required overview of the project, the separate index of findings by
  symptom, and `llms.txt`, because it is not an instruction file.
- General advice on wording, such as limits for the length of a sentence, belongs only in `writing-for-agents`.

## Open work

- **Next step:** the skill is with me for the final review since 2027-01-01.
- **What the last round showed:** Sonnet and Terra moved a `CLAUDE.md` with three imports to `AGENTS.md`, and every rule
  reached Codex. The cleanup on Sonnet still works after the repairs. Terra left the imported files as they were, so
  their rules now stand in two places.
- **What the second round showed:** with the repaired passage, Sonnet and Terra cut the file from 83 lines to 34 and 29.
  The filler went, and every decision stayed.
- **What the first round showed:** adding a second agent, starting from nothing, and the line for upkeep all worked. The
  cleanup failed on Sonnet and Terra. They left advertising, a file tree, and general advice in place, and only proposed
  to remove them, because the job says that a line which only looks unnecessary is a proposal. Sonnet did better without
  the skill. Haiku and Sol removed the filler, and no run lost a decision.
- **Done:** the job, the record, the first version by a clean session, the script, and the attributions.
- **The new line for upkeep,** tried in two more runs that I agreed to, on Haiku and Terra without the skill: a change
  that needs Python 3.14 met a rule that allows only 3.12. Both kept the rule and reported the conflict, and both
  corrected a fact in a nested file. Nobody compared it with the old line on the same change.
- **Test runs left:** 0 of 16. The agents are Claude Code and Codex, each with an
  everyday model (Sonnet 5.6, GPT-6.2 Sol) and a weaker one (Haiku 5.5, GPT-6.1 Terra). The first round started on
  2027-01-01 with 11 runs:
  - cleaning up a grown file: the new skill on all four, and the old skill and no skill on Sonnet
  - adding a second agent to a project: Sonnet and Terra
  - starting from nothing: Haiku and Sol
  - an ordinary change, without the skill, in a project whose `AGENTS.md` has the line for upkeep: Haiku
- **Reviews:** both are done, and both asked for changes. They found no part of the job missing.
- **Repaired after the reviews:**
  - A move to `AGENTS.md` lost the text of `@` imports for Codex. Its source, version 0.180.0, does not expand them.
  - A line that a linter seems to cover counted as filler, which I never agreed to. It is a proposal now.
  - Two lines contradicted each other on whether a command in a plain list stays.
  - The table in the root file said "before you change", and so missed a review.
  - Cases were missing: a file switched off on purpose, a linked file outside the project, a `.claude/CLAUDE.md`, a
    `CLAUDE.md` with an import and lines of its own, Windows on another computer, an `AGENTS.override.md`, a project
    that keeps only `CLAUDE.md`, and a rules link that exists already.
  - The script now finds missing imports, an `AGENTS.md` that Claude Code skips, files outside the project, and two
    versions of a rule. It names the folders that it skipped, and stops if it cannot read one.
- **Not repaired:**
  - The script does not notice frontmatter with broken YAML.
- **Repair rounds used:** 1 of 2 after the reviews. One passage was repaired before them, after the first round of runs.
- **Comments of the user:** none open.
- **Real trial:** when the skill is finished, I want a spring cleaning of this repository's own instruction files with
  it. What looks unnecessary there comes to me as a proposal first.
- **When the skill replaces the old one:** the hook `agent-context` in `.pre-commit-config.yaml` and the tests in
  `tests/test_agent_context_files_scripts.py` use the script, and its check for findings that nothing links to goes. The
  new script needs tests of its own. Other skills name this one for `AGENTS.md`, and stay as they are if the name and
  job still fit.
- **Loading, tried on 2027-01-01,** one run each, with Claude Code 2.1.358 (Haiku 5.5) and Codex 0.180.0 (GPT-6.2 Sol):
  - A rule in `.claude/rules` with `paths` that imports its text with `@` loads that text in every session.
  - A rule with its own `paths`, reached through a symbolic link, loads in Claude Code only when a matching file is
    read.
  - A nested `AGENTS.md` with a `CLAUDE.md` link loads in Claude Code when a file in its folder is read. Without that
    link, it does not load if the root has a `CLAUDE.md`.
  - Codex, started at the root, loads neither. With a table in the root `AGENTS.md` that says what to read before which
    change, it opened the right file both times, once a nested file and once a rule.
