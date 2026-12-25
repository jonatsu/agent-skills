# Advanced Mermaid Features

See [Configuration and Theming](../SKILL.md#configuration-and-theming) for frontmatter, theme, layout, and look options.

## Click Events and Links

Add a link and tooltip with `click`. Mermaid 13 allows URL links at the default `securityLevel: 'strict'`.
For JavaScript callbacks, the host must register `@mermaid-js/plugin-interactions` and set `securityLevel: 'loose'`.

```mermaid
flowchart LR
    A[Documentation]
    click A "https://example.com" "Open the documentation"
```
