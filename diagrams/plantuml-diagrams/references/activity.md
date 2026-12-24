# Activity Diagrams

Use an activity diagram to show who does which step, with decisions and failure exits, such as an update install.

## Contents

- Syntax and swimlanes
- Decisions
- Parallel work and failure exits
- Failure trees

## Syntax and Swimlanes

Write the current syntax: `:action;` steps between `start` and `stop`, with `if`, `while`, `fork`, and `switch`
blocks. Do not use the legacy syntax with `-->` arrows and `(*)` nodes. Change swimlane with `|Lane name|`, and declare
the lanes in reading order by using them in that order. Attach a note to the step above it.

```plantuml
@startuml
|Update client|
start
:Download image;
|Signing host|
:Check signature;
|Update client|
if (signature valid?) then (yes)
  :Write image to slot B;
else (no)
  :Delete image;
  stop
endif
:Set next slot = B;
note right #FFD966
  Irreversible: the next boot
  uses slot B.
end note
stop
@enduml
```

## Decisions

Use `if (question?) then (yes) ... elseif (question?) then (yes) ... else (no) ... endif` for a chain of conditions.
Use `switch (value)` with `case (label)` for a choice among named values.

```plantuml
@startuml
start
:Run health checks;
if (all checks pass?) then (yes)
  :Mark slot B good;
elseif (timeout reached?) then (yes)
  :Mark slot B bad;
else (no)
  :Retry in 30 s;
endif
switch (result)
case (good)
  :Report success;
case (bad)
  :Select slot A;
endswitch
stop
@enduml
```

## Parallel Work and Failure Exits

`fork`, `fork again`, and `end fork` run branches in parallel, and the branches rejoin. Group steps that belong
together in `partition "Name" { ... }`. `stop` draws an end symbol. `kill` and `detach` end a branch with no symbol.
Every failure exit names its outcome: make the last action before `kill` or `detach` state it, as in
`:Slot A stays active;`.

```plantuml
@startuml
start
:Download image;
if (signature valid?) then (no)
  :Delete image; slot A stays active;
  kill
endif
fork
  :Verify rootfs hash;
fork again
  :Check free space;
end fork
:Write image;
partition "Trial boot" {
  :Reboot into slot B;
  if (boot reached health check?) then (yes)
    :Confirm slot B;
    stop
  else (no)
    :Bootloader reverts; slot A is active;
    detach
  endif
}
@enduml
```

## Failure Trees

An activity diagram with more than about twenty exits reads worse than a table. List each step, its failure, and its
outcome in a table. Keep the diagram for the success path and the few branches that change the outcome.

| Step | Failure | Outcome |
| -- | -- | -- |
| Download image | Network lost | Retry; slot A stays active |
| Check signature | Signature invalid | Image deleted; slot A stays active |
| Trial boot | Health check times out | Bootloader reverts to slot A |
