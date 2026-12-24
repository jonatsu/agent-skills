# Timing Diagrams

Use a timing diagram to show when signals change and whether a deadline holds, such as a health check after a
reboot.

## Signal Types

Declare each signal at the top, in reading order, with a type and an `as` alias.

| Keyword | Draws | Use for |
| -- | -- | -- |
| `robust` | Named states as a stepped line | A component with several states |
| `concise` | Named states as bars | A compact view of a state sequence |
| `binary` | A high or low line | A flag or a pin |
| `clock` | A regular pulse, with `with period <n>` | A reference tick |

## Times and States

Set a time with `@<time>` and then give each signal's new state with `<alias> is <state>`. A time such as `@100` is
absolute. A time such as `@+5` is relative to the previous `@` line. Use one style after the first `@0`.

```plantuml
@startuml
robust "Update client" as UC
concise "Bootloader" as BL
binary "Health check OK" as HC
clock "Watchdog 1 s" as WD with period 1

@0
UC is Idle
BL is Slot_A
HC is low

@+3
UC is Staging

@+5
UC is Rebooting
BL is Trial_B

@+4
UC is Verifying
HC is high
@enduml
```

Quote a state name that contains a space, as in `UC is "Waiting for reboot"`; an unquoted one is a syntax error.

## Constraints and Deadline Windows

Draw a duration with `@<start> <-> @<end> : text`, and put the unit in the text. Shade a deadline window with
`highlight <start> to <end> <colour> : caption`. Use the accent colour for the one window the design depends on.

```plantuml
@startuml
scale 100 as 50 pixels
robust "Update client" as UC
concise "Bootloader" as BL
binary "Health check OK" as HC

@0
UC is Idle
BL is Slot_A
HC is low

@100
UC is Rebooting
BL is Trial_B

@250
HC is high

@300
UC is Confirmed
BL is Slot_B

@100 <-> @300 : 200 ms health deadline
highlight 100 to 300 #FFD966 : Deadline window
@enduml
```

A constraint can name a signal, as in `UC@0 <-> @50 : 50 ms`, to attach it to that signal's line.

## Scale

`scale <time units> as <pixels> pixels` sets how wide a span of time draws. In the example above, 100 time units take
50 pixels. Choose a time unit that matches the text, such as one unit per millisecond, so the labels carry the unit.
Make the failure case its own diagram, with the deadline missed and the end state named.
