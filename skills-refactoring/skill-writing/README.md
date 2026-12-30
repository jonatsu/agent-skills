# skill-writing

This skill helps an agent such as Claude Code or Codex to write, change, test, and improve Agent Skills.

**Optional tools:** `agentskills` or `skills-ref` (tested: `skills-ref` package 0.1.1) and `skill-validator` (tested:
1.8.0). Without them, the agent checks a skill by hand.

**Other skills for the same job:** Codex comes with a skill named `skill-creator`, and in Claude Code you may have
installed a plugin with that name. Two such skills compete for the same requests. Call this one directly with
`$skill-writing` in [Codex](https://learn.chatgpt.com/docs/build-skills) or `/skill-writing` in
[Claude Code](https://code.claude.com/docs/en/skills), or switch the other one off:

- **Codex:** add these lines to `~/.codex/config.toml`, and restart Codex. They switch off every skill with that name.

  ```toml
  [[skills.config]]
  name = "skill-creator"
  enabled = false
  ```

- **Claude Code:** run `/plugin`, and disable `skill-creator` on the
  [Installed](https://code.claude.com/docs/en/discover-plugins) tab.
