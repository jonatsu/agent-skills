# Access Matrix

An access matrix shows who can do what: each row is a component, each column is a role or group, and each cell says
what that role may do with that component. Draw it with the rules in [drawing.md](drawing.md), plus the ones below.
When the question is which component talks to which, draw an [architecture view](architecture.md) instead, and when
it is how access is granted, draw a sequence or a process.

## Grid

- Put one component per row, in the source's order, and one role per column, left to right. Keep to six roles and 14
  components, and split a larger matrix by domain, such as people and service accounts, or storage and compute.
- Size the component column for its longest name by the width budget in [drawing.md](drawing.md), plus 12px on each
  side, and give every role column the same width, at least 144px. Leave 8px between columns.
- Draw the header row 56px tall: one `box-store` cell per role, with the role in `name` and an optional group ID or
  account name in `sub` 18px below it, and an empty corner cell over the component column.
- Draw each data row 40px tall, with 8px between rows. Put the component in a `box` cell with its `name` 12px from
  the left edge, and an optional short aside, such as an API or a protocol, in `sub` right-aligned 12px from the
  right edge.
- Draw no connectors. A matrix carries everything in its cells.

## Cells

- Sort every permission into one of four levels, and give each its own cell style and text class:

| Level | Cell | Text |
| -- | -- | -- |
| Full control, such as admin or owner | `box-store` | `name` |
| Read and write | `box` | `name` |
| Read only, or sign in only | `box` | `sub` |
| No access | `band` outline, no fill | `label`, reading "No access" |

- Write the source's own word for the permission in each cell, such as `Admin`, `R/W`, `SELECT`, or `Login`, centred.
  Repeat it in every cell that has it, and never leave a cell empty or use a ditto mark.
- Write "Unknown" in a `box-transient` cell where the source does not say, because "No access" is a claim about the
  system and a guess there misstates it.
- Give the one access rule the figure is about the `box-accent` class, such as the only role that can reach a
  component, with a `sub` line 16px below its value that says why it matters. Use no accent elsewhere.
- Add a legend below the grid with one sample cell per level used, named by its level, because the fills alone mean
  nothing to a reader. Name the accented rule in `<desc>`.
