# Diagram Type Catalog

Use these common views to match a reader's question to a Mermaid or PlantUML form. A dash means the notation has no
native form. Draw any of these views by hand in SVG or draw.io. The notation columns use Mermaid 13.0.0 and PlantUML
1.2026.10. Check the destination's version and syntax before using a newer type.

## Contents

1. Structure and architecture
2. Behaviour and process
3. Time and plans
4. Hierarchy and grouping
5. Data and storage
6. Charts of values
7. Strategy and business
8. Specialist

## 1. Structure and Architecture

| Type | Shows | Mermaid | PlantUML |
| -- | -- | -- | -- |
| Architecture | Components and their connections in one snapshot | `architecture`, `C4Container`, `flowchart` | component, C4 from the standard library |
| Architecture delta | How a topology changes between before and after, with a list of changes | two `flowchart` diagrams side by side | two component diagrams |
| Current-state landscape | An existing system landscape by phase or department, before a change | `flowchart` | component |
| High-level system | An end-to-end stack on one platform, layer by layer | `architecture`, `flowchart` | component, deployment |
| Deployment | Where software runs: zones, hosts, artifacts, replicas, ports | `architecture`, `C4Deployment` | deployment, `@startnwdiag` for networks |
| Dependency graph | What depends on what, including fan-in and cycles a tree cannot show | `flowchart` | component |
| Data platform integration | Sources, the core platform, and consumers | `flowchart`, `architecture` | component |
| Layer stack | Stacked layers, each with what it carries, such as a chain of trust | `block` | — |
| Exploded view | The parts of one object pulled apart along one axis | — | — |
| Axonometric plan | One floor or site seen from above at an angle | — | — |

## 2. Behaviour and Process

| Type | Shows | Mermaid | PlantUML |
| -- | -- | -- | -- |
| Flowchart | Decision logic with branches | `flowchart` | activity |
| Activity | Steps, decisions, forks, and joins of one process, with partitions | `flowchart` | activity |
| Sequence | Messages between parties in time order | `sequenceDiagram`, `zenuml` | sequence |
| State machine | States, transitions, guards, composite and concurrent states | `stateDiagram-v2` | state |
| Swimlane | A process across actors, with its handoffs | `swimlane` | activity with swimlanes |
| Process with data handoffs | A multi-actor process and the data passed at each step | `flowchart` | activity |
| Data flow | Who does what to the data at each pipeline step | `flowchart` | activity, component |
| Loop | A reinforcing cycle whose last step feeds the first | `flowchart` | — |
| Steps | A short ordered method with numbered stages | — | — |
| Procedure chart | People and paperwork through an administrative procedure | — | — |
| Use case | Actors and the goals the system serves for them | `usecase` | use case |
| Event modeling | Commands, resulting events, and read models across stages | `eventmodeling` | — |
| User journey | What a person does across an experience, and how it feels | `journey` | — |
| Service blueprint | Customer actions against hidden service work, split by a line of visibility | — | — |

## 3. Time and Plans

| Type | Shows | Mermaid | PlantUML |
| -- | -- | -- | -- |
| Timing | Signal or state values over time, with durations and deadlines | — | timing |
| Timeline | Milestones in order, with no duration scale | `timeline`, `timeline LR`, `timeline TD` | — |
| Gantt | Tasks and phases on a calendar | `gantt` | `@startgantt` |
| Schedule network | Task precedence, the critical path, and float | `flowchart` | — |
| Git graph | Branches, merges, releases, and backports | `gitGraph` | — |
| Kanban | Work in progress by state, with limits and blocked items | `kanban` | — |
| Story map | A narrative backbone sliced into releases | — | — |

Use `timeline` for the default left-to-right layout. Use explicit `LR` or `TD` on Mermaid 11.14 or later. See [Mermaid's
timeline syntax](https://mermaid.js.org/syntax/timeline.html#direction-v11-14-0). PlantUML documents a
`@startchronology` form, but PlantUML 1.2026.10 rejects the example on its own
[chronology page](https://plantuml.com/chronology-diagram) (read 2026-12-25), so the catalog lists none.

```mermaid
timeline
    May : Pilot
    June : Launch
```

```mermaid
timeline LR
    May : Pilot
    June : Launch
```

```mermaid
timeline TD
    May : Pilot
    June : Launch
```

## 4. Hierarchy and Grouping

| Type | Shows | Mermaid | PlantUML |
| -- | -- | -- | -- |
| Tree | Parent and child relations | `treeView`, `mindmap`, `flowchart` | `@startwbs`, `@startmindmap` |
| Org chart | Ownership, reporting, and escalation between people, teams, or agents | `flowchart` | `@startwbs` |
| Nested | Hierarchy through containment or scope | `block`, `flowchart` subgraphs | component packages |
| Venn | Overlap between sets | `venn` | — |
| Pyramid or funnel | A ranked hierarchy or a drop-off between stages | — | — |

## 5. Data and Storage

| Type | Shows | Mermaid | PlantUML |
| -- | -- | -- | -- |
| Entity relationship | Entities, their fields, and relations | `erDiagram` | IE entities, `@startchen` |
| Database schema | Physical tables, types, constraints, indexes, and keys | `erDiagram` | class or IE entities |
| UML class | Classes with operations, inheritance, and composition | `classDiagram` | class |
| Medallion | Storage tiers with quality levels and access policies | `flowchart` | — |
| Access matrix | Permissions per role and component | — | — |
| Packet structure | Fixed-width fields by bit offset and length | `packet` | `@startpacketdiag` |
| Storage map | How a disk, flash, or memory range is divided, drawn to scale | — | — |
| Requirement traceability | Requirements, design elements, and tests linked by ID, with gaps | `requirementDiagram` | — |

## 6. Charts of Values

| Type | Shows | Mermaid | PlantUML |
| -- | -- | -- | -- |
| Bar | Quantities compared across categories | `xychart` | `@startchart` |
| Line | Trends over time, change between two states, or rank movement | `xychart` | `@startchart` |
| Scatter | Paired numeric observations shown as points, including bubble and box plot variants | — | `@startchart` |
| Pie | Shares of one whole, for a few parts | `pie` | — |
| Waterfall | A start total bridged to an end total by signed contributions | — | — |
| Treemap | Part of a whole where relative size is the story | `treemap` | — |
| Heatmap | A value per cell of a cross-table | — | — |
| Sankey | A quantity splitting and merging across stages | `sankey` | — |
| Radar | Several entities scored on three to five criteria | `radar` | — |
| Polar | One series across cyclic categories | — | — |
| Unit grid | One whole counted in equal units out of 100 | — | — |
| Quadrant | Items placed on two axes for prioritization | `quadrantChart` | — |

## 7. Strategy and Business

| Type | Shows | Mermaid | PlantUML |
| -- | -- | -- | -- |
| Wardley map | A value chain against evolution | `wardley` | — |
| Fishbone | Causes of one effect, grouped by category | `ishikawa` | — |

## 8. Specialist

| Type | Shows | Mermaid | PlantUML |
| -- | -- | -- | -- |
| SBGN | A biological process as a graph of species and processes | — | — |
