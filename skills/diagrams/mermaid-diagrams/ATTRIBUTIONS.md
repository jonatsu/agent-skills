# Attributions

- Author: Leonardo Flores
- License: `MIT`

The package vendors upstream material, whose MIT license requires its notice to travel with the material; keep
`LICENSE.upstream` with the skill.

## First-party Sources

### Mermaid: state diagram documentation

- Source: <https://mermaid.js.org/syntax/stateDiagram.html>
- License: `MIT`
- Version: `13.0.0`

`references/state-diagrams.md` follows its syntax for composite and concurrent states, choices, forks, and joins,
and its rule against transitions between internal states of different composites. Nothing was copied.

## Third-party Sources

### Leonardo Flores: `mermaid-diagrams` skill

- Source: <https://github.com/softaworks/agent-toolkit>, `skills/mermaid-diagrams/`
- License: `MIT`
- Version: `3027f20f3181758385a1bb8c022d4041dfb4de84`

The skill body and every file under `references/` except `state-diagrams.md` are vendored from upstream and adapted
to this repository's skill conventions.

### mermaid-js: mermaid-cli

- Source: <https://github.com/mermaid-js/mermaid-cli>, `README.md` and `src/index.js`
- License: `MIT`
- Version: `12.2.0`, `9f50aac44c71707cf94bd3ca7f4e6eaf4f9f623c`

The README and the command-line source supplied the `mmdc` flags and its Markdown mode.

### Miqdad Badjuber: antislop `antislop-human` skill

- Source: <https://github.com/miqdadbadjuber/anti-slop>, `skills/antislop-human/`
- License: `MIT`
- Version: `44b3547ed6d6f21eed777271602da113efc53c94`

The skill supplied two ideas, carried over from web interfaces: a diagram needs a text alternative, and colour
never carries meaning alone, in light or dark mode. The rules were written independently; no text was copied.
