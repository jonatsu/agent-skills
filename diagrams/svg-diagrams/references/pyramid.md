# Pyramids and Funnels

A pyramid ranks layers from a broad base to a narrow apex: a hierarchy of needs, a test pyramid, or what rests on
what. A funnel shows one group shrinking through ordered stages, such as devices that download, install, and confirm
an update. Draw both with the rules in [drawing.md](drawing.md), plus the ones below. When the reader needs exact
counts to compare, or the stages do not narrow one group, plot a bar chart instead.

## Pick the Orientation

- Point a pyramid up: the base is the broadest or most basic layer, and the apex is the rarest or most valuable.
- Point a funnel down: the top is the whole group, and the bottom is what is left after the last stage.
- Draw one orientation per diagram, with four to six layers. Merge or split a figure that needs more.

## Layers

- Draw each layer as a `box` trapezoid, a `<polygon>` with four points, centred on one vertical axis. Give every
  layer the same height: 56px for a name alone, 72px for a name and a sublabel. Leave no gap between layers, so each
  layer's outline marks the edge it shares with the next.
- In a pyramid, shrink the width by the same step from base to apex, so the sides are straight lines. Start the base
  at 480px and end the apex at no less than 96px.
- In a funnel with counts, make each layer's top edge proportional to its count, and its bottom edge equal to the
  next layer's top edge. The last layer keeps parallel sides. Widths that fake an even drop misstate the data, so
  never round them toward a straight side.
- Centre the `name` in each layer and a `sub` line 20px below it, such as a count or an example. When a layer is
  too narrow for its text by the width budget in [drawing.md](drawing.md), put the text right of the layer instead,
  joined to it by a short horizontal `leader`.
- Give the one layer the figure is about the `box-accent` class: the apex of a pyramid, or the stage that loses the
  most of the group in a funnel. Keep every other layer neutral.

## Side Annotations

- In a funnel, write each stage's drop beside the boundary where it happens, right of the widest layer, in `sub`
  class: the percentage of the previous stage lost and the count, such as `−38% (1,240)`. Line the annotations up in
  one column. Work every percentage out from the counts, and check that the drops add up to the total loss.
- When the direction is not obvious, add one vertical `edge` arrow left of the layers with a `label`, such as
  "Rarer" pointing up a pyramid. Put nothing else in that margin.
- Name the accented layer and, for a funnel, the first and last counts in `<desc>`.
