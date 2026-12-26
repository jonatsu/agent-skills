# Process Diagrams

Use steps for a short ordered method, a procedure chart for people handling paperwork, and a service blueprint for
visible and hidden service work. Use a story map to show which user outcomes ship together. Draw each as a standalone
SVG with the rules in [drawing.md](drawing.md), plus the ones below.

## Contents

- [Steps](#steps)
- [Procedure chart](#procedure-chart)
- [Service blueprint](#service-blueprint)
- [Story map](#story-map)

## Steps

Draw three to seven stages on one horizontal rail. Read from left to right with equal spacing. Split a longer method
at a phase boundary. Use a branching view when the reader must choose a route.

- Leave at least 40px at each end of the canvas. Use equal stage widths between 160px and 224px. Round the width
  down to a multiple of 8px and centre the run at the nearest 4px grid point. Widen the canvas or split the method
  when the run falls below 160px per stage.
- Draw abutting 48px-high rail segments with square corners. Alternate `box` and `box-store`. Draw a circle of radius
  36px at each segment's centre. Paint a `mask` circle first, then a `box` circle at the same coordinates.
- Number the stages `01`, `02`, and so on. Centre each number in `name` class inside its circle, with its baseline
  about 5px below the centre.
- When every stage has a useful icon, draw each within a centred 24px square using `outline`. Mark the icon group
  `aria-hidden="true"`. Move each number above the rail, with its baseline 60px above the rail's top. Draw a `band`
  guide on the centreline from 48px to 20px above the rail's top. Use one icon style for the whole run.
- Centre each `name` title 96px below the rail's top. Put up to two `label` description lines 120px and 140px below
  that top edge. Keep 12px of clear space at each side of the stage's text. Shorten descriptions before reducing type.
- Give `box-accent` to the circle of the one stage the reader should notice. Name that stage in `<desc>` along with
  the stage order. Keep the rail free of arrows, return paths, and elapsed-time marks. Its position shows order.

## Procedure chart

Chart an administrative procedure when the reader needs to follow the people and each document. First write the rows
in order, recording each action, its role, the document it affects, and which office holds it.

- Number rows from the top in a 40px gutter with `sub` text. Start with an 80px row pitch. Put each activity's mark on
  its row centreline. Raise the pitch in 4px steps until every handoff label's mask sits 8px clear of the text on
  both rows it runs between.
- Draw one Personnel column on the left and one column per office to its right. Use `name` for the headers and
  vertical `band` rules between columns. Start with 192px per column and 24px gutters. Widen columns to fit their
  tracks and text. Keep a second person's actions in Personnel and print their role on that row.
- Give each document a fixed horizontal offset in each office it visits. Within a column, reserve a separate track
  for each document. Start a track 24px inside its allotted space. Put the `name` action 20px right of the mark's
  centre, with its baseline about 5px below centre. Use present tense for personnel actions and past tense for
  document actions. Print the personnel role or document ID on a `sub` line 20px below the action baseline.
- Draw document symbols in 20px squares and personnel symbols in 24px squares. Paint closed marks with `box` and open
  marks with `edge`. Follow each document's marks in row order. Where two that follow each other sit in the same
  office, join them with a plain vertical `edge` line, stopped at the marks and free of arrowheads, because the row
  numbers give the direction. Where they sit in different offices, the transfer arrow joins them. A document that
  leaves an office and returns gets no line across its absence.
- On a transfer row, give the sending role and the departing document a move mark. Run an orthogonal `edge` path from
  that document mark to its next mark in the receiving office. Run its horizontal segment midway between the sending
  row's `sub` line and the next row's action text.
  End it with `url(#arrow)`. Label it above the segment on a `mask` with the document ID, origin, and destination,
  such as `F1 IN → RV`. Use short office IDs in the headers, so each connector label fits the width budget in
  [drawing.md](drawing.md).
- Give each document a stable ID. Below the rows, use `name` for the document key heading and `label` for its entries.
  List each document's ID, title, copy count, origin, and final disposition. Match the disposition to the final mark.
  When the source gives processing times, print them in `sub` beside the document IDs and total them above the grid.
  Put any supplied transfer distance with the move. Keep the procedure ID near the title when the source supplies it.
- Identify the one activity the chart is about with `box-accent` for a closed mark or `edge-accent` for an open mark.
  Show a wait with a delay mark and its known duration. Keep the row pitch independent of the duration.
- Below the document key, draw and name every symbol used, using the same geometry and a `label` for its name.
  Wrap the legend to another line when it exceeds the chart width. Reserve diamonds for inspections. Put branching
  decisions in a separate flowchart.
- Keep each chart to 12 rows, four offices, three documents, 24 activity marks, and six handoffs. Split at a phase
  boundary when it exceeds a limit. Name where each continuing document next enters the procedure.

### Symbols

Use operation, move, and inspection in Personnel. Use the full set below on document tracks.

| Symbol | Shape and meaning |
| -- | -- |
| Origination | Square. Start the document track where the document is created. |
| Operation | Circle. Show work on the document or an action by a person. |
| Move | Downward block arrow with a shaft and a triangular head. Show a transfer. |
| Delay | D shape with a straight left edge and a rounded right edge. Show idle time. |
| File | Downward-pointing triangle. Show filing in an organized record system. |
| Inspection | Diamond. Show a check or verification. |
| Information take-off | Right-pointing chevron. Show information copied to another document. |
| Destroy | X. End the document track here. |
| Gap | Bow tie: horizontal strokes along the top and bottom of its square, joined by two crossing diagonals. The track meets the top and bottom strokes at their centres. Show that the chart omits intervening activity. |
| Cross-over | Small hop in a line. Show two paths crossing without joining. |
| Item change | Two short horizontal bars across the track. Show a change in what the document represents. |

For a take-off, print the receiving document's ID and draw an orthogonal `edge` arrow to its mark on the same or
following row. At a cross-over, use an `edge` curve and a small `mask` under its hop so the paths stay distinct.
Keep the crossing free of a junction dot.

## Service blueprint

Draw a service across four to six stages. Put what the customer does or can see above the line of visibility.
Put hidden service work below it.

- Set equal stage columns from left to right in service order. Start at 160px per column with 16px gutters. Fit
  each action to its cell by the width budget in [drawing.md](drawing.md): a 160px cell holds about 16 characters of
  `name` text. Shorten an action to the words that name it, or widen every stage column equally, and check the text
  at the size the page displays it.
  Reserve at least 168px before the first column for horizontal row labels. Right-align those `label` texts
  12px before the grid. Widen the gutter when a row label needs more space.
- Centre each stage's `name` in a 48px header. Leave 16px below the header before the first row. Align every cell's
  left edge and width to its stage header. Use a square-cornered `band` rectangle for each header.
- Stack the rows in the order below. Use 64px for each required row and 48px for each optional row. Raise an
  optional row to 64px if it needs two lines. Use `rx="6"` for filled cells.

| Row | Class | Content |
| -- | -- | -- |
| Physical evidence, optional | `box` | What the customer sees or receives, such as a receipt. |
| Customer actions, required | `box` | What the customer does. |
| Frontstage actions, required | `box` | Work the customer sees the staff or product do. |
| Backstage actions, required | `box-store` | Service work the customer cannot see. |
| Support processes, optional | `box-store` | Work that enables the service behind the scenes. |

- Leave 8px between adjacent rows. Draw the line of interaction between customer and frontstage, and the line of
  internal interaction between backstage and support when support is present. Use `band` for both thin dividers.
- Leave 40px between the frontstage and backstage rows. Draw the line of visibility as a `line-visibility` line 12px
  above the backstage cells, spanning the grid from the left edge of the first column to the right edge of the last.
  Put the `label` "Line of visibility" above its right end, right-aligned to the grid, with its baseline 8px above
  the line. That leaves about 10px between the label and the frontstage cells.
- Give every required row one cell per stage. Write "Not applicable" where a required action is absent. Leave
  an unused optional cell empty and keep its place in the grid. Omit an optional row if all its cells are empty.
- Centre one `name` action per cell. For a second line about a system or wait, use `sub` 20px below the action.
  Keep wait times in cells. Keep the grid free of arrows and sentiment curves.
- When one failure, wait, or handoff explains the figure, give that cell `box-accent` and keep the others neutral.
  Name the focal fact in `<desc>`. Explain any otherwise unexplained treatment in the legend.

## Story map

Draw one person's path through a product. Read across for the order they do things and down for the order
their stories ship. Keep the first release's scope visible across the whole map.

- Draw up to five activity columns in narrative order. Start at 200px per column with 24px gutters and a 104px
  left gutter for release names. Widen the left gutter for longer names. Give each activity a 48px-high
  `box-store` header with a centred `name`.
- Under each header, draw one or two steps in the smallest end-to-end path. Use 40px-high `box` cards with
  centred `name` text, 8px apart. Reserve both slots in every column so the release bands start at the same height.
- Leave 24px below the reserved step slots. Draw up to three full-width release bands with `band` top rules and
  horizontal `label` names in the left gutter. Start with "First release", "Next", and "Later" where those names fit
  the source. Use scope names and keep calendar dates out of the release labels.
- Put each story under the activity it supports. Use 64px-high `box` cards with 8px vertical gaps and 12px top
  padding inside each band. Centre the user-visible outcome in `name` class. Put a supplied ticket or estimate on
  an optional `sub` line 20px below it. Size the band to its tallest column and leave empty slots in place.
- When any band has an empty activity slot, draw one vertical `trace` separator at the centre of each column
  gutter. Run the separators from 8px below the activity headers to the bottom of the last band. Paint them
  before the step and story cards.
- Reserve 32px below the tallest stack of story cards in the first release. Draw the release cut as an
  `edge-accent` line across the full grid at the bottom of that space, with no marker. The cut is the boundary
  between the first release and the next band, so that band draws no top rule of its own. Place the `label`
  "Release cut" on a `mask` above the line's right end, 8px clear of the stroke.
- When the source identifies a single riskiest story, give it `box-accent edge-dashed` and add a `sub` line
  reading "Risk". Increase that card and the band's height by 20px if the other text already occupies two lines.
  Keep the remaining cards neutral. Name the first release's scope in `<desc>`.
- Keep to 12 stories overall and four per band. Split by activity when a map exceeds those limits, and carry
  the release cut into every detail map. When one activity holds more than four stories in one release, show three
  and a count card such as "+3 more stories" in the fourth slot, in the same release. Keep the map free of status
  columns and sentiment curves.
