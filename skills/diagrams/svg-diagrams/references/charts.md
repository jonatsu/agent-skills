# Value Charts

Four charts of a few values taken from a document, drawn by hand so they match the diagrams around them: a waterfall,
a heatmap, a polar chart, and a unit grid. Draw them with the rules in [drawing.md](drawing.md), plus the ones below.
When the values come from a data file that changes, or the chart needs more marks than the limits below, use a
plotting library or a generator committed beside the chart instead.

Work out every coordinate from the values before you write it, with a short script or by hand, and keep the values
in a comment above each group, so a reviewer can check the drawing against them. Positions and lengths drawn to
scale keep their exact value, rounded to 0.1px, and stay off the 4px grid.

## Pick the Chart

| The reader needs to see | Chart |
| -- | -- |
| How a start total becomes an end total through signed changes, such as a budget bridge | Waterfall |
| Which row and column combination stands out in a cross-table, such as failures by service and sprint | Heatmap |
| One series across categories whose circular order means something, such as load by hour of day | Polar |
| How much of one whole is done, as a count out of 100 or out of a small total | Unit grid |

When two endpoints matter but the steps between them do not, plot a bar chart instead of a waterfall. When the
categories have no circular order, plot a bar chart instead of a polar chart.

## Waterfall

- Draw vertical bars, left to right in the source's order: the start total, each change, at most one subtotal, and
  the end total. Keep to 3 to 8 bars. Merge the smallest changes into one named "Other" bar and list what it holds in
  `<desc>`, or split the walk into two charts.
- Draw the value axis from zero to the largest running total, rounded up to a round number. Never start it above
  zero: a cut axis inflates every change. When a running total goes below zero, use a plotting library.
- Give the bars one width, about 60% of an even pitch, both on the 4px grid. Draw each total and the subtotal from
  the baseline up to its value. Draw each change from the running total before it to the running total after it.
- Check the sums before you draw: the start total plus the changes before a subtotal equals that subtotal, and the
  start total plus every change equals the end total, exactly. A walk that does not add up is wrong, not
  approximate. Leave out a change of zero and say so in `<desc>`.
- Use `bar-total` for totals, `box-store` for increases, and `box` for decreases. Those fills are close, so the signed
  values and the end of each bar that meets the joining line carry the direction without colour. Mark the one
  change the chart exists to show with a `cell-accent` rectangle on its bar's own edge, drawn after the bar, and
  keep the bar's increase or decrease fill.
- Join each pair of neighbouring bars with a horizontal `edge` line at the running total they share, from one bar's
  edge to the next. Without it the bars float at odd heights.
- Print every value in `sub` class on a `mask` rectangle, so a gridline behind it never crosses the text: totals
  unsigned and increases with `+`, 8px above the bar; decreases with `−`, baseline 20px below the bar, because the
  joining line arrives on top. When a decrease ends less than 40px above the baseline, print its value 8px right of
  the bar instead, level with the bar's middle, so it stays clear of the bar names.
- Draw four to six gridlines in `grid` class at round values, with their values in `label` class right-aligned 8px
  left of the axis. The printed values carry the data, so the gridlines stay faint. Draw the baseline and the value
  axis in `axis` class. Centre each bar's name 24px below the baseline in `name` class, wrapping a name wider than
  the pitch less 8px onto a second line 18px below.
- Put a legend with a sample of each treatment the chart uses, and name the start total, the end total, and the
  accented change in `<desc>`.

## Heatmap

- Draw one cell per row and column pair, as a rectangle 40px high with 4px between cells. Make every column as wide
  as its widest text, rounded up to a multiple of 4: a value takes 7.44px per character at 12px plus 12px on each
  side, so 72px holds six characters; a column name takes 8.4px per character at 14px plus 8px on each side. Wrap a
  longer column name onto a second line 18px above the first. These are averages: widen or wrap any name the
  preview shows closer than 8px to its neighbour. Keep to 3 to 8 rows and 3 to 8 columns; split a larger
  table or use a plotting library.
