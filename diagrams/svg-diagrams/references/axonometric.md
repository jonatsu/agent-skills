# Axonometric Views

An axonometric view draws physical things from above at an angle, so the reader sees their footprints and heights
together. Two views use it:

- An **exploded view** pulls the parts of one object apart along one axis and labels each part: a device teardown,
  an enclosure and its boards, or an assembly order.
- An **axonometric plan** shows one floor or one site with what stands on it: a lab with its benches and racks, a
  server room, or a site with its buildings.

Draw both with the rules in [drawing.md](drawing.md), plus the ones below. Use a [layer stack](layer-stack.md)
instead when nothing in the figure has a footprint or a thickness, and an [architecture view](architecture.md) when
the reader needs the connections between parts: an axonometric view has no arrows.

## Projection

Every point goes through one 2:1 dimetric projection: `iso(x, y, z) = (ox + x - y, oy + (x + y) / 2 - z)`. Model
`x` runs right and down on screen, `y` left and down, and `z` up, and model units that are multiples of 4 land on
whole pixels. Placing a projected coordinate by hand gets the arcs and the shading wrong, so compute every one with
`scripts/axonometry.py`:

- Write a generator, a short Python script that imports `Projection`, `Rect`, `prism`, and `flat` from
  `axonometry.py`, describes each part in model units, and writes the SVG. Copy
  `<skill-dir>/scripts/axonometry.py` into the diagram folder beside the generator, so the project reruns it
  without this skill installed, and commit both beside the diagram. Say in the document how to rerun the
  generator, as for any generated diagram.
- For a one-off, run the helper's `prism` command, shown below, and paste its `<g>` into the file. `--help` lists
  the `point` and `flat` commands.

```bash
python3 "<skill-dir>/scripts/axonometry.py" prism --origin OX OY --rect X0 Y0 X1 Y1 --z Z0 Z1 [--radius R] [--focal]
```

A footprint is a rounded rectangle: radius 0 for a box, a slab, or a wall, a small radius for a product's corners,
and half the side for a cylinder. `prism` prints the solid with its top, lit left, and shaded right faces in the
template's `face-*` classes, so a part never shows the parts behind it and never reads as an outline that flips in
depth. Its `data-anchor` is the part's right extreme at mid-height, where a label's leader starts.

Keep every face shaded with those classes, every part opaque, and every label horizontal. Add no shadow, gradient,
or transparency.

## Exploded View

- **Parts.** Draw two to five parts, listed bottom to top. Each is one prism, with at most two levels of detail
  drawn on its top face as `flat` marks or small prisms, such as a connector or a chip.
- **Axis.** Explode straight up. The bottom part stays at `z = 0`, and nothing rotates or slides sideways.
- **Levels.** Parts that sit side by side in the assembled object, such as a board and a battery inside one
  housing, share a level and lift together.
- **Gap.** Use one gap between every pair of levels: the larger of half the top face's height on screen, which is
  `(w + d) / 4` for the largest footprint, and three times the thickest part's height, rounded up to a multiple
  of 4. A housing or a box does not count as the thickest part. When a leader would cross a part, or two labels sit
  closer than 36px, raise the gap in steps of 4; never shrink it to fit the canvas.
- **Paint order.** Paint the bottom level first. Within a level, paint part A before part B when A lies entirely
  behind B (`A.x1 <= B.x0` or `A.y1 <= B.y0`) and their outlines overlap on screen; sorting by `x + y` alone can
  paint a rear part over a front one. Split a container, such as a housing, in two: its back half before the parts
  inside it, and its front walls after them.
- **Trace lines.** Draw two `trace` lines straight up from the bottom part's left and right extremes to the top
  part's underside, before every part, so the reader sees the parts line up.
- **Labels.** Put one label per part in one column right of the object: the name in `name` class, one or two
  words, above a sublabel in `sub` class, such as a part number or a material. Run a straight horizontal `leader`
  from a 2px dot at the part's `data-anchor` to 12px short of the column. Leaders never bend, cross a part, or
  cross each other. When two parts on one level put their anchors within 36px of the same height, which the gap
  cannot fix, start one leader higher or lower on its part's right face, or move one part in plan. Use no numbered
  callouts and no legend.
- **Focal part.** Give at most one part `--focal`. Never fade the others.

## Axonometric Plan

- **Plate.** Draw one floor slab, 6 units thick, or one site, 8 units thick. Everything stands on it and stays
  inside its edge.
- **Scale.** Pick one scale from the source's units to model units, such as 40 units per metre, and size every
  element from the source at that scale.
- **Walls.** Draw the two back walls, along the smallest `x` and the smallest `y`, 6 units thick and lower than the
  lowest item that stands against them. Draw the two near walls, along the largest `x` and the largest `y`, as
  `flat` marks on the plate, because any height there hides what stands behind them. A door is a gap in a wall.
  Where two walls meet, run one through the junction and stop the other at its face.
- **Furniture and equipment.** Draw benches, racks, cabinets, and buildings as prisms on the plate, with heights to
  scale with each other. Two footprints never overlap. Draw a tall rack with a shelf line every 14 units across its
  lit face, which lies at `y = y1`: an `edge-inner` path between the projected points `(x0, y1, z)` and
  `(x1, y1, z)`, from the helper's `point` command. Run rack rows along `x`, so the reader sees the lit faces and
  the aisles.
- **Flat marks.** Draw floor zones, paths, and roads as `flat` marks on the plate, with no thickness.
- **Paint order.** Paint the plate, then the flat marks, then every prism back to front by the rule for one level
  of an exploded view. Sorting by `x + y` alone paints a long wall over what stands in front of it.
- **Tags.** Name each room or building with a horizontal tag: the name in `name` class above a sublabel in `sub`
  class, on a `mask` rectangle with a `rule` outline. Put a room's tag on open floor inside the room and a
  building's on its roof, paint every tag after every prism, and never let two tags overlap. Use no leaders and no
  numbered key.
- **Focal element.** Give one room a `flat` mark in the `face-top-accent` class on its floor, or one building
  `--focal`, and leave everything inside a focal room neutral.

## Check the Model

Before drawing, list every part or element with its footprint, height, and level, and confirm them against the
source, such as a drawing, a bill of materials, or a floor plan. Write the `<desc>` as the parts in order, such as
"Bottom to top: the enclosure, the main board with the modem beside it, and the display", or as the rooms and
what each holds, so a reader without the image gets the same figure.
