# Sequence Diagrams

## Participants and Messages

Use `participant` for a box and `actor` for a stick figure. Use `as` to alias a participant or actor.
`autonumber` numbers the messages.

```mermaid
sequenceDiagram
    actor A
    participant B as Service B
    autonumber
    A->>B: Request
    B-->>A: Reply
```

| Arrow | Appearance |
| -- | -- |
| `->>` | Solid arrow |
| `-->>` | Dotted arrow |
| `-)` | Solid open arrow (asynchronous) |
| `--)` | Dotted open arrow (asynchronous) |
| `-x` | Solid line with a cross (lost or failed message) |

## Activations

Append `+` to a message arrow to activate the target (`->>+`).
Append `-` to the return arrow to deactivate the sender (`-->>-`).

```mermaid
sequenceDiagram
    A->>+B: Request
    B-->>-A: Reply
```

## Branches and Parallel Messages

Use `alt` and `else` for alternatives, and `par` and `and` for parallel branches. Close each block with `end`.

```mermaid
sequenceDiagram
    alt Cached
        A->>B: Read cache
    else Cache miss
        A->>C: Fetch
    end
    par Store
        A->>B: Save
    and Notify
        A->>C: Publish
    end
```

## Optional Messages, Loops, and Breaks

```mermaid
sequenceDiagram
    opt Refresh requested
        A->>B: Refresh
    end
    loop Until ready
        A->>B: Poll
        break Timed out
            B-->>A: Failed
        end
    end
```

## Notes

Use `right of` or `left of` for a side note. Use `over` with one participant or a comma-separated pair.

```mermaid
sequenceDiagram
    participant A
    participant B
    Note over A,B: Shared context
    Note right of A: Local context
```

## Actor Links

Use `link A: Documentation @ https://example.com` for an actor menu.
On Mermaid 13, actor menus have the same prerequisites as
[JavaScript callbacks](advanced-features.md#click-events-and-links).
