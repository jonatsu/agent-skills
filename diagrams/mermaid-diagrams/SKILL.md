---
name: mermaid-diagrams
description: Create and edit diagrams in Mermaid syntax, kept as text in Markdown or rendered to images, including class, sequence, flowchart, entity-relationship, C4, architecture, state, git graph, Gantt, and pie diagrams. Use when Mermaid is requested or already chosen, or when writing, fixing, rendering, or checking a `.mmd` file or a Mermaid block. Not for choosing what to diagram or in which notation (diagram-design), or draw.io files (drawio-diagrams).
license: MIT
metadata:
  author: Leonardo Flores
---

# Mermaid Diagramming

Create professional software diagrams using Mermaid's text-based syntax. Mermaid renders diagrams from simple text
definitions, making diagrams version-controllable, easy to update, and maintainable alongside code.

## Core Syntax Structure

All Mermaid diagrams follow this pattern:

```mermaid
diagramType
  definition content
```

**Key principles:**

- First line declares diagram type (e.g., `classDiagram`, `sequenceDiagram`, `flowchart`)
- Use `%%` for comments
- Line breaks and indentation improve readability but aren't required
- Unknown words break diagrams; parameters fail silently

## Diagram Type Selection Guide

**Choose the right diagram type:**

1. **Class Diagrams** - Domain modeling, OOP design, entity relationships

   - Domain-driven design documentation
   - Object-oriented class structures
   - Entity relationships and dependencies

2. **Sequence Diagrams** - Temporal interactions, message flows

   - API request/response flows
   - User authentication flows
   - System component interactions
   - Method call sequences

3. **Flowcharts** - Processes, algorithms, decision trees

   - User journeys and workflows
   - Business processes
   - Algorithm logic
   - Deployment pipelines

4. **Entity Relationship Diagrams (ERD)** - Database schemas

   - Table relationships
   - Data modeling
   - Schema design

5. **C4 Diagrams** - Software architecture at multiple levels

   - System Context (systems and users)
   - Container (applications, databases, services)
   - Component (internal structure)
   - Code (class/interface level)

6. **State Diagrams** - State machines, lifecycle states

7. **Git Graphs** - Version control branching strategies

8. **Gantt Charts** - Project timelines, scheduling

9. **Pie/Bar Charts** - Data visualization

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

It renders each fenced `mermaid` block and each `.mmd` file with `mermaidx`, offline and without a browser. Each
failure prints as `path:line: message`, at the file line where Mermaid found the error. Exit 0 means every diagram
renders, 1 means at least one failed, and 2 means a usage error or a missing `mermaidx`. The check is done when every
diagram renders. It proves the syntax, not the layout, so look at an export of any diagram a reader must act on.

## Exporting and Rendering

**Native support in:**

- GitHub/GitLab - Automatically renders in Markdown
- VS Code - With Markdown Mermaid extension
- Notion, Obsidian, Confluence - Built-in support

**Export options:**

- [mermaidx](https://github.com/MohammadRaziei/mermaidx) - Offline, with no browser or Node.js:
  `mermaidx -i input.mmd -o output.svg`
- [Mermaid Live Editor](https://mermaid.live) - Online editor with PNG/SVG export
- Mermaid CLI (`mmdc`): see [Render to a File With mermaid-cli](#render-to-a-file-with-mermaid-cli)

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

## When to Create Diagrams

Draw a diagram when the user asks for one, or when a relationship or flow is easier to read as a picture than as
prose.
