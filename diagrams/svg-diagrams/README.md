# svg-diagrams

An Agent Skill for hand-laying SVG diagrams that a document links, for views that Mermaid and PlantUML draw badly or
not at all, such as a storage layout drawn to scale or a stack of layers. It carries shared drawing rules, a
reference per diagram type, and a checker that reports structural and accessibility problems and renders a PNG
preview for a visual review. An agent follows [SKILL.md](SKILL.md); this file is for the person who installs the
skill.

Choosing whether to draw a diagram, and in which notation, belongs to the `diagram-design` skill. Diagrams in a
notation belong to `mermaid-diagrams`, `plantuml-diagrams`, and `drawio-diagrams`.

## What It Needs

| Tool | What it does here | Tested with |
| -- | -- | -- |
| Python | Runs `scripts/check-svg.py` and the projection helper `scripts/axonometry.py` | 3.11.18 (the scripts allow 3.10 or later) |
| Firefox | Renders the preview, run headless | 162.0.2 |
| Chromium-family browser | Renders the preview instead of Firefox | Google Chrome 159.0.8154.112 |

The check needs only Python. The preview uses the first browser it finds; `--browser` or `SVG_PREVIEW_BROWSER` picks
another.

## Licence

MIT. Keep [LICENSE.upstream](LICENSE.upstream) with any copy of the skill; [ATTRIBUTIONS.md](ATTRIBUTIONS.md) names
its sources.
