# C4 Model Diagrams

## Diagram Types

- `C4Context` shows a system, its users, and the external systems it interacts with.
- `C4Container` shows the applications and data stores within a system.
- `C4Component` shows the components within a container.
- Use a regular `classDiagram` for code-level detail.

Use `C4Dynamic` for ordered interactions. See [C4 dynamic syntax][dynamic].
Use `C4Deployment` for deployment nodes. See [C4 deployment syntax][deployment].

## Layout

Mermaid places C4 shapes in the order the statements appear. If shapes or labels overlap, reorder the statements,
set the shapes and boundaries per row with `UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")`, and nudge a
label with `UpdateRelStyle(from, to, $offsetX="-40", $offsetY="-20")`.

Mermaid supports directional relationship macros `Rel_U`, `Rel_D`, `Rel_L` and `Rel_R`.
For shape placement, use the statement order and row settings, since Mermaid lacks support for `Lay_*`.

## Elements and Relationships

Use `Person(alias, label, descr)`, `Container(alias, label, technology, descr)` and `Rel(from, to, label, technology)`.
The description and technology arguments are optional. Use `BiRel` for a bidirectional relationship.

`System`, `Container` and `Component` have `Db` and `Queue` variants, such as `SystemDb_Ext` and `ContainerQueue`.
Add `_Ext` for external elements, such as `Person_Ext` or `Component_Ext`.

## Context

```mermaid
C4Context
    Person(customer, "Customer", "Manages accounts")
    System(banking, "Banking System")
    System_Ext(email, "Email System")
    Rel(customer, banking, "Uses")
    Rel(banking, email, "Sends notifications", "SMTP")
```

## Container

```mermaid
C4Container
    Container_Boundary(banking, "Banking System") {
        Container(api, "API Application", "Node.js", "Serves accounts")
        ContainerDb(db, "Database", "PostgreSQL")
    }
    Rel(api, db, "Reads", "SQL")
```

## Component

```mermaid
C4Component
    Container_Boundary(api, "API") {
        Component(controller, "Controller", "Express Router", "Handles HTTP")
        Component(service, "Business Logic", "Service Layer")
    }
    Rel(controller, service, "Uses")
```

[deployment]: https://mermaid.js.org/syntax/c4.html#c4-deployment-diagram-c4deployment
[dynamic]: https://mermaid.js.org/syntax/c4.html#c4-dynamic-diagram-c4dynamic
