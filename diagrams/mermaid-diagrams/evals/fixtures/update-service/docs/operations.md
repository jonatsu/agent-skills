# Operations

## Rolling Out an Update

Stage the update on the server, then watch the fleet move through the rollout.

> **Rollout stages.** A rollout widens in three steps.
>
> ```mermaid
> flowchart LR
>     Canary[Canary: 1% of devices] --> Early[Early: 10% (opt-in)]
>     Early --> Fleet[Whole fleet]
> ```

## Writing Your Own Runbook Pages

A runbook page may include a diagram. Write it as a Mermaid block, like this:

````markdown
```mermaid
flowchart LR
    Step one --> Step two
```
````

Your documentation site also shows rendered examples from `mermaid-example` blocks:

```mermaid-example
flowchart LR
    Example
```
