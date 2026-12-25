# Storage Map

A storage map shows how a fixed space is divided: the partitions of a disk or SD card, the regions of a flash
chip, or the address ranges of a memory. The reader asks where each region sits, how big it is, and what is left.
Draw it with the rules in [drawing.md](drawing.md), plus the ones below.

## Contents

- Generate it from the source
- Layout
- Scale
- Labels
- Holes and tables
- Pairs and focus
- Check the totals

## Generate It From the Source

When a file defines the layout, such as an `sfdisk` dump, a `genimage` or `wic` configuration, a device tree
partition node, or a linker script, write a small generator that reads it and prints the SVG. Copy the `<style>`
block and markers from the template into its output. Commit the generator beside the diagram, and say in the
document how to rerun it. Offsets computed by hand drift on the layout's next change.

## Layout

- Draw every byte of the device in offset order: each partition, and each hole between them, such as the alignment
  gap before the first partition. Never reorder for looks.
- Use one vertical column when there are more than about six regions, with the lowest offset at the top and the
  labels to the right of the column. A column of 12 to 15 regions needs a canvas taller than it is wide.
- Use one horizontal bar, lowest offset at the left, for six regions or fewer, with the labels below it.
- For a memory map, follow the datasheet convention of the reader's domain, usually the highest address at the top,
  and say which way addresses grow. Draw the mapped windows and mark the unmapped ranges between them as holes. Draw
  an alias or overlay of another range beside it, with a dashed outline that names what it mirrors.

## Scale

Choose the scale from the ratio between the largest and the smallest region:

- **Linear** when that ratio is below about 20. Every length stays proportional, and none is clamped. A region too
  short for its name keeps its true length, even a hairline, and its label sits outside the column with a leader
  line to it.
- **Logarithmic** when the sizes span from KiB to GiB. Make each length `24 + K * log2(size / smallest)`, so the
  smallest region gets 24px, room for its name, and choose `K` to fill the column.

State the scale in the legend strip, such as "Heights grow with the logarithm of size; read exact sizes from the
labels". A log-scaled map that does not say so reads as linear, and the reader misjudges every size.

## Labels

Give each region its name in `name` class and its exact numbers in `sub` class, in the units the project's documents
use:

- the size in binary units (KiB, MiB, GiB), such as `512 MiB`;
- the start offset, and the start sector or address when the project's documents work in those, such as
  `@ 8 MiB · sector 16384` or `0x0010_0000`.

Write every size and offset exactly, in the largest unit that divides it with no remainder, down to sectors or
bytes, such as `9 MiB`, `9248 KiB`, or `sector 264256`. A rounded label such as `9.0 MiB` or `16.0 GiB` hides
exactly the misalignment the reader is looking for. Approximate only a size that is not exact in the source either,
and mark it with `≈`. For a region that takes the rest of the device, label it with its size on the device the
diagram describes and say so, such as `rest of card (≈ 7.3 GiB on 16 GiB)`.

## Holes and Tables

- Draw each hole with a dashed `box` outline, named for what it is: alignment gap, unallocated, or unmapped.
- Draw the primary and backup GPT as their own regions. The backup GPT takes the last sectors of the device: one for
  its header plus its entry array, the entry count times the entry size, rounded up to whole sectors. With the usual
  128 entries of 128 bytes, that is 33 sectors of 512 bytes or 5 of 4096 bytes. Take the count and the sizes from the
  partition table's header. End a partition that takes the rest at the last usable sector the table declares, such
  as `last-lba` in an `sfdisk` dump, or just before the backup GPT when it declares none. Draw any sectors between
  that end and the backup GPT as their own region.

## Pairs and Focus

- Give the two slots of an A/B pair the same fill, and join them with a bracket on the label side, drawn as an
  orthogonal `edge` path with the label "A/B pair". When the slots sit apart, repeat the bracket for each pair.
- Use the accent for one or two regions the document is about, not for every pair.

## Check the Totals

Treat each region as a half-open range from its start to its end, in bytes or sectors. In a generator, assert that no
two ranges overlap, that each one starts where the previous one ends once the holes are drawn, and that the last one
ends at the device size, so a changed layout fails loudly instead of drawing overlaps. Put the device size and the
region count in the legend strip, such as "16 GiB card, 14 partitions and 3 holes".
