---
name: mermaid-diagrams
description: Create and edit diagrams in Mermaid syntax, kept as text in Markdown or rendered to images, including class, sequence, flowchart, entity-relationship, C4, architecture, state, git graph, Gantt, and pie diagrams. Use when Mermaid is requested or already chosen, when writing, rendering, or checking a `.mmd` file or a Mermaid block, when fixing one that fails to render, or when repairing an SVG exported from Mermaid by fixing its source. Not for choosing what to diagram or in which notation, or untangling a diagram that grew too large (diagram-design), or for converting Mermaid to draw.io and editing draw.io files (drawio-diagrams).
license: MIT
compatibility: Python 3.10 or later and mermaidx on PATH for scripts/check-mermaid.py.
metadata:
  author: Leonardo Flores
---

# Mermaid Diagramming

Create professional software diagrams using Mermaid's text-based syntax. Mermaid renders diagrams from simple text
definitions, making diagrams version-controllable, easy to update, and maintainable alongside code.

Which view answers the reader's question, and whether Mermaid is the notation for it, is `diagram-design`'s job; load
it first when that choice is still open.

## Core Syntax Structure

All Mermaid diagrams follow this pattern:

```text
diagramType
  definition content
```

**Key principles:**

- First line declares diagram type (e.g., `classDiagram`, `sequenceDiagram`, `flowchart`)
- Use `%%` for comments
- Line breaks and indentation improve readability but aren't required
- Unknown words break diagrams; parameters fail silently

## Quick Start Examples

### Class Diagram (Domain Model)

```mermaid
classDiagram
    Title -- Genre
    Title *-- Season
    Title *-- Review
    User --> Review : creates

    class Title {
        +string name
        +int releaseYear
        +play()
    }

    class Genre {
        +string name
        +getTopTitles()
    }
```

### Sequence Diagram (API Flow)

```mermaid
sequenceDiagram
    participant User
    participant API
    participant Database

    User->>API: POST /login
    API->>Database: Query credentials
    Database-->>API: Return user data
    alt Valid credentials
        API-->>User: 200 OK + JWT token
    else Invalid credentials
        API-->>User: 401 Unauthorized
    end
```

### Flowchart (User Journey)

```mermaid
flowchart TD
    Start([User visits site]) --> Auth{Authenticated?}
    Auth -->|No| Login[Show login page]
    Auth -->|Yes| Dashboard[Show dashboard]
    Login --> Creds[Enter credentials]
    Creds --> Validate{Valid?}
    Validate -->|Yes| Dashboard
    Validate -->|No| Error[Show error]
    Error --> Login
```

### ERD (Database Schema)

```mermaid
erDiagram
    USER ||--o{ ORDER : places
    ORDER ||--|{ LINE_ITEM : contains
    PRODUCT ||--o{ LINE_ITEM : includes

    USER {
        int id PK
        string email UK
        string name
        datetime created_at
    }

    ORDER {
        int id PK
        int user_id FK
        decimal total
        datetime created_at
    }
```

## Detailed References

For in-depth guidance on specific diagram types, see:

- **[references/class-diagrams.md](references/class-diagrams.md)** - Domain modeling, relationships (association,
  composition, aggregation, inheritance), multiplicity, methods/properties
- **[references/sequence-diagrams.md](references/sequence-diagrams.md)** - Actors, participants, messages (sync/async),
  activations, loops, alt/opt/par blocks, notes
- **[references/flowcharts.md](references/flowcharts.md)** - Node shapes, connections, decision logic, subgraphs,
  styling
- **[references/erd-diagrams.md](references/erd-diagrams.md)** - Entities, relationships, cardinality, keys, attributes
- **[references/state-diagrams.md](references/state-diagrams.md)** - Composite and concurrent states, choices, and
  splitting a large lifecycle
- **[references/c4-diagrams.md](references/c4-diagrams.md)** - System context, container, component diagrams, boundaries
- **[references/architecture-diagrams.md](references/architecture-diagrams.md)** - Cloud services, infrastructure, CI/CD
  deployments
- **[references/advanced-features.md](references/advanced-features.md)** - Themes, styling, configuration, layout
  options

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

**Available themes:** default, forest, dark, neutral, base

**Layout options:**

- `layout: dagre` (default) - Classic balanced layout
- `layout: elk` - Advanced layout for complex diagrams (requires integration)

**Look options:**

- `look: classic` - Traditional Mermaid style
- `look: handDrawn` - Sketch-like appearance

## Check That Every Diagram Renders

A diagram that fails to parse renders as an error box, or as nothing, and nobody notices until a reader does. Before
delivering, run the bundled check from this skill's directory over every file you wrote a diagram in:

```bash
python3 scripts/check-mermaid.py docs/design.md diagrams/flow.mmd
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

**Native support in:**

- GitHub/GitLab - Automatically renders in Markdown
- VS Code - With Markdown Mermaid extension
- Notion, Obsidian, Confluence - Built-in support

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

## Common Pitfalls

- **Breaking characters** - Avoid `{}` in comments, use proper escape sequences for special characters

[github-diagrams]: https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams
