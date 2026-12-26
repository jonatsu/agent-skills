# Drawing

The markup and rules every hand-laid diagram uses. The classes named here live in the `<style>` block of
`assets/template.svg`, or of the project's copy of it.

## Contents

- Classes
- Paint order
- Boxes
- Boundaries
- Connectors
- Connector labels
- Grid
- Text sizing
- Legend
- Title and description

## Classes

| Class | Use |
| -- | -- |
| `paper`, `mask` | The background, and the opaque patch behind a label or a box |
| `box` | An ordinary component, step, or region |
| `box-store` | A store, a state, or a region at rest |
| `box-accent` | One of the one or two focal elements |
| `box-transient` | A device attached only during one operation, such as a signing key, and an access-matrix cell whose permission the source leaves unknown |
| `boundary` | A trust zone, custody area, network, or air gap |
| `band` | A scope that holds no traffic, such as a cloud account or project, its header line, and an access-matrix cell with no access |
| `line-visibility` | The divider between frontstage and backstage work in a service blueprint |
| `edge`, `edge-accent`, `edge-link` | A default connector, the headline path, and a call to an external system |
| `edge-dashed` | Added to an edge class for an optional, passive, return, or asynchronous connector |
| `face-base`, `face-top`, `face-left`, `face-right` | The opaque base and the three visible faces of a solid in an axonometric view, with `-accent` versions of the faces for the focal part |
| `outline`, `outline-accent`, `edge-inner` | A solid's silhouette, the focal part's silhouette, and a decorative inner line, such as a solid's top-front edge or a rack shelf |
| `flat`, `trace`, `leader` | A mark with no thickness on a plate or face, a dashed alignment line, and a label's leader |
| `title`, `name`, `sub`, `label` | The diagram title, a box name, a technical sublabel in monospace, and a connector label |
| `value`, `value-inverse` | A value printed on a light `tone-1` to `tone-3` cell, and on a dark `tone-4` or `tone-5` cell |
| `axis`, `bar-total` | A chart's baseline and value axis, and a waterfall's start, subtotal, and end bars |
| `grid` | A chart's gridlines, polar rings, and spokes, kept faint because printed values carry the data |
| `tone-1` to `tone-5`, `tone-accent` | Five fills from light to dark for heatmap cells, done unit-grid squares, and polar dots, and the focal square or dot |
| `unit-empty` | A unit-grid square not yet done |
| `cell-accent` | The outline around a chart's focal cell, bar, or square |
| `ray`, `ray-accent` | A polar chart's value line and the focal category's line |

Add a class to the template's `<style>` block before inventing a colour inline, so a restyle reaches it. When a
reference names a class the project's template lacks, copy its rule from this skill's
[template](../assets/template.svg) into the project's template first, in the project's palette; an SVG fills a shape
whose class has no rule in solid black. Meaningful lines keep 3:1 contrast against what they cross. The face shades
and `edge-inner` are decorative depth cues, because the outline and the labels carry the meaning.

## Paint Order

SVG paints in document order, so write the groups in this order: background, title, boundaries, connectors with
their labels, boxes, legend. Connectors then sit behind boxes, and a box hides any connector stub under its edge.

## Boxes

Draw each box as a `mask` rectangle, the styled rectangle on top of it at `rx="6"`, the name, and an optional
sublabel:

```svg
<rect class="mask" x="80" y="216" width="160" height="64" rx="6"/>
<rect class="box" x="80" y="216" width="160" height="64" rx="6"/>
<text class="name" x="160" y="242" text-anchor="middle">Update client</text>
<text class="sub" x="160" y="262" text-anchor="middle">rauc.service</text>
```

Give boxes of one kind the same height, and line up peers on a shared row or column. Use one shape per kind, so
the reader learns the code once.

## Boundaries

Draw a boundary as a `boundary` rectangle at least 24px outside the boxes it holds, with its name in `label` class
inside its top-left corner. Draw it before the connectors, so a connector that crosses it stays visible. A boundary
that matters for security, such as an air gap or an offline signing zone, gets a name that says so, such as
"Offline signing zone".

## Connectors

Route every connector in right angles. A straight `<path>` with only `H` or only `V` fits when both ends share a row
or a column. Otherwise bend with quarter-curves of radius 8, written with `Q`. For a connector that leaves
rightwards from `(x1, y1)`, turns at the column `xm`, and arrives rightwards at `(x2, y2)` below it:

