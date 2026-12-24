# Class and ER Diagrams

Use a class diagram for the types in a code model and how they relate. Use an entity diagram for a database schema,
and the Chen notation when the audience expects entities, relationships, and cardinalities.

## Class Diagrams

Declare each class with its attributes and operations, marked `+` public, `-` private, and `#` protected. Use
`hide empty members` so a class without members draws as a plain box. Use `hide stereotype` so a focal class shows no
label. Give each relation its own arrow: inheritance `<|--`, composition `*--`, plain reference `-->`. Name the arrows
in a `legend`.

```plantuml
@startuml
hide empty members
hide stereotype
skinparam class {
  BackgroundColor #F5F5F5
  BorderColor #555555
  BackgroundColor<<focal>> #FFD966
}

abstract class Image {
  +digest : String
  +size : Integer
  +verify() : Boolean
}
class RootfsImage <<focal>> {
  +slot : Slot
}
class Manifest {
  +version : String
  +signature : Bytes
}
class Slot {
  +name : String
  +state : String
}

Image <|-- RootfsImage
Manifest *-- "1..*" Image : lists
RootfsImage --> Slot : written to
legend right
  Triangle: inheritance. Diamond: composition. Arrow: reference.
endlegend
@enduml
```

Split a diagram of more than about a dozen classes by package or by question.

## Entity Diagrams for Schemas

Use `entity` with `*` before a mandatory column and `--` between the key columns and the others. Write the key kind
as `<<PK>>` or `<<FK>>`. Relations use crow's foot ends. `||` is exactly one. `o{` is zero or many on the right, and
`}o` is zero or many on the left. Add `hide circle` to drop the class icon, and `skinparam linetype ortho` for
right-angled lines.

```plantuml
@startuml
hide circle
skinparam linetype ortho

entity "Device" as dev {
  *id : number <<PK>>
  --
  *model : text
  slot_active : text
}
entity "Update" as upd {
  *id : number <<PK>>
  --
  *device_id : number <<FK>>
  *state : text
}
dev ||--o{ upd : receives
@enduml
```

## Chen Notation

Wrap the diagram in `@startchen` and `@endchen`. Declare each `entity` with its attributes, and mark a key with
`<<key>>`. Declare a `relationship`, and connect it to each entity with a cardinality in the link, as in `-1-` and
`-N-`.

```plantuml
@startchen
entity Device {
  id <<key>>
  model
}
entity Update {
  id <<key>>
  state
}
relationship Receives {
}
Device -1- Receives
Receives -N- Update
@endchen
```