- Put the row names right-aligned 12px left of the first column, and the column names centred 12px above the first
  row, in `name` class. List every row and column the source has. Name in `<desc>` any the chart leaves out.
- Fill each cell with one of five tones, `tone-1` (lowest) to `tone-5` (highest). Split the range from zero to the
  largest value, rounded up to a round number, into five equal bins. Each bin holds values from its lower bound up
  to, but not including, the next bound, and the last bin also holds its upper bound. Use one tone scale only: a
  second hue or a diverging scale reads as a second variable. For negative values, values with a meaningful
  midpoint, or a table that is all zeros, use a plotting library or a table.
- Print the value centred in every cell, in `value` class on `tone-1` to `tone-3` and `value-inverse` on `tone-4` and
  `tone-5`. The values carry the data, because neighbouring tones are too close to compare exactly.
- Mark the one cell the chart is about with a `cell-accent` rectangle 2px outside the cell on every side, in the gap
  between cells. Pick the cell the title is about, which need not be the highest.
- Show a cell with no value as a `box` rectangle holding `n/a`, never as zero.
- Put a legend of the five tones, each with its bin's range, such as `0–9` for whole numbers or `0 to <10` for
  fractions, plus `n/a` when used and the accent, and name the quantity and its unit in the legend's label.

## Polar

- Plot one series of 4 to 8 categories with values of zero or more and at least one above zero, in the source's
  order, never sorted by value. Put the first category at twelve o'clock and go clockwise, one equal angle per
  category. For negative values, plot a bar chart instead.
- Scale from zero at the centre to a round maximum at radius `R`, 160px on an 800px canvas. For category `i` of `N`
  with value `v`, the angle is `-90 + 360 * i / N` degrees, and the point is at radius `R * v / max`, so its
  distance from the centre, never an area, shows the value.
- Draw five `grid` rings at a fifth of `R` apart and a `grid` spoke from the centre to `R` for each category. Print
  the maximum in `label` class just outside the outer ring, halfway between the last spoke and the first, and state
  the ring step in the legend, such as "Rings every 20 requests a second". The printed values carry the data, so the
  rings stay faint.
- Draw each value as a `ray` line from the centre to its point, ending in a `tone-4` dot of radius 4. Give the one
  category the chart is about a `ray-accent` line and a `tone-accent` dot of radius 5. Draw no wedges, filled areas,
  or a hole in the middle: each would show the value as an area.
- For a value of zero, draw no ray and no dot, and print `0`. For a missing value, draw neither and print `n/a`.
- Label each category with its name in `name` class and its value in `sub` class on the line below, 20px apart,
  anchored at the point 20px outside the outer ring on its spoke. Within 15 degrees of twelve o'clock, centre the
  block above that point, with the value's baseline on it. Within 15 degrees of six o'clock, centre it below, with
  the name's baseline 14px under the point. Elsewhere, start the text at the point on the right half and end it there
  on the left half, with the name's baseline 4px above the point. These are starting positions: move a block or the
  maximum's label outward along its spoke until it stays 8px clear of the ring, the dots, and every other label,
  counting about 10px above a 14px baseline. Keep the text horizontal, and make the canvas large enough for every
  block plus the 40px margin and the title.
- Name the categories' order, the scale, and the highest category in `<desc>`.

## Unit Grid

- Draw one 20px square per unit, 4px apart, in rows of 10, filled in reading order: left to right, then top to
  bottom. Use 100 squares for a percentage, and one square per item for a count of 100 or fewer, with the last row
  left-aligned when it is short.
- Fill the done units with `tone-4` and draw the rest in `unit-empty`, whose outline keeps the whole visible. Give at
  most one done unit `tone-accent` and a `cell-accent` rectangle 2px outside it, for the one item the chart is about,
  and show both in the legend with what they mark. Never draw a part of a square, a bigger square,
  or a gradient: one square is one unit.
- When a percentage is not a whole number, round it to the nearest whole square and say in the count line and in
  `<desc>` that the grid is rounded.
- Print the figure beside the grid in `title` class, such as `64%` or `48 of 60`, and below it a count line in `sub`
  class, such as `64 complete, 36 remaining`.
