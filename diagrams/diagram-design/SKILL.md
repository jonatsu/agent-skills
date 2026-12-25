---
name: diagram-design
description: Decide whether a diagram is worth drawing, which view answers the reader's question, and which notation to draw it in (Mermaid, PlantUML, draw.io, or hand-laid SVG). Use when asked to diagram or visualize a system, flow, state machine, or layout, or to draw a map of one, without a notation named; to generate a diagram from maintained data; when a diagram grows too large or tangled; or to compare alternatives or link several views of one system in diagrams. Not for writing a notation chosen already (mermaid-diagrams, plantuml-diagrams, drawio-diagrams, svg-diagrams) or plotting a dataset.
license: MIT
metadata:
  author: Joonas Onatsu
---

# Diagram Design

Decide what to draw before anything is drawn: whether a diagram earns its place, which view answers the reader's
question, and which notation fits where the diagram renders. Then hand the drawing to the notation's skill. A
diagram fails most often because it shows the wrong view, or because everything was drawn in one picture.

## 1. Earn the Diagram

Name the question the reader brings, such as "what happens when the update fails after the reboot?". Draw only when
the answer is a structure, an order, or a set of relations that prose or a table would make the reader rebuild in
their head. Use a table for a list of things or for before and after values of the same fields. Write a sentence
for a one-shape diagram. When the request asks for a diagram this step rules out, say so and offer the table or
sentence before drawing; draw it if the user still wants it. The step is done when you can state the question and
what the diagram shows that the text beside it does not.

## 2. Generate It When You Can

When the content already lives in a maintained source, such as a partition table, a state table in code, a schema,
or a dependency manifest, generate the diagram from that source. Commit the generator beside the diagram, and say in
the document how to regenerate it. A hand-drawn copy of a maintained source drifts on the source's next change.
Hand-draw only what no source holds, and the layout a generator cannot make.

## 3. Pick the View

Match the reader's question to a view. When this table has no fit, look up more views in the [type
catalog](references/type-catalog.md).

| The reader asks | View |
| -- | -- |
| In what order do the parties exchange messages? | Sequence |
| Which states exist, and what moves the system between them? | State machine |
| How long does each step take, and which deadline applies? | Timing diagram, with units |
| In what order did or will things happen? | Timeline |
| Which path does a decision take? | Flowchart |
| What happens when each step fails, with many exits? | Activity diagram, or a table of step, failure, and outcome |
| Who does each step, and where does work change hands? | Swimlane |
| What runs where, and which boundaries separate it? | Deployment |
| What sits on top of what, and what does each layer carry? | Layer stack, with a side column per attribute |
| How is a fixed space, such as a disk or memory, divided? | Storage map drawn to scale |
| Which of several alternatives, and how do they differ? | Small multiples |
| How do three or more dimensions relate? | Overview plus linked detail views |

**Small multiples** compare alternatives side by side. Give every diagram in the set the same participants in the
same order, the same scale, and the same names, and mark what differs from the first one. Add a matrix of
alternative by property when the reader must choose between them.

**Overview plus linked views** serve a reader who must cross-reference more than two dimensions, such as boot
stages, keys, and partitions. Draw one overview of how the dimensions connect, then one detail view per question.
Every view shares its anchors: the same names, IDs, colours, and order. One giant diagram tangles the
dimensions, and unlinked separate diagrams lose the cross-links the reader came for.

## 4. Pick the Notation

Choose by where the diagram renders and who edits it. A project's existing convention wins while it can draw the
view.

| Situation | Notation | Skill |
| -- | -- | -- |
| Inline in Markdown on a renderer that shows Mermaid, within its size limits | Mermaid | `mermaid-diagrams` |
| A view the current renderer lays out badly even after splitting, or that needs what it lacks, such as phase dividers, timing, or C4 from a standard library | PlantUML | `plantuml-diagrams` |
| People edit it in a graphical editor, or annotate it during review | draw.io | `drawio-diagrams` |
| A view that needs precise hand placement, or a type no text notation draws | SVG | `svg-diagrams` |

Check where each copy will be read:

- Check the version of the renderer that will show the diagram: a Git forge or a documentation site may run an older
  Mermaid, which still needs `-beta` headers such as `architecture-beta`, and shows PlantUML only through a
  configured server.
- When the destination's own pipeline renders the view correctly, such as a documentation build that renders
  Mermaid, use it. Otherwise render locally to an image the destination supports, commit the editable source beside
  it, and check the figure in the exported document.

Load the chosen skill before writing the diagram. When it is not installed, follow the notation's own documentation.

## 5. Keep Each Diagram Small

Treat about nine nodes, twelve edges, eight participants, or 25 messages as the point to review the diagram at its
published size. When it is hard to follow, split it by phase, by question, or into an overview and its details.
Switch notation only when the split views still need a layout or a feature the current renderer cannot deliver.

## 6. Make It Readable

These hold in every notation:

- One or two focal elements carry the accent; everything else stays neutral.
- Give each kind of edge its own line style. Use direct labels or a legend to name what each kind means. Skip the legend
  when every meaningful distinction is clear from labels or standard notation at viewing size. Pair meaningful colours
  with a label, line style, or shape.
- Boundaries the reader must respect, such as trust zones, custody, or an air gap, appear as drawn boundaries.
- Irreversible steps are marked, and every failure path ends in a defined state.
- Alt text or one sentence of prose states what the diagram must show.

## 7. Plan, Draw, and Check

Before drawing, state the plan in one line: the reader's question, the view, the notation, and any split. When the
user can answer, let them redirect it; otherwise note the plan beside the result. After drawing, look at the
rendered image, not only the source.

A plan is done when it names the reader's question, the source, the view, the destination, and any split. A drawn
diagram is done when its rendered image answers that question at its published size.
