# Layer Stack

A layer stack shows what sits on what, and what each layer carries: the stages of a chain of trust, the layers of a
software stack, or the levels of a memory hierarchy. The reader asks which layer comes before or under which, and
what one attribute, such as the key or the owner, is for each layer. Draw it with the rules in
[drawing.md](drawing.md), plus the ones below.

When the layers do not form one order, such as services that call each other in several directions, draw an
[architecture view](architecture.md) instead.

## Rows

- Draw each layer as one full-width row: every row starts at the same `x`, has the same width, and the same height.
  Use 48px for a row with one line of text and 64px for a row with a name and a sublabel.
- Order the rows the way the reader's question runs. A chain of trust or a boot sequence puts the first stage at the
  top. An abstraction stack puts the foundation at the bottom. State the direction in the left margin with a short
  vertical `edge` arrow and a `label`, such as "Abstraction", unless the link arrows below already show it.
- Number the rows in the first column, in `sub` class, without gaps. Use the numbers the project's documents use,
  such as `BL1` or `L3`.
- Separate rows with a `rule` line, or alternate `box` and `box-store` fills. Pick one and keep it for the whole stack.
- Give the one or two rows the document is about the `box-accent` class.

## Attribute Columns

- After the number and the layer name, give each attribute its own column, such as "Verified by", "Key", and "Key
  stored in". Put a header above each column in `label` class, and write one value per cell, in `sub` class.
- Size each column for its longest value with the text budget in [drawing.md](drawing.md#text-sizing), plus 12px on
  each side. When the columns do not fit the canvas, keep the two attributes the document discusses and move the
  rest to a table in the document.
- Write every value in full in every row. When two rows share a value, such as one key that signs two stages,
  repeat it; never use a ditto mark or leave the cell blank.
- When a layer has no value, write what is true, such as `none` or `not verified`, so an empty cell never reads as
  missing data.

## Links Between Layers

When each layer acts on the next, such as verifying or loading it, draw that link once per pair of rows: a short
vertical `edge` arrow in a narrow column left of the rows. Write the verb once, as that column's header, such as
"Verifies", rather than on every arrow. A pair where the link breaks, such as a stage nothing verifies, gets a dashed
arrow labelled with what is missing, and that row gets the accent. Show a break by line style and label as well as by
colour, because it is usually the reason the diagram exists.

## Check the Rows

Before drawing, list the rows and their values, and confirm with the document or source that none is missing and the
order is right. A chain of trust with a stage left out reads as complete. Write the `<desc>` as the stages in order,
such as "Boot ROM verifies SPL, SPL verifies U-Boot, …", so a reader without the image gets the same chain.
