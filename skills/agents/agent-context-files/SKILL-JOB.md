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
  The pointer to that skill stands at the top since 2027-01-02. Before, it came after the advice on filler, and a session
  then squeezed the sentences in one of my files until I had it rewritten.
- I accepted two flaws with the first version, on 2027-01-01. After a move to `AGENTS.md`, the files that were imported
  can stay, so that some rules stand in two places. The script does not notice broken YAML in a rule file.
