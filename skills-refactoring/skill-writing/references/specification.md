# The specification and its validators

"Tested" marks what was run on 2026-12-28 with version 0.1.1 of the `skills-ref` package and version 1.8.0 of
`skill-validator`, on small skills with one planted defect each and on three valid skills. The two `uvx` commands were
run on 2026-12-29. Other facts are from the linked pages.

**Contents:** How to use the baseline validator `skills-ref`, Rules for frontmatter fields, Which files and folders a
skill can have, How to use the optional validator `skill-validator`, How to weigh the validators' results, Sources.

## How to use the baseline validator `skills-ref`

- **Command:** `agentskills validate <skill_dir>` in version 0.1.1, the [package on PyPI][skills-ref-pypi] (tested).
  `<skill_dir>` is the path of the skill's folder. Put quotes around a path with spaces. The
  [official source on GitHub][skills-ref-toml] is version 0.1.0 and calls the command `skills-ref`, as the
  [specification][spec] does. So check for both names, as "Check the skill draft" in `SKILL.md` shows.
- **If it is missing:** check by hand, as the last point of this list says, and go on with the draft. When you show the
  user the result, offer the validator. Download or install it only if they agree. If only a typo changed, do not offer
  it. Recommend this command (tested). It needs no lasting installation, but it needs `uv`, so check for that with
  `command -v uv`, or with `Get-Command uv` in PowerShell:

  ```sh
  uvx --from skills-ref==0.1.1 agentskills validate <skill_dir>
  ```

  The Agent Skills project [did not publish this package][skills-ref-owner], but version 0.1.1 matched its source on
  2026-12-29, except for the version, the command name, and two fixes for reading UTF-8 files on Windows. So keep the
  version in the command.
- **Without `uv`:** run `pip install skills-ref==0.1.1` in a virtual environment (not tested). It needs Python 3.11 or
  later. The command `agentskills` then works only while that environment is active.
- **From the official source instead** (tested). This also needs `uv`, and it can fail on Windows if a skill has
  [characters outside ASCII][skills-ref-windows]:

  ```sh
  uvx --from "git+https://github.com/agentskills/agentskills@83021e2be457a9b6679148719c1f6074f0ad975e#subdirectory=skills-ref" skills-ref validate <skill_dir>
  ```

- The [README][skills-ref] calls the validator a demonstration, so if its result looks wrong, read the specification.
- **To check by hand,** see that the file is named `SKILL.md`, its first line is `---`, a second `---` line ends the
  YAML, and text follows. Read the YAML with a YAML parser if you have one. Then check the rules for `name` and
  `description` in "Write the name and description" in `SKILL.md`, and the list in section "Rules for frontmatter
  fields". Do this whenever you cannot run the validator.

## Rules for frontmatter fields

The specification allows only these fields: `name`, `description`, `license`, `compatibility`, `metadata`, and
`allowed-tools`. For any other field, `skills-ref` reports an error and `skill-validator` a warning (tested). For a
check by hand, add these rules:

- Both required values must be read as text. Quote a value that YAML could read as another type, such as `name: "123"`.
- `license` is the name of a license, or of a license file in the skill folder. Keep it short.
- `compatibility` has 1 to 500 characters. Use it only for real requirements, such as Claude Code, a package, or network
  access. Also name each requirement in the body, because an agent may not show this field to its model.
- `metadata` maps text keys to text values. Quote numbers, as in `version: "1.0"`.
- `allowed-tools` is one string with tool names separated by spaces, not a list. It is experimental. It asks the agent
  to approve those tools in advance, but the effect depends on the agent and its permission rules. Leave it out unless
  the user wants it, and then test what a session can really do.
- The specification describes the letters allowed in names as "unicode lowercase alphanumeric characters (`a-z`,
  `0-9`)", which can be read in two ways. Use only `a-z` and `0-9` in new names. Do not call an existing name with other
  lowercase letters invalid for that reason alone. All other name rules also apply to existing names.

This example uses the optional fields that most often make sense:

```yaml
---
name: convert-weekly-report
description: "Converts the weekly report to PDF. Use when the user wants to send, print, or archive a weekly report."
license: MIT
compatibility: "Requires pandoc"
metadata:
  author: Example Author
  version: "1.0"
---
```

A skill can pass validation and still have a problem in one agent. The agent's file, such as
`references/claude-code.md` or `references/codex.md`, names the known cases.

## Which files and folders a skill can have

The specification recommends three optional folders, `scripts/`, `references/`, and `assets/`, and allows any other file
or folder ([source][spec]). Use these names in a new skill, so that agents and authors find things in the same place
(judgement). Templates go in `assets/`, not in a folder of their own.

Some guides show `templates/`, `reference/`, or documents next to `SKILL.md`. These are valid, so do not rename them in
an existing skill unless the user asks. After a rename, update every path.

