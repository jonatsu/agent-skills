# Release Flow

A release moves through four steps.

```mermaid
---
config:
  look: handDrawn
  layout: elk
---
flowchart LR
    Tag[Tag release] --> Build[Build artifacts]
    Build --> Sign[Sign artifacts]
    Sign --> Publish[Publish to registry]
```
