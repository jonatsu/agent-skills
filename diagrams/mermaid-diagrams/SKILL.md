---
name: mermaid-diagrams
description: Create and edit diagrams in Mermaid syntax, kept as text in Markdown or rendered to images, including class, sequence, flowchart, entity-relationship, C4, architecture, state, git graph, Gantt, and pie diagrams. Use when Mermaid is requested or already chosen, when writing, rendering, or checking a `.mmd` file or a Mermaid block, when fixing one that fails to render, or when repairing an SVG exported from Mermaid by fixing its source. Not for choosing what to diagram or in which notation, or untangling a diagram that grew too large (diagram-design), or for converting Mermaid to draw.io and editing draw.io files (drawio-diagrams).
license: MIT
compatibility: Python 3.10 or later and mermaidx on PATH for scripts/check-mermaid.py; mmdc or mmdg only for exports.
metadata:
  author: Leonardo Flores
---

# Mermaid Diagrams

Write, check, and export diagrams in Mermaid's text syntax, kept in Markdown or `.mmd` files so they diff like code.
Which view answers the reader's question, and whether Mermaid suits it, is `diagram-design`'s job; load it first when
that choice is still open.

## Syntax Traps

The first line names the diagram type, such as `flowchart LR` or `sequenceDiagram`. These break a diagram, or change
it without an error:

- A misspelled keyword fails the parse, but Mermaid ignores a misspelled configuration key, so check each key against
  the destination version's configuration reference.
- A comment is a line of its own that starts with `%%`. Keep `{` away from the `%%`, because `%%{` opens a directive.
- Quote a label that holds punctuation, as in `A["Retry (3x)"]`, and write a quote or a symbol as an entity code, such
  as `#quot;` or `#9829;`.
- Lowercase `end` closes a flowchart subgraph, so a node named end is written `End` or `END`.

## References

| Diagram | Reference |
| -- | -- |
| Classes, relationships, and multiplicity | [references/class-diagrams.md](references/class-diagrams.md) |
| Messages, activations, and `alt`, `opt`, `par`, and `loop` blocks | [references/sequence-diagrams.md](references/sequence-diagrams.md) |
| Node shapes, decisions, subgraphs, and styling | [references/flowcharts.md](references/flowcharts.md) |
| Entities, keys, and cardinality | [references/erd-diagrams.md](references/erd-diagrams.md) |
| Composite and concurrent states, and splitting a large lifecycle | [references/state-diagrams.md](references/state-diagrams.md) |
| C4 context, container, and component views | [references/c4-diagrams.md](references/c4-diagrams.md) |
| Cloud services, infrastructure, and deployments | [references/architecture-diagrams.md](references/architecture-diagrams.md) |
| Themes, styling, configuration, and layout | [references/advanced-features.md](references/advanced-features.md) |

For any other type, such as Gantt, git graph, pie, or timeline, follow its syntax page for the destination's version.

## Best Practices

Keep one diagram per concept; split a large diagram into focused views.

Give every diagram `accTitle` and `accDescr`, which Mermaid writes into the SVG for assistive technology. Never
let a styled colour carry meaning alone: put the meaning in a label or a shape too, and check the diagram under
the `dark` theme when readers may use dark mode.

## Configuration and Theming

Configure diagrams using frontmatter:

```mermaid
---
config:
  theme: base
  themeVariables:
    primaryColor: "#ff6b6b"
---
flowchart LR
    A --> B
```

Theme, layout, and look options differ between Mermaid 12 and 13, so check the destination's version first, as the
next section says:

- Themes: `default`, `neutral`, `dark`, `forest`, and `base` work in both. Mermaid 13 renames v12's `default` theme to
  `classic`, gives the name `default` to a new theme, and adds the `neo` and `redux` families.
- Layout: Mermaid 13 lays out with its built-in `layered` engine, and reads v12's `dagre` as the same. `elk` works only
  where the host registered the ELK layout plugin; elsewhere Mermaid 13 draws with `layered` and warns. Mermaid 12
  uses ELK by default.
- Look: Mermaid 12 offers `look: classic`, `handDrawn`, and `neo`. Mermaid 13 ignores `look`: the theme sets the
  geometry, and hand-drawn output needs its plugin.