| File | Where it goes |
| -- | -- |
| Schema | The schema file goes in `assets/` ([source][spec]), and a text that explains it in `references/` |
| License of the skill | The field `license` gives the name of the license or of a license file ([source][spec]). A separate file is optional. If there is one, such as `LICENSE.txt`, it goes next to `SKILL.md` |
| Credits and notices for material from others | In the file that holds the material, or in a file next to `SKILL.md`, such as `LICENSE.txt` or `ATTRIBUTIONS.md`. Both are equally good if the license allows them (judgement). The notices travel with the folder, because a copy of it must have them too |
| `README.md` | Next to `SKILL.md`, but only if the person who installs the skill needs it. See below the table |
| Test cases | `evals/` in the skill's source ([source][evaluating]), but not in the copy that you test (judgement). Save test results outside the skill folder |
| Files for one agent | At the path that the agent requires, such as `agents/openai.yaml` for Codex ([source][codex-skills]), and only if the skill needs that feature (judgement) |

**When to add a `README.md` (judgement):** follow the project's own convention first. Without one, add the file only if
the person who installs the skill needs something that `SKILL.md` does not carry, such as the outside tools and the
versions it was tested with, tools that were rejected and why, or a caveat about the installation. Not every skill needs
one. Open it with a short description for a person. The agent does not need this file to do the job, so put no
instruction for the agent in it, and keep everything that the agent needs in the skill's other files. Anthropic's guide
advises against a `README.md` in the skill folder ([source][anthropic-guide]), but the specification allows it
([source][spec]).

## How to use the optional validator `skill-validator`

[skill-validator][skill-validator] is a separate tool. If it is not installed, go on without it, and mention it to the
user once. Its README describes the installation. Install it only if the user agrees.

- **What it adds:** it found a link to a bundled file that does not exist, a reference file that `SKILL.md` does not
  name, and a body of more than 500 lines. `skills-ref` missed all three (tested).
- **Command:** `skill-validator validate structure <skill_dir>` works without a network (tested). It ends with 0 if the
  skill is clean, 1 for errors, 2 for warnings, and 3 for wrong usage.
- **Other commands:** `skill-validator check` also sends requests to the links in the skill, and reports an error for
  each link that it cannot reach. `skill-validator score evaluate` sends the text of the skill and its reference files
  to a model provider, directly or through the `claude` command, so ask first.
- **Known false alarms (tested):** it warned about license and attribution files in the skill folder, about an `evals/`
  folder, about a description with many commas, and about files whose folder is named in `SKILL.md` but not each file.
  The specification allows all of these.

## How to weigh the validators' results

- The specification decides. Look up the rule behind each finding. If the skill breaks the specification, fix it.
- **The only exception** is an agent's own field that the user asked for. Keep it, although the validators report it.
  Check that the agent's documentation names the field, and test it in that agent. Fix every other finding that breaks
  the specification.
- A tool can be wrong. Do not change a correct skill only to silence a tool.
- A tool's own style rule is only advice. Follow it if it prevents a mistake by the agent.
- A clean result is not proof. Neither tool said anything about skills that used `jq` without declaring it (tested).
  That is fine for a common tool, but it shows that you must look for missing dependencies yourself.
- The `quick_validate.py` in the `skill-creator` skills of [OpenAI][openai-creator] (Codex 0.180.0) and
  [Anthropic][anthropic-creator] does not replace the baseline validator. OpenAI's rejects the valid field
  `compatibility`, and Anthropic's rejects Claude Code's own fields. Both accept an empty name or description, and a
  folder with another name (not tested).

If the user already runs `skillscore` or `agent-skill-linter`, weigh their results with extra care. Versions 0.10.0 and
0.17.1 missed the broken link and the unnamed reference file, and objected to valid skills, for example because a
description did not start with "Use when" or had no trigger clause (tested). `skillscore` also ends with 0 when it finds
errors, unless `--strict` or `--min-score` is set.

## Sources

The [specification][spec] (CC-BY-4.0) for the rules, and the other pages linked above.

[spec]: https://agentskills.io/specification
[skills-ref-pypi]: https://pypi.org/project/skills-ref/
[skills-ref]: https://github.com/agentskills/agentskills/tree/main/skills-ref
[skills-ref-toml]: https://raw.githubusercontent.com/agentskills/agentskills/main/skills-ref/pyproject.toml
[skills-ref-owner]: https://github.com/agentskills/agentskills/issues/355
[skills-ref-windows]: https://github.com/agentskills/agentskills/issues/536
[skill-validator]: https://github.com/agent-ecosystem/skill-validator
[anthropic-guide]: https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf
[evaluating]: https://agentskills.io/skill-creation/evaluating-skills
[codex-skills]: https://learn.chatgpt.com/docs/build-skills
[openai-creator]: https://github.com/openai/codex/tree/rust-v0.180.0/codex-rs/skills/src/assets/samples/skill-creator
[anthropic-creator]: https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/skill-creator
