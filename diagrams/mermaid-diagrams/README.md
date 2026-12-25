# mermaid-diagrams

An Agent Skill for writing, fixing, and checking Mermaid diagrams, kept as text in Markdown or in `.mmd` files. It
covers flowcharts and sequence, class, state, entity-relationship, C4, and architecture diagrams, and it checks that
every diagram renders before the work counts as done. An agent follows [SKILL.md](SKILL.md); this file is for the
person who installs the skill.

Choosing whether to draw a diagram, and in which notation, belongs to the `diagram-design` skill. Converting a diagram
to draw.io belongs to `drawio-diagrams`.

## What It Needs

| Tool | What it does here | Tested with |
| -- | -- | -- |
| Python | Runs `scripts/check-mermaid.py` | 3.10 or later |
| [mermaidx](https://github.com/MohammadRaziei/mermaidx) | Renders every diagram for the check, offline and without a browser | 0.11.4 (Mermaid 12.3.0) |
| [mmdg](https://github.com/bvolpato/mermaid-go-renderer) | Exports SVG when neither mermaidx nor `mmdc` is installed | 0.16.0 (a port of Mermaid 12.2.0) |
| `mmdc` (mermaid-cli) | Mermaid's own exporter, through a headless browser | Not tested |

Without mermaidx the check exits 2 and suggests `pipx install mermaidx`.

## Rejected Tools

mmdr ([mermaid-rs-renderer](https://github.com/1jehuang/mermaid-rs-renderer)) 0.3.1, commit 2f993bd, was rejected on
2026-12-25. Tested on the skill's 143 examples against mermaidx, it exited 0 on nine of ten broken inputs, wrote empty
SVGs for some sequence and architecture diagrams, and changed what class, ER, state, and C4 diagrams say.

## Licence

MIT. Keep [LICENSE.upstream](LICENSE.upstream) with any copy of the skill; [ATTRIBUTIONS.md](ATTRIBUTIONS.md) names
its sources.
