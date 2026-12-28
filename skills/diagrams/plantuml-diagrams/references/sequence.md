# Sequence Diagrams

Use a sequence diagram when the order of messages between parties is the point, such as an update install.

## Contents

- Participants and trust boxes
- Phases and hard boundaries
- Alternatives, options, and loops
- References, activation, and numbering
- Long labels and splitting

## Participants and Trust Boxes

Declare every participant at the top, in reading order from left to right. Put each trust domain in a
`box ... end box`, so a custody or network boundary is a drawn shape, not a note. Mark an irreversible step with an
accent-coloured note.

```plantuml
@startuml
participant "Update client" as UC
participant "Bootloader" as BL
participant "TPM" as TPM
box "Signing domain" #EEEEEE
  participant "Signing host" as SH
  participant "HSM" as HSM
end box

== Fetch ==
UC -> SH : request signed manifest
SH -> HSM : sign(manifest digest)
HSM --> SH : signature
SH --> UC : manifest + signature

== Switch ==
UC -> BL : set next slot = B
note right of BL #FFD966 : irreversible: slot A\nis no longer the default
BL -> TPM : extend PCR 8 with slot B digest
@enduml
```

Use `->` for a request and `-->` for its reply. When a diagram has more than one kind of edge, give each kind its own
line style and name each kind in a `legend`.

## Phases and Hard Boundaries

Split a long flow into phases with `== Name ==`. Draw a reboot, power loss, or other boundary where memory is lost as a
divider followed by `hnote across`.

```plantuml
@startuml
participant "Update client" as UC
participant "Bootloader" as BL
participant "Health check" as HC

UC -> BL : set next slot = B
== Reboot ==
hnote across : Device reboots. RAM state is lost; only flash and TPM persist.
BL -> BL : boot slot B in trial mode
BL -> HC : start
HC --> BL : healthy
@enduml
```

## Alternatives, Options, and Loops

Use `alt`/`else` for exclusive branches, `opt` for a step that may not happen, `loop` for repetition, and `group` for a
named block. Every `alt` branch must end in a defined state, so write the end state as a note.

```plantuml
@startuml
participant "Update client" as UC
participant "Health check" as HC
participant "Bootloader" as BL

UC -> HC : run checks on slot B
alt all checks pass
  HC --> UC : healthy
  UC -> BL : mark slot B good
else a check fails
  HC --> UC : unhealthy
  UC -> BL : mark slot B bad
  note right : ends in: slot A active
end
opt rollback requested
  UC -> BL : select slot A
end
loop every 5 s, at most 12 times
  UC -> HC : poll status
end
@enduml
```

## References, Activation, and Numbering

`ref over A, B : text` points to another diagram, drawn as a box over the participants. `activate` and `deactivate`
show when a participant is busy; a colour after `activate` highlights it. `autonumber` numbers the messages.

```plantuml
@startuml
autonumber
participant "Update client" as UC
participant "Package registry" as REG

UC -> REG : GET manifest
activate REG
REG --> UC : manifest
deactivate REG
ref over UC, REG : Verify signature (see verify.puml)
UC -> REG : GET image
activate REG #FFD966
REG --> UC : image bytes
deactivate REG
@enduml
```

## Long Labels and Splitting

Break a long label with `\n`, or set `skinparam maxMessageSize <pixels>` to wrap every message automatically.

```plantuml
@startuml
skinparam maxMessageSize 120
participant "Update client" as UC
participant "Package registry" as REG

UC -> REG : request the manifest for the next release channel
REG --> UC : manifest
@enduml
```

Each source file must produce one SVG named after it. Split a diagram of more than about a dozen participants or
messages into one file per phase. Never use `newpage`: it writes extra SVGs, named `<name>_001.svg`, that the checker
does not compare.
