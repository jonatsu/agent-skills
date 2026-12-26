---
name: svg-diagrams
description: Draw, edit, or check diagrams laid out by hand as standalone SVG source files that documents link, for views no text notation lays out well, such as a storage map drawn to scale or a small waterfall, heatmap, polar, or unit grid chart of values from a document. Use when the request or the project has chosen hand-drawn SVG, or to edit an .svg diagram written by hand. Not for choosing the view or notation (diagram-design), SVG exported from Mermaid, PlantUML, or draw.io (edit their source with mermaid-diagrams, plantuml-diagrams, or drawio-diagrams), or charts a plotting library draws from a data file.
license: MIT
compatibility: Python 3.10 or later for scripts/check-svg.py and scripts/axonometry.py; the check's preview needs Firefox or a Chromium-family browser that runs headless.
metadata:
  author: Joonas Onatsu
---

# SVG Diagrams

Draw a diagram as a standalone `.svg` file laid out by hand, for a view no text notation lays out well, such as a
storage map drawn to scale or a figure that needs precise placement. The `.svg` is both the source you edit and the
image the document links, so keep it as readable markup that diffs cleanly. Choosing the view and the notation is
`diagram-design`'s job; load it first when that choice is still open.

## 1. Set Up the File

- Before editing an SVG, look beside it and in the referring document for its editable source or generation command.
  Look for `data-mermaid-version`, PlantUML `plantuml-src` or `SRC` metadata, or embedded draw.io `mxfile` data. For an
  export, load the matching source skill (`mermaid-diagrams`, `plantuml-diagrams`, or `drawio-diagrams`). Edit the
  source and export again. For an editable draw.io SVG, extract or open its embedded diagram. If you cannot identify the
  exporter or recover the source, ask for the source before editing.

- Keep each diagram as `<name>.svg` in the folder the user names, or else the one the project keeps diagrams in, one
  diagram per file. When the project has none yet, ask the user where diagrams go, suggesting one such as
  `docs/diagrams/`, and offer to record the answer in the project's instructions, such as its `AGENTS.md`, so every
  later diagram goes there too. When nobody can answer, as in an unattended run, use the folder you would have
  suggested and say in your report that it needs the user's confirmation. Link the diagram from the document as an
  image by its path relative to the document, with alt text that states what the diagram must show, as in the
  example after this list.

- Start from the project's own `template.svg` when its diagram folder has one; otherwise copy
  [assets/template.svg](assets/template.svg) there. The template's `<style>` block holds every colour and font as a
  class, so a project restyles its diagrams by editing its copy, never the installed skill.

- To repair an existing diagram, edit that file and keep its `<style>` block and class names. A repair that needs a
  new layout starts from the project's template, never from this skill's copy when the project has its own.

- Keep the file self-contained: no script, event attribute, `foreignObject`, web font, or reference to a file or URL
  outside it. Renderers show a linked SVG as an image, which loads nothing external and runs no script, and an SVG
  carrying either is a security risk in a repository.

- Write one element per line, indented by group, with a comment naming each group, so a diff shows which part
  changed.

```markdown
![The SD card's partitions in offset order](diagrams/sd-layout.svg)
```

## 2. Plan the Layout

Read the reference for the view before drawing:

| View | Reference |
| -- | -- |
| Boxes, connectors, labels, legends, and text sizing, in every view | [references/drawing.md](references/drawing.md) |
| A disk, flash, or memory divided into regions, drawn to scale | [references/storage-map.md](references/storage-map.md) |
| Layers stacked in one order, each with what it carries, such as a chain of trust | [references/layer-stack.md](references/layer-stack.md) |
| Components and the links between them, or where each one runs: hosts, zones, replicas, versions | [references/architecture.md](references/architecture.md) |
| Physical parts pulled apart, or a floor or site seen from above at an angle | [references/axonometric.md](references/axonometric.md) |
| Steps, procedure charts, service blueprints, and story maps | [references/process.md](references/process.md) |
| Ranked layers from a base to an apex, or one group shrinking through stages | [references/pyramid.md](references/pyramid.md) |
| Which role may do what with each component | [references/access-matrix.md](references/access-matrix.md) |
| A waterfall, heatmap, polar, or unit grid chart of a few values from a document | [references/charts.md](references/charts.md) |

- Pick the canvas: about 800px wide for a diagram in the body of a Markdown page, `1280×720` for a full-width page,
  or the content's bounds rounded up to a multiple of 4 plus a 40px margin on every side. Give `viewBox`, `width`,
  and `height` the same size.
- When the layout comes from a maintained source, such as a partition table, write a small generator that emits the
  SVG, commit it beside the diagram, and say in the document how to rerun it.
- Treat about nine boxes and twelve connectors as the point to split into an overview and its details.

## 3. Draw

These rules hold in every diagram:

- Put every box origin, width, height, and gap on a 4px grid. A length drawn to scale from data, such as a region in
  a storage map, keeps its exact proportion instead.
- Size each box for its longest label at 0.6em per character for sans text and 0.62em for monospace, plus 12px on
  each side. The reader's system picks the font, so the budget leaves room for a wider one.
- Keep all text at 12px or more at the size the page shows the image: 20px for the title, 14px for box names, and
  12px for sublabels, connector labels, and the legend. A page column narrower than the canvas scales everything
  down, so draw at the column's width, about 800px for a Markdown page on a Git forge, or raise the sizes.
- Write labels in sentence case, not capitals. Leave at least 8px between any text and a line, a box edge, or other
  text, and set stacked lines at least 1.3 times the font size apart.
- Keep text at 4.5:1 contrast against what it sits on, and meaningful lines and box edges at 3:1. The template's
  colours pass both.
- Tell kinds apart by more than colour: give each kind of connector its own line style, and focal elements a heavier
  border.
- Draw connectors before boxes, so lines sit behind them. Route each connector in right angles with rounded elbows,
  and put its label on a paper-coloured mask beside the line.
- Give one or two focal elements the accent class, and keep the rest neutral.
- Use direct labels or a legend to explain meaningful differences in connectors, fills, and boundaries. Skip the legend
  when labels or standard notation explain each distinction at viewing size.
- Make `<title>` the first child of `<svg>` and `<desc>` one sentence about the content, and give the root
  `role="img"` with `aria-labelledby` naming both.

## 4. Check and Look

Check the files from the project root with `python3 "<skill-dir>/scripts/check-svg.py" check <diagram-folder-or-files>`,
where `<skill-dir>` is this skill's folder. It exits 1 and names each problem: markup that does not parse, a missing
size or `viewBox`, a broken accessible-figure contract, a duplicate ID, or anything that breaks self-containment.

Then render the checked SVG as an image, the way a document shows it, into `<scratch-folder>`, the task's temporary
folder that the project agreed, never beside the diagram:
`python3 "<skill-dir>/scripts/check-svg.py" preview <file.svg> "<scratch-folder>/preview.png"`. Open the PNG and look
for each of these: text under 12px, crowded, or touching a line or other text; a label away from its connector; a
connector that crosses a box it does not attach to or ends in empty space; connectors stacked on each other; uneven
gaps between peers; and content cut at the edge. Fix by restructuring before nudging coordinates, then preview again.
When the published page shows the image narrower than its width, open the page and check the same things there. When
no browser is available, report the diagram as checked but not visually reviewed.

A diagram is done when the check passes, every text reads easily at the size the page shows it, the preview shows
none of those defects, and the document links it with alt text.
