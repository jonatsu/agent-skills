# Class Diagrams

## Classes and Members

Give a bare class name to declare a class without members. Use `class Name { … }` to declare members together.
Prefix a member with `+` for public, `-` for private, `#` for protected or `~` for package visibility.

```mermaid
classDiagram
    class Report {
        -String title
        +rename(title)
        +getTitle() String
    }
```

## Relationships

| Relationship | Syntax |
| -- | -- |
| Association | `A --> B` |
| Composition | `Whole *-- Part` |
| Aggregation | `Group o-- Member` |
| Inheritance | `Parent <\|-- Child` |
| Dependency | `Caller ..> Dependency` |
| Realization | `Implementation ..\|> Interface` |
| Solid link | `A -- B` |
| Dashed link | `A .. B` |

Quote the multiplicity next to each end. Add `: label` after the relationship.

```mermaid
classDiagram
    Shelf "1" --> "0..*" Box : holds
```

## Stereotypes and Method Classifiers

The text in `<<...>>` is free. `interface`, `abstract`, `enumeration` and `service` are conventional.
A trailing `*` marks a method abstract and `$` marks it static.
Put the return type first (`+area() int*`).

```mermaid
classDiagram
    class Shape {
        <<abstract>>
        +draw()*
    }
```

## Generic Classes

Use tildes around type parameters.

```mermaid
classDiagram
    class List~T~ {
        +get(index: int) T
    }
    List~String~ <-- StringProcessor
```
