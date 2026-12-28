# Flowcharts

Start with `flowchart` and a direction. Use `TD` or `TB` for top to bottom, `BT` for bottom to top,
`LR` for left to right or `RL` for right to left.

Use `End` as a node ID. Lowercase `end` closes a subgraph.

## Node Shapes

| Shape | Syntax |
| -- | -- |
| Rectangle (step) | `A[text]` |
| Rounded | `A(text)` |
| Stadium (start or end) | `A([text])` |
| Subroutine | `A[[text]]` |
| Cylinder (database) | `A[(text)]` |
| Circle | `A((text))` |
| Asymmetric flag | `A>text]` |
| Rhombus (decision) | `A{text}` |
| Hexagon | `A{{text}}` |
| Parallelogram | `A[/text/]`, `A[\text\]` |
| Trapezoid | `A[/text\]`, `A[\text/]` |

Use `A@{ shape: cloud, label: "text" }` for an expanded shape on Mermaid 11.3 or later.

## Connections

| Connection | Syntax |
| -- | -- |
| Arrow | `A --> B` |
| Open link | `A --- B` |
| Label | `A -->\|text\| B` |
| Dotted | `A -.-> B` |
| Thick | `A ==> B` |
| Fan-out and fan-in | `A --> B & C`, `B & C --> D` |
| Chain | `A --> B --> C` |

## Subgraphs

Subgraphs can nest. When any node inside a subgraph links outside it, the subgraph inherits its parent's direction.
Link to the subgraph ID itself to keep its `direction`.

```mermaid
flowchart LR
    subgraph work[Work]
        direction TB
        A --> B
    end
    work --> End
```

## Styling

Use `style` for one node and `classDef` with `:::` for a reusable style.
`linkStyle` takes a zero-based edge index in declaration order.

```mermaid
flowchart LR
    A --> B:::result
    style A fill:#eee
    classDef result fill:#cfc
    linkStyle 0 stroke:#369
```