## Check That Every Diagram Renders

A diagram that fails to parse renders as an error box, or as nothing, and nobody notices until a reader does. Before
delivering, run the bundled check from the project over every file you wrote a diagram in, where `<skill-dir>` is this
skill's folder:

```bash
python3 "<skill-dir>/scripts/check-mermaid.py" docs/design.md diagrams/flow.mmd
```

It renders each fenced `mermaid` block and each `.mmd` file with `mermaidx`, offline and without a browser. Each failure
prints as `path:line: message`, at the file line where Mermaid found the error. Exit 0 means every diagram renders, 1
means at least one failed, and 2 means a usage error or a missing `mermaidx`. The check is done when every diagram
renders locally. Look at an export of any diagram a reader must act on.

Check the destination renderer's Mermaid version and preview the diagram there before delivery. On GitHub, render a
temporary fenced `mermaid` block containing only `info` to see the version. Use `architecture-beta` on Mermaid 11.1 or
later when the host still uses the older header. Use the unqualified `architecture` header only on Mermaid 13 or later.
Check that the host registers any custom icon packs and that its security settings allow the interactions you need. If
the destination lacks the required support, export a compatible image locally, link it, and keep the Mermaid source. Put
any essential interaction's label or link in the surrounding text when you deliver a static image.

See [GitHub's Mermaid instructions][github-diagrams], Mermaid's [architecture
syntax](https://mermaid.js.org/syntax/architecture), the [v13 header
change](https://github.com/mermaid-js/mermaid/pull/9051), and [flowchart
interactions](https://mermaid.js.org/syntax/flowchart.html#interaction).

## Exporting and Rendering

GitHub, GitLab, Obsidian, and Notion render a fenced `mermaid` block in place, each with its own Mermaid version, and
VS Code needs a Markdown Mermaid extension.

**Export options:**

- [mermaidx](https://github.com/MohammadRaziei/mermaidx) - Offline, with no browser or Node.js:
  `mermaidx -i input.mmd -o output.svg`
- [mmdg](https://github.com/bvolpato/mermaid-go-renderer) - A native Go port of Mermaid 12.2.0, offline and without a
  browser, for an export when mermaidx and `mmdc` are missing: `mmdg -i input.mmd -o output.svg`. Its SVGs embed
  fonts, about five times the size of mermaidx's, and `--no-font-embed` leaves them out. The checker still needs
  mermaidx, so without it, report the check as not run, whatever tool made the export. When a diagram uses a feature
  newer than Mermaid 12.2.0, compare the mmdg export with a mermaidx or `mmdc` render, or say in your report that you
  could not.
- [Mermaid Live Editor](https://mermaid.live) - Online editor with PNG/SVG export
- Mermaid CLI (`mmdc`): see [Render to a File With mermaid-cli](#render-to-a-file-with-mermaid-cli)

Export with mmdg rather than mmdr (mermaid-rs-renderer): mmdr 0.3.1 exits 0 on broken input and writes empty or
altered SVGs for several diagram types, so its exit status proves nothing.

### Render to a File With mermaid-cli

`mmdc`, Mermaid's own CLI, renders through a headless browser, so its output matches what a browser shows. Check
`command -v mmdc` first. When it is missing, report that, rather than running it through `npx` or Docker, which
download the package and a browser at run time.

```bash
mmdc -i flow.mmd -o flow.svg                         # the output extension picks svg, png, or pdf
mmdc -i flow.mmd -o flow.png -t dark -b transparent  # theme and background; -b has no effect on PDF
mmdc -i flow.mmd -o flow.png -s 2                    # scale factor, for a sharper PNG
mmdc -i design.md -o design.out.md                   # one SVG per mermaid block, and a copy that links them
```

`-` as the input or output reads stdin or writes stdout, and `-e` picks the format where no output extension can: on
stdout, or for the images of a Markdown input. `-c` takes a Mermaid JSON configuration. A browser launch error comes
from the host's browser or sandbox setup: report it with the error text, and leave the browser's launch options and the
`-p` Puppeteer configuration to whoever set up the host.

[github-diagrams]: https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams
