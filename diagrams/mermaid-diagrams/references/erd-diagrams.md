# Entity Relationship Diagrams (ERD)

## Entities and Attributes

Use an entity name alone for an entity without attributes.

An attribute is `type name`, then optional keys from `PK`, `FK`, `UK` (comma-separated),
then an optional double-quoted comment. Put `NOT NULL` or a default in the comment.

```mermaid
erDiagram
    BUILD ||--|{ ARTIFACT : produces
    BUILD {
        int id PK
    }
    ARTIFACT {
        int build_id PK, FK
        string path PK
        string digest UK "NOT NULL"
    }
```

## Relationships

Each side of a relationship has a two-character marker. Use the form for its side of the line.

| Meaning | Left | Right |
| -- | -- | -- |
| Exactly one | `\|\|` | `\|\|` |
| Zero or one | `\|o` | `o\|` |
| One or more | `}\|` | `\|{` |
| Zero or more | `}o` | `o{` |

`--` draws a solid line for an identifying relationship (the child cannot exist without the parent).
`..` draws a dashed line for a non-identifying one.

A label describes the relationship from the left entity's perspective. Quote a label that contains spaces.

```mermaid
erDiagram
    CATEGORY |o..o{ CATEGORY : "is parent of"
```

For an explicit junction table, connect both entities to the junction.

```mermaid
erDiagram
    STUDENT ||--o{ ENROLLMENT : has
    COURSE ||--o{ ENROLLMENT : includes
```
