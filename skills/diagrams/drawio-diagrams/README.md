# drawio-diagrams

An Agent Skill for writing, converting, checking, and exporting draw.io diagrams. It writes the diagram's XML itself,
or has the draw.io command-line interface convert Mermaid into it, checks the file's structure, and exports
`.drawio.svg` or `.drawio.png` images that still reopen in draw.io. An agent follows [SKILL.md](SKILL.md); this file
is for the person who installs the skill.

Choosing whether to draw a diagram, and in which notation, belongs to the `diagram-design` skill. Writing the Mermaid
source belongs to `mermaid-diagrams`.

## What It Needs

| Tool | What it does here | Tested with |
| -- | -- | -- |
| Python | Runs `scripts/drawio-check.py` | 3.11.18 (the script allows 3.9 or later) |
| `timeout` with `--kill-after` | Stops a hung draw.io call | uutils coreutils 0.10.0 |
| draw.io desktop | Converts Mermaid, lays out, and exports images through its command-line interface | 31.5.3 |
| [`@drawio/mcp`](https://github.com/jgraph/drawio-mcp) | Optional: shape-style search, page-level file access, and browser previews | 1.6.3 |

Editing and checking a `.drawio` file needs only Python. On a Linux machine without a display, the desktop app needs
`xvfb-run`.

## Licence

MIT and Apache-2.0. Keep [LICENSE.upstream](LICENSE.upstream) with any copy of the skill;
[ATTRIBUTIONS.md](ATTRIBUTIONS.md) names its sources.
