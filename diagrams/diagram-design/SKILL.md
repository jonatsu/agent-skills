---
name: diagram-design
description: Decide whether a diagram is worth drawing, which view answers the reader's question, and which notation to draw it in (Mermaid, PlantUML, draw.io, or hand-laid SVG). Use when asked to diagram, visualize, or map out a system, flow, state machine, or layout without a notation named; when a Mermaid diagram grows too large or tangled; or when comparing alternatives or linking several views of one system. Not for writing a notation chosen already (mermaid-diagrams, plantuml-diagrams, drawio-diagrams, svg-diagrams) or plotting a dataset.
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
for a one-shape diagram. The step is done when you can state the question and what the diagram shows that the text
beside it does not.

## 2. Generate It When You Can

When the content already lives in a maintained source, such as a partition table, a state table in code, a schema,
or a dependency manifest, generate the diagram from that source. Commit the generator beside the diagram, and say in
the document how to regenerate it. A hand-drawn copy of a maintained source drifts on the source's next change.
Hand-draw only what no source holds, and the layout a generator cannot make.

## 3. Pick the View

Match the reader's question to a view. [references/type-catalog.md](references/type-catalog.md) lists every type,
what each shows, and which notations draw it; read it when this table names no fit.

| The reader asks | View |
| -- | -- |
| In what order do the parties exchange messages? | Sequence |
| Which states exist, and what moves the system between them? | State machine |
| How long does each step take, and which deadline applies? | Timing diagram or timeline |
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
Every view shares its anchors: the same node names, colours, and positions. One giant diagram tangles the
dimensions, and unlinked separate diagrams lose the cross-links the reader came for.

## 4. Pick the Notation

Choose by where the diagram renders and who edits it. A project's existing convention wins while it can draw the
view.

| Situation | Notation | Skill |
| -- | -- | -- |
| Inline in Markdown on a renderer that shows Mermaid, within its size limits | Mermaid | `mermaid-diagrams` |
| Too large or complex for Mermaid, such as composite or concurrent states, phases, or many participants | PlantUML | `plantuml-diagrams` |
| People edit it in a graphical editor, or annotate it during review | draw.io | `drawio-diagrams` |
| A hand-made layout, a type no text notation draws, or a slide or post | SVG | `svg-diagrams` |

Check where each copy will be read:

- A Git forge may render Mermaid natively but show PlantUML only through a configured server. Commit the PlantUML
  source beside its rendered SVG, and link the SVG from the document.
- A document exported to DOCX, PDF, or slides needs every diagram as an image file, so render Mermaid there too.

Load the chosen skill before writing the diagram. When it is not installed, follow the notation's own documentation.

## 5. Keep Each Diagram Small

A diagram holds about nine nodes and twelve edges before the reader loses the thread. For a Mermaid sequence, about
eight participants or 25 messages is the point to review the split. Over the limit, split first: by phase, by
question, or into an overview and its details. Switch notation only when the split pieces still need what the
notation lacks, such as composite states, phase dividers, or grouped participants.

## 6. Make It Readable

These hold in every notation:

- One or two focal elements carry the accent; everything else stays neutral.
- Each edge type has its own line style, and a legend names it, such as "signs", "seals", and "is stored in".
- Boundaries the reader must respect, such as trust zones, custody, or an air gap, appear as drawn boundaries.
- Irreversible steps are marked, and every failure path ends in a defined state.
- Names match the text and the code beside the diagram.
- Alt text or one sentence of prose states what the diagram must show.

## 7. Plan, Draw, and Check

Before drawing, state the plan in one line: the reader's question, the view, the notation, and any split. When the
user can answer, let them redirect it; otherwise note the plan beside the result. After drawing, look at the
rendered image, not only the source. The diagram is done when the rendered image answers the question from step 1
and every rule in step 6 holds.
