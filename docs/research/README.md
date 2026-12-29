# Research

Each dated file or folder records what outside sources say about a question, such as a source survey before a skill is
written. A record with several files is a dated folder with its own `README.md` index, as the C and C++ and the
full-screen terminal interface records are. Write one only for research that costs real work to redo and that a later
decision will cite. A quick check of one tool or repository gets a line under Declined Sources instead, so it is not
proposed again.

## Records

- [Accessibility sources](2026-11-16-accessibility-sources.md): WCAG 2.2, EN 301 549, and the survey behind
  `accessibility-engineering`.
- [Usability sources](2026-11-16-usability-sources.md): principle sets, evaluation methods, and laws behind
  `usability-engineering`.
- [Claude Code and Oh-My-Pi in long runs](2026-11-19-claude-code-and-omp-long-runs.md) and
  [Codex CLI and Copilot CLI in long runs](2026-11-19-codex-and-copilot-long-runs.md): how each harness's goal loop,
  unattended mode, and subagents behave, read from source and docs.
- [C, C++, and embedded Linux sources](2026-11-23-c-cpp-embedded-sources/README.md): the sources behind the C and C++
  skills and the embedded Linux extensions.
- [Full-screen terminal interface sources](2026-11-23-tui-ui-ux-sources/README.md): the survey for the unbuilt
  `tui-ui-ux` skill.
- [Quality definitions](2026-11-30-quality-definitions.md): what "maintainable" and "user-friendly" mean in standards
  and research, behind `project-quality`.
- [CI/CD sources](2026-12-07-cicd-sources.md): GitHub Actions and GitLab CI rules, traps, and candidate skills, for
  the unbuilt CI/CD skill.
- [GNU Make sources](2026-12-07-gnu-make-sources.md): the manual's rules, version-specific features, and traps, for the
  unbuilt GNU Make skill.
- [Headless agent runs](2026-12-29-agent-run-harness/README.md): rootless Podman against microsandbox, the tools for
  evaluating skills, and what a better harness needs.
- [Testing Agent Skills](2026-12-29-testing-agent-skills/README.md): what papers and vendors say about testing a skill,
  and open material for eval cases.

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

- [swival/skillscheck](https://github.com/swival/skillscheck) at `742d3733dfc8dc11a40b5f23f7993cf0cae33124` (0.9.7),
  read 2026-10-11. As a replacement for this repository's skill checks, it covers only the specification basics, would
  retire about 20 lines of checking code, and cannot gate: without `--strict` no warning fails a run, and with it the
  asset templates' intended links fail with no way to exempt them.
