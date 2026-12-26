# Pyramids and Funnels

A pyramid ranks layers from a broad base to a narrow apex: a hierarchy of needs, a test pyramid, or what rests on
what. A funnel shows one group shrinking through ordered stages, such as devices that download, install, and confirm
an update. Draw both with the rules in [drawing.md](drawing.md), plus the ones below. When the reader needs exact
counts to compare, or the stages do not narrow one group, plot a bar chart instead.

## Pick the Orientation

- Point a pyramid up: the base is the broadest or most basic layer, and the apex is the rarest or most valuable.
- Point a funnel down: the top is the whole group, and the bottom is what is left after the last stage.
- Draw one orientation per diagram, with up to six layers. Use fewer when the source has fewer stages, and merge or
  split a figure that needs more.

## Layers

- Draw each layer as a `box` trapezoid, a `<polygon>` with four points, centred on one vertical axis. Give every
  layer the same height: 56px for a name alone, 72px for a name and a sublabel. Leave no gap between layers, so each
  layer's outline marks the edge it shares with the next.
- In a pyramid, narrow every edge by the same step from the base's bottom edge to the apex's top edge, so the sides
  are straight lines. Start the base at 480px, keep the apex's top edge at 96px or wider, and keep the step a
  multiple of 4px: six layers take a 64px step.
- In a funnel with counts, make each layer's bottom edge proportional to its stage's count, and its top edge equal to
  the bottom edge of the layer above. The first layer is a rectangle at the first count. Each layer's taper then
  shows what that stage lost, and its bottom edge shows what is left. Widths that fake an even drop misstate the
  data, so never round them toward a straight side.
- End a funnel at the first stage whose count is zero, and name that stage and any after it beside the last layer.
- When a funnel's source gives no counts, narrow it by an even step like a pyramid, leave out the drop annotations,
  and say in `<desc>` that the widths show order only.
- Centre the `name` in each layer and a `sub` line 20px below it, such as a count or an example. Measure the room
  for each text line where the layer is narrowest beside it, at the line's bottom in a funnel and its top in a
  pyramid, less 8px on each side. When a line does not fit by the width budget in [drawing.md](drawing.md), put the
  layer's text right of the layer instead, joined to it by a short horizontal `leader`.
- Give the one layer the figure is about the `box-accent` class: the apex of a pyramid, or the stage that loses the
  most of the group in a funnel. Keep every other layer neutral.

## Side Annotations

- In a funnel, write each stage's drop right of the widest layer, level with that stage's layer, in `sub` class:
  the percentage of the previous stage's count lost and the count, such as `−38% (1,340)`. Line the annotations up in
  one column. Work every percentage out from the counts, and show one only when the previous count is above zero.
  Check that the dropped counts add up to the first count less the last. The percentages never add up, because
  each one has its own base.
- When the direction is not obvious, add one vertical `edge` arrow left of the layers with a `label`, such as
  "Rarer" pointing up a pyramid. Put nothing else in that margin.
- Name the accented layer and, for a funnel, the first and last counts in `<desc>`.
