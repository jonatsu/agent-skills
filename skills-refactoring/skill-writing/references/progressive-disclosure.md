# Progressive disclosure

Progressive disclosure means that an agent gets each piece of information when its task needs it, and not before. A
skill has three levels:

1. **The name and description,** which the agent may see in every session.
2. **`SKILL.md`,** which it gets when the skill loads.
3. **The other files,** which it opens when its task matches what `SKILL.md` says they are for.

The description is a selector, not a manual: it helps the agent to choose the skill. A "pointer" is the text in
`SKILL.md` that names a file and says when to read it. Where no source is linked, the advice here is judgement.

When a skill loads, the agent gets the whole `SKILL.md` ([source][spec]). So the order inside it saves no tokens, but it
helps the agent to notice a pointer in time and to find the place again. Only text in other files saves tokens, in each
task that does not open them.

**Contents:** What goes into which file, How to write a pointer, How to order `SKILL.md`, Check what the agent reads for
each task, Sources.

## What goes into which file

- **`SKILL.md`:** what most tasks need, and any trap, fact, or command that the agent would not know to look up, even if
  it is rarely needed. Put traps in a short list, or beside the step if the agent could notice them too late.
- **`references/`:** detail that only some tasks need, when the task or an error shows the need, such as one API.
- **`assets/`:** long or rarely used templates, schemas, images, and other data.
- **`scripts/`:** code to run.

When you move a rule, keep its condition or limit in `SKILL.md`, because it also holds for an agent that does not
open the file. Put the detail in one other file.

- **Use links and file references with consideration.** Add a link or a file reference only if some task needs it. Each
  one takes space in the context and gives the agent one more choice to make.
- **Stay one step deep.** `SKILL.md` names every file that the agent needs, and a reference file does not send the agent
  to another one. An agent may read only a part of a file that it finds through another file ([source][anthropic-best]).
- **Write each reference file so that it works when it is read alone:** with its own links, and with the versions behind
  anything that it calls "tested".
- **Give a reference file longer than 100 lines a table of contents,** because an agent may read it in pieces.

## How to write a pointer

**Say when to open the file and what it holds,** so specifically that the agent can decide without opening it. "If a
photo has no capture date, read `references/missing-dates.md`, which lists other places to look for one" does this. "See
`references/dates.md` for details" does not.

- Write it as an instruction with "read". If the agent also has to act on the text, write "read and follow". "Use" or
  "follow" with only a heading is not enough, because the agent can go on without opening the section (judgement).
- Give the exact path, relative to the skill folder and with forward slashes.
- Give the file a name that says what it holds, such as `refund-limits.md` instead of `notes.md`.
- If the file is long and the task needs one part, name that section.

**Make it easy to see.** Give a pointer its own line or paragraph, or its own numbered step, and put it before the work
that needs the file. Put it inside a paragraph or a table cell only if it makes no sense without the text around it.

**Bad, too late:** the agent has already chosen the label when it learns that partners have their own format.

```markdown
1. Create a record for the sample, and choose its label.
2. Enter the measurements, and save the record.

See `references/partner-labels.md` for samples from partner laboratories.
```

**Good:**

```markdown
1. If the sample comes from a partner laboratory, read `references/partner-labels.md`, which has each partner's format
   for labels.
2. Create a record for the sample, and choose its label.
3. Enter the measurements, and save the record.
```

**Bad, buried:** the pointer stands between two steps that every episode needs, so an agent can miss it.

```markdown
Cut the silence at both ends of the episode. Guests must have agreed to the recording, which is explained in
`references/guest-consent.md`, and the file name starts with the episode number. Then export the episode as MP3.
```

**Good:**

```markdown
**If the episode has a guest,** first read `references/guest-consent.md`. It says which consent the guest must give and
where to find it.

Cut the silence at both ends of the episode. Start the file name with the episode number, and export it as MP3.
```

## How to order `SKILL.md`

- **Make each part complete.** Put all pointers that a part needs inside that part, before the next one. Then an agent
  can stop reading where its task ends.
- **Keep the files that concern the whole skill together,** in one place near the top. Introduce them once, before the
  first step that needs them, and name them briefly at the later steps.

## Check what the agent reads for each task

For each typical task, list what the agent must read, in order: the parts of `SKILL.md` and the other files. If the task
needs a file that was not named in time, or the agent reads a file that the task does not need, change the order or the
split.

## Sources

[Specification][spec] and [best practices][best-practices] of agentskills.io (CC-BY-4.0), [Anthropic's best
practices][anthropic-best], and its [article on Agent Skills][article], which describes the three levels.

[spec]: https://agentskills.io/specification
[best-practices]: https://agentskills.io/skill-creation/best-practices
[anthropic-best]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
[article]: https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
