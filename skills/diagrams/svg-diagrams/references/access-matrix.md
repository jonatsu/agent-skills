# Access Matrix

An access matrix shows who can do what: each row is a component, each column is a role or group, and each cell says
what that role may do with that component. Draw it with the rules in [drawing.md](drawing.md), plus the ones below.
When the question is which component talks to which, draw an [architecture view](architecture.md) instead, and when
it is how access is granted, draw a sequence or a process.

## Grid

- Put one component per row, in the source's order, and one role per column, left to right. Keep to six roles and 14
  components, and split a larger matrix by domain, such as people and service accounts, or storage and compute.
- Size every column by the width budget in [drawing.md](drawing.md), plus 12px on each side. The component column
  fits its longest name, plus the aside and 8px between them where a row has one. Give every role column one width,
  at least 144px, that fits the widest role name, group ID, or cell line. Break a long role name onto two lines
  rather than shrinking its text. Leave 8px between columns.
- Draw the header row 56px tall, or 76px when a role name takes two lines: one `box-store` cell per role, with the
  role in `name` and an optional group ID or account name in `sub` 20px below it, and an empty corner cell over the
  component column.
- Draw each data row 40px tall, or 60px when a cell in it takes two lines, with 8px between rows. Put the component
  in a `box` cell with its `name` 12px from the left edge, and an optional short aside, such as an API or a
  protocol, in `sub` right-aligned 12px from the right edge. Centre one-line text on the row, and in a two-line cell
  put the first baseline 24px below the cell's top and the second 20px below it.
- Draw no connectors. A matrix carries everything in its cells.

## Cells

In a matrix, the classes below mark permission levels, whatever job [drawing.md](drawing.md) gives them elsewhere.

- Sort every permission into one of four levels, and give each its own cell style and text class:

| Level | Cell | Text |
| -- | -- | -- |
| Full control, such as admin or owner | `box-store` | `name` |
| Read and write | `box` | `name` |
| Read only, sign in only, or one limited action, such as submitting requests | `box` | `sub` |
| No access | `band` outline, no fill | `label`, reading "No access" |

- Write the source's own word for the permission in each cell, such as `Admin`, `R/W`, `SELECT`, or `Login`, centred.
  For a limited action, name the action, such as `Submit only`. Repeat a value in every cell that has it, and never
  leave a cell empty or use a ditto mark.
- Write "Unknown" in a `box-transient` cell where the source does not say, because "No access" is a claim about the
  system and a guess there misstates it. When the source says what the answer waits on, such as a migration, add it
  as a second line in `sub`.
- Give the one access rule the figure is about the `box-accent` class, such as the only role that can reach a
  component, with a second line in `sub` that says why it matters. Use no accent elsewhere.
- Add a legend below the grid with one sample cell for each treatment the matrix uses, the unknown and the accented
  cell included, each with sample text and named by what it means, because the fills alone mean nothing to a reader.
  Name the accented rule in `<desc>`.
