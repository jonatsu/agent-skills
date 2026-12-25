# State Diagrams

Start the diagram with `stateDiagram-v2`. Newer Mermaid accepts it as an alias of `stateDiagram`, and older
renderers, such as a Git forge's, need it.

## Transitions

Label every transition with the event that fires it, and add the guard where there is one, such as
`Downloading --> Failed : signature invalid`. End every failure path in a named state, never in a dead end.

Use `<<choice>>` for a guard with several outcomes, and label each outgoing transition with its condition.

## Composite States

Group the states of one phase into a composite state with `state Name { ... }`. Enter it through its own `[*]` start,
and leave it through its `[*]` end or by a transition from the composite itself.

A transition between internal states of two different composites is not supported. Mermaid renders it without an
error, so the checker cannot catch it. Route the transition through the composites' boundaries instead: end the inner
state at `[*]`, then draw the transition from one composite to the other.

```mermaid
stateDiagram-v2
    accTitle: Update lifecycle
    accDescr: An update is downloaded, verified, installed to the inactive slot, then trial-booted and either committed or rolled back.
    [*] --> Idle
    Idle --> Downloading : update offered
    state Downloading {
        [*] --> Fetching
        Fetching --> Verifying : image complete
        Verifying --> [*] : signature valid
    }
    Downloading --> Failed : signature invalid
    Downloading --> Installing
    state Installing {
        [*] --> Writing
        Writing --> Switching : slot written
        Switching --> [*]
    }
    Installing --> TrialBoot : reboot
    state verdict <<choice>>
    TrialBoot --> verdict
    verdict --> Committed : health check passes
    verdict --> RolledBack : health check fails or times out
    Committed --> Idle
    RolledBack --> Idle
    Failed --> Idle : retry later
```

## Concurrent States

Split a composite into concurrent regions with `--` when its parts run at the same time, such as serving and health
probing.

```mermaid
stateDiagram-v2
    [*] --> Running
    state Running {
        [*] --> Serving
        Serving --> Draining : shutdown requested
        --
        [*] --> Healthy
        Healthy --> Degraded : probe fails
        Degraded --> Healthy : probe passes
    }
    Running --> [*]
```

Use `<<fork>>` and `<<join>>` when parallel work starts and ends together.

```mermaid
stateDiagram-v2
    state fork_state <<fork>>
    state join_state <<join>>
    [*] --> fork_state
    fork_state --> Flashing
    fork_state --> Logging
    Flashing --> join_state
    Logging --> join_state
    join_state --> Done
    Done --> [*]
```

## Splitting a Large Lifecycle

When the machine outgrows one readable diagram, draw an overview of the top-level states as plain states, then one
diagram per composite. Use the same state names in every view, so a reader can trace a state from the overview into
its detail.