```svg
<path class="edge" d="M x1 y1 H xm-8 Q xm y1 xm y1+8 V y2-8 Q xm y2 xm+8 y2 H x2" marker-end="url(#arrow)"/>
```

Compute the numbers before writing them; SVG takes no arithmetic. When `y2` is above `y1`, swap the signs of the
vertical offsets: `xm y1-8`, then `V y2+8`. The two bends need 16px of vertical travel and 8px of horizontal run on
each side of `xm`; when the ends are closer than that, line them up on one row instead, or move a box. The template's
markers put the arrow's tip exactly at the path's end, so end each connector on the box edge.

Every connector keeps these rules:

1. **Right angles only.** A diagonal connector is a defect. Leave and enter each box perpendicular to its edge, at
   least 8px from a corner.
2. **Label gap.** A label sits at least 8px beside its line on a `mask`, never on the line itself.
3. **No overlap.** Two connectors never share a stroke. Keep parallel runs at least 12px apart along their whole
   length. Where two must cross, let them cross once at a right angle.
4. **Separate attach points.** When N connectors use one box edge of length L, put connector k at `L * k / (N + 1)`
   along it, at least 12px apart.
5. **No transit behind a box.** Route around a box that is neither end of the connector. When no route exists, dash
   the connector and put its label at the visible end.
6. **Label clear of later boxes.** A label's mask never overlaps a box painted after it, because the box would cut
   the label in half. Put the label on a segment that runs through open space.

Use the markers the template defines: `url(#arrow)` with `edge`, `url(#arrow-accent)` with `edge-accent`, and
`url(#arrow-link)` with `edge-link`.

## Connector Labels

Keep a label to 14 characters or fewer, in sentence case, centred on its segment. For a horizontal segment at `y`,
put a 16px-tall mask 24px above it, so its bottom edge sits 8px clear of the line, and the text baseline 12px above
it. Make the mask as wide as the text plus 4px on each side: at the template's 12px label size, about 7.5px per
character, so 68px for "Verifies" and 116px for 14 characters.

```svg
<rect class="mask" x="MID-34" y="Y-24" width="68" height="16" rx="2"/>
<text class="label" x="MID" y="Y-12" text-anchor="middle">Verifies</text>
```

Beside a vertical segment, put the label to one side with the same gap. Never rotate a label or set
`writing-mode`.

## Grid

Put every box origin, width, height, gap, and padding on a 4px grid, so peers line up without measuring. Text
baselines, label masks, and the offsets inside a bend follow the rules for those parts instead, and a position or
length drawn to scale from data, such as a region in a storage map, keeps its exact value.

## Text Sizing

The reader's system chooses the font from the stack in the template, so a label can come out wider than on your
screen. Budget 0.6em per character for sans text and 0.62em for monospace: a 14px name of 16 characters needs
about 136px, plus 12px of padding on each side, so a 160px box. Size type by role: 20px for the title, 14px for box
names, and 12px for sublabels, connector labels, and the legend. These sizes are in the SVG's own units. A page
shows the SVG as an image, so it scales the whole drawing with its width, and the reader's font settings never reach
the text; `em` or `rem` would scale the same way and change nothing. A size holds only where the page shows the
canvas at full width: when the page column is narrower, the text shrinks with everything else, so draw the canvas at
the column's width or raise the sizes. Set stacked lines of text at least 1.3 times the font size apart, such as a
14px name and a 12px sublabel 20px apart, and keep at least 8px between any text and a line, a box edge, or other
text.

## Legend

Explain meaningful differences in connectors, fills, and boundaries with labels or a legend. Skip the legend when labels
or standard notation explain each distinction at viewing size. Pair meaningful colours with a label, line style, or
shape. Put the legend below the drawing, under a hairline `rule`, with a sample and short label for each unexplained
kind. Reserve 60px of canvas for the legend.

## Title and Description

`<title>` holds the subject's short name, 60 characters or fewer. `<desc>` holds one sentence about the content a
reader needs without the image, such as "The boot chain from ROM to root file system, with the key that verifies
each stage". Describe what the diagram says, never its shapes. Give the two elements IDs named after the file, such
as `boot-chain-title` and `boot-chain-desc`, so two diagrams inlined in one page never share an ID.
