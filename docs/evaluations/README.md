# Evaluations

Each dated file records evaluation evidence that a later decision cites, such as behaviour runs, usage counts, or a
review of one of our skills with open findings. `AGENTS.md` says when to write one. skill-forge's
`references/full-evaluation.md` defines the method; this page covers running a behaviour evaluation here with
Claude Code subagents, and lists the third-party sources declined with nothing taken.

## Running a Behaviour Evaluation

Each case is a small standalone project with one defect, a README describing the intended behaviour, and a
grading script that builds the project and probes it from outside. Keep the grading script and any reference
fix outside the workspace the agent sees.

1. Prove the grader before any model run: every graded outcome fails on the unfixed fixture and passes on a
   reference fix.
2. Copy the fixture into one workspace per case, model, and arm under `/var/tmp`, which is disk-backed. Vendor
   or pre-fetch dependencies so builds run offline.
3. Dispatch one general-purpose subagent per workspace with the `model` set. The brief gives the workspace, the
   defect as a user would report it, offline build commands, a rule to keep every write and temporary file in
   the workspace, no questions, and a report of at most 250 words. The control arm is told not to read the
   skills under evaluation; the skill arm is told which `SKILL.md` files to read first. Name any file the agent
   writes by its subject, such as `usability-review.md`, because the harness refuses a subagent's Markdown file
   whose name starts with `report`.
4. Run subagents within the harness's concurrency ceiling, and grade each workspace as its run finishes.
5. Keep each run's transcript with its result, then read the code as well as the grades.
6. Delete every workspace when the record is written.

## Comparing Routing Between Skill Sets

To see which skill a request loads with one skill set against another, run headless Claude Code sessions that see
only the set under test:

1. Build one plugin directory per set: `.claude-plugin/plugin.json` holding `{"name": "skills", "version": "0.0.0"}`,
   and `skills/` holding every skill folder from `git archive <revision>`, without their `evals/` folders.

2. Copy the case's fixture into a fresh workspace whose path does not name the evaluation, and run this in it.
   `--setting-sources project` keeps the user's deployed skills and instruction files out of the session.

   ```sh
   claude -p --no-session-persistence --setting-sources project --plugin-dir <set> \
     --output-format stream-json --verbose --max-turns 8 \
     --allowedTools Read Glob Grep Skill --disallowedTools Write Edit Bash -- "<request>"
   ```

3. Record the `skill` input of every `Skill` tool call in the trace. Before trusting a run that loaded nothing,
   confirm that the same setup loads skills for other requests.

## Designing Cases That Separate the Arms

A case with one well-known defect measures what the model already knows: both arms pass, and only reading the
code shows the skill's effect. Grade the gaps a control leaves open instead, such as work that outlasts a
shutdown deadline, a child that escapes its process group, or input a lenient parser accepts. Grade behaviour,
never one convention where the skill allows alternatives, such as exiting 128 plus the signal number versus
re-raising the signal.

## Declined Sources

Each entry gives the source URL and commit, the date it was read, and why it was declined.

- [MuhammadUsmanGM/claude-code-best-practices](https://github.com/MuhammadUsmanGM/claude-code-best-practices)
  `examples/skills/changelog`, commit not recorded, read 2026-09-03. It drafts entries commit by commit in the Keep a
  Changelog format, and none of my projects cuts versioned releases. `repo-landing-docs` carries the changelog
  templates and entry rules; reconsider only a procedure that drafts entries from the commits since a release, once a
  project here cuts versioned releases with Keep a Changelog.

- [github/awesome-copilot](https://github.com/github/awesome-copilot) at `93fc8b9ee3ef56b9b5e7261e6ce92d314cb2c1cf`,
  read 2026-11-26. This covers the PowerShell, Copilot hooks, C++ language-service and caveman-mode instructions,
  and the agents `adr-generator`, `blueprint-mode`, `critical-thinking`, `github-actions-expert`,
  `principal-software-engineer`, `swe-subagent` and `terminal-helper`. Existing skills and subagents cover their
  subjects. The PowerShell file paraphrases Microsoft's free guidelines, and the hooks file is stale against
  GitHub's current hooks reference.

- [kimgoetzke/coding-agent-configs](https://github.com/kimgoetzke/coding-agent-configs) at
  `9aa27f7ff021728ce1bf2eb2eccc06b00008c61b`, read 2026-11-26. Its `web-researcher` agent duplicates
  `deep-research` and `librarian`.

- [magnus919/agent-skills](https://github.com/magnus919/agent-skills) at `0f83b91d44d692a665b6f487c4f60fac07e632cb`,
  read 2026-11-27. Its `documents` skill validates Office and PDF files only structurally, and Anthropic's `docx`,
  `xlsx`, `pptx` and `pdf` skills cover creating and editing those formats in more depth.

- [FerroxLabs/wayland](https://github.com/FerroxLabs/wayland) at `4c030c7b01c241df7b6e3535635a970f10d781af`,
  read 2026-11-27. Its `code-review-patterns` skill covers how a human team runs review, such as SLAs, metrics,
  and team size, which no skill here serves.
