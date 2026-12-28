# State Diagrams

Use a state diagram to show the states a thing can be in and what moves it between them, such as an A/B update slot.

## Contents

- Composite states and direction
- Concurrent regions
- Guards, choices, and terminal states
- History, entry points, and exit points
- Focal state, invariants, and actors

## Composite States and Direction

Put `hide empty description` first, so states without a body draw as plain rounded boxes. Group related states in
`state Name { ... }`. Add `left to right direction` when the diagram runs wider than it is tall.

```plantuml
@startuml
hide empty description
left to right direction

[*] --> Running
state Running {
  [*] --> SlotA
  SlotA --> SlotB : update client stages image
  SlotB --> SlotA : bootloader rolls back [trial failed]
}
Running --> Maintenance : operator enters service mode
Maintenance --> Running : operator exits service mode
@enduml
```

## Concurrent Regions

Inside a composite state, `--` starts the next region below the previous one, and `||` starts it beside. Each region
has its own `[*]` start. Regions do not constrain each other. Enforce a coupling rule with a guard that names the other
region's state, and repeat the rule in a note.

```plantuml
@startuml
hide empty description
state Update {
  state "Slot A" as A {
    [*] --> ActiveA
    ActiveA --> TrialA : update client stages image [slot B not in trial]
    TrialA --> ActiveA : health check fails
    TrialA --> Confirmed : health check passes
  }
  --
  state "Slot B" as B {
    [*] --> InactiveB
    InactiveB --> TrialB : update client stages image [slot A not in trial]
    TrialB --> InactiveB : health check fails
  }
}
note bottom of Update
  Invariant: never both slots in trial.
  Each trial transition is guarded by the other slot's state.
end note
@enduml
```

## Guards, Choices, and Terminal States

Write a guard in brackets, such as `[signature valid]`, on the transition it controls. Use
`state name <<choice>>` for a decision with several guarded exits. Give every failure its own end state, so no branch
stops without an outcome.

```plantuml
@startuml
hide empty description
state verify <<choice>>
state fin <<end>>
[*] --> Staged
Staged --> verify : update client checks signature
verify --> Trial : [signature valid]
verify --> Rejected : [signature invalid]
Trial --> Confirmed : health check confirms
Trial --> RolledBack : health check fails or timeout
Rejected --> fin
Confirmed --> fin
RolledBack --> fin
@enduml
```

## History, Entry Points, and Exit Points

Target `State[H]` to resume a composite state where it left off. Declare `<<entryPoint>>` and `<<exitPoint>>` states
inside a composite to name where outside transitions attach.

```plantuml
@startuml
hide empty description
state Update {
  [*] --> Downloading
  Downloading --> Writing : image complete
}
[*] --> Idle
Idle --> Update : update client starts
Update --> Paused : operator pauses
Paused --> Update[H] : operator resumes
Update --> Idle : update client finishes
@enduml
```

```plantuml
@startuml
hide empty description
state Install {
  state in1 <<entryPoint>>
  state out1 <<exitPoint>>
  in1 --> Writing
  Writing --> out1
}
[*] --> in1
out1 --> Reboot : bootloader switches slot
Reboot --> [*]
@enduml
```

## Focal State, Invariants, and Actors

Name the actor that causes each transition in its label, as in `update client stages image`, so a reader sees who acts.
Give the one state the design must get right an accent colour through a stereotype, and name the colour in a legend.

```plantuml
@startuml
hide empty description
hide stereotype
skinparam state {
  BackgroundColor #F5F5F5
  BorderColor #555555
  BackgroundColor<<focal>> #FFD966
  BorderColor<<focal>> #B8860B
}
state "Trial boot" as Trial <<focal>>
[*] --> Active
Active --> Trial : update client switches slot
Trial --> Active : health check fails (bootloader reverts)
Trial --> Confirmed : health check passes (update client marks good)
Confirmed --> [*]
legend right
  Yellow: the state the design must get right.
endlegend
@enduml
```
