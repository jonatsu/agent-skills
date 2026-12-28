#!/usr/bin/env python3
"""Check a draw.io diagram's structure, or extract it as plain uncompressed XML.

Reads `.drawio` and `.xml` files, and editable `.drawio.svg` and `.drawio.png` images, whether their pages are
stored plain or compressed. Uses only the Python standard library.

    drawio-check.py check FILE...           report structural defects; exit 1 when any is found
    drawio-check.py extract FILE -o OUT     write the diagram as an uncompressed .drawio file

Exit status: 0 when clean, 1 when `check` finds a defect, 2 when a file cannot be read or decoded.
"""

from __future__ import annotations

import argparse
import base64
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from dataclasses import dataclass, field
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# Length, type, and CRC fields around each PNG chunk's data.
PNG_CHUNK_OVERHEAD = 12
# The web editor embeds `mxfile` in a tEXt chunk; the desktop CLI embeds `mxGraphModel` in a zTXt chunk.
PNG_DIAGRAM_KEYS = (b"mxfile", b"mxGraphModel")
PNG_ZLIB_METHOD = 0
ROOT_LAYER_ID = "0"
DEFAULT_LAYER_ID = "1"
# Far beyond any diagram a person edits; a larger file, or more decoded data in total across a file's pages and
# chunks, is refused rather than read into memory.
MAX_FILE_BYTES = 64 * 1024 * 1024
MAX_DECODED_BYTES = 64 * 1024 * 1024


class DiagramReadError(Exception):
    """The file holds no diagram this tool can decode."""


@dataclass(frozen=True)
class Page:
    """One diagram page: the attributes of its <diagram> element, such as id and name, and its decoded model."""

    name: str
    model: ET.Element
    attributes: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class DiagramFile:
    """A decoded diagram file: the attributes of its <mxfile> element and its pages."""

    attributes: dict[str, str]
    pages: list[Page]


@dataclass
class DecodeBudget:
    """The decoded bytes one file may still produce, shared by all its compressed pages and chunks."""

    limit: int
    remaining: int

    @classmethod
    def full(cls) -> DecodeBudget:
        return cls(MAX_DECODED_BYTES, MAX_DECODED_BYTES)


def inflate(data: bytes, wbits: int, budget: DecodeBudget) -> bytes:
    """Decompress a complete zlib or raw DEFLATE stream, charging its output to the budget."""
    decompressor = zlib.decompressobj(wbits)
    try:
        # Ask for one byte more than the budget allows, so output beyond it is seen, not silently cut off.
        inflated = decompressor.decompress(data, budget.remaining + 1)
    except zlib.error as error:
        raise DiagramReadError(f"compressed data does not decode: {error}") from error
    if len(inflated) > budget.remaining:
        raise DiagramReadError(f"compressed data decodes to more than {budget.limit} bytes in total")
    if not decompressor.eof:
        raise DiagramReadError("compressed data is incomplete: the stream ends before its final block or trailer")
    budget.remaining -= len(inflated)
    return inflated


def decompress_page(text: str, budget: DecodeBudget) -> str:
    """Decode a compressed page: Base64, then raw DEFLATE, then URL decoding."""
    try:
        decoded = base64.b64decode(text)
    except ValueError as error:
        raise DiagramReadError(f"compressed page does not decode: {error}") from error
    try:
        page = inflate(decoded, -zlib.MAX_WBITS, budget).decode("utf-8")
    except UnicodeDecodeError as error:
        raise DiagramReadError(f"compressed page is not UTF-8: {error}") from error
    # unquote, not unquote_plus: draw.io encodes with encodeURIComponent, where "+" is literal.
    return urllib.parse.unquote(page)


def read_png_diagram(data: bytes, budget: DecodeBudget) -> str:
    """Return the diagram text embedded in a PNG's tEXt or zTXt chunk."""
    if not data.startswith(PNG_SIGNATURE):
        raise DiagramReadError("not a PNG file")
    offset = len(PNG_SIGNATURE)
    while offset + 8 <= len(data):
        length = int.from_bytes(data[offset : offset + 4], "big")
        kind = data[offset + 4 : offset + 8]
        end = offset + PNG_CHUNK_OVERHEAD + length
        if end > len(data):
            raise DiagramReadError(f"PNG chunk {kind!r} at byte {offset} runs past the end of the file")
        body = data[offset + 8 : offset + 8 + length]
        offset = end
        if kind not in (b"tEXt", b"zTXt"):
            continue
        key, _, value = body.partition(b"\x00")
        if key not in PNG_DIAGRAM_KEYS:
            continue
        if kind == b"zTXt":
            # A zTXt value starts with one compression-method byte; 0, zlib, is the only one PNG defines.
            if not value or value[0] != PNG_ZLIB_METHOD:
                raise DiagramReadError("PNG zTXt chunk uses an unknown compression method")
            value = inflate(value[1:], zlib.MAX_WBITS, budget)
        text = value.decode("latin-1" if kind == b"tEXt" else "utf-8")
        return urllib.parse.unquote(text) if not text.lstrip().startswith("<") else text
    raise DiagramReadError("PNG carries no embedded diagram; export it again with -e")


def read_diagram_text(path: Path, budget: DecodeBudget) -> str:
    """Return the mxfile or mxGraphModel XML a file holds, from any supported container."""
    # Read one byte past the limit instead of trusting st_size, which a pipe or a growing file does not report.
    with path.open("rb") as stream:
        data = stream.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise DiagramReadError(f"file is larger than {MAX_FILE_BYTES} bytes")
    if data.startswith(PNG_SIGNATURE):
        return read_png_diagram(data, budget)
    text = data.decode("utf-8")
    root = ET.fromstring(text)
    if root.tag.endswith("svg"):
        content = root.get("content")
        if not content:
            raise DiagramReadError("SVG carries no embedded diagram; export it again with -e")
        return content
    return text


def read_file(path: Path) -> DiagramFile:
    """Parse a file into its pages, decompressing any compressed page and keeping every attribute."""
    budget = DecodeBudget.full()
    try:
        root = ET.fromstring(read_diagram_text(path, budget))
    except (OSError, UnicodeDecodeError, ET.ParseError) as error:
        raise DiagramReadError(str(error)) from error
    if root.tag == "mxGraphModel":
        return DiagramFile({}, [Page("(bare model)", root)])
    if root.tag != "mxfile":
        raise DiagramReadError(f"root element is <{root.tag}>, expected <mxfile> or <mxGraphModel>")
    pages: list[Page] = []
    for index, diagram in enumerate(root.findall("diagram"), start=1):
        name = diagram.get("name") or f"page {index}"
        model = diagram.find("mxGraphModel")
        if model is None:
            encoded = (diagram.text or "").strip()
            if not encoded:
                raise DiagramReadError(f"{name}: page is empty")
            try:
                model = ET.fromstring(decompress_page(encoded, budget))
            except ET.ParseError as error:
                raise DiagramReadError(f"{name}: decompressed page is not XML: {error}") from error
            if model.tag != "mxGraphModel":
                raise DiagramReadError(f"{name}: decompressed page root is <{model.tag}>, expected <mxGraphModel>")
        pages.append(Page(name, model, dict(diagram.attrib)))
    if not pages:
        raise DiagramReadError("<mxfile> holds no <diagram> page")
    return DiagramFile(dict(root.attrib), pages)


def page_defects(page: Page) -> list[str]:
    """Return the structural defects that stop a page from opening or rendering correctly."""
    defects: list[str] = []
    root = page.model.find("root")
    if root is None:
        return ["mxGraphModel has no <root>"]
    cells = [cell for cell in root if cell.tag in ("mxCell", "UserObject", "object")]
    ids: dict[str, ET.Element] = {}
    for cell in cells:
        cell_id = cell.get("id")
        if not cell_id:
            defects.append(f"a <{cell.tag}> has no id")
        elif cell_id in ids:
            defects.append(f"id {cell_id!r} is used twice")
        else:
            ids[cell_id] = cell
    root_cell = ids.get(ROOT_LAYER_ID)
    if root_cell is None:
        defects.append('root cell id="0" is missing')
    elif _mx_cell(root_cell).get("parent") is not None:
        defects.append('root cell id="0" must not have a parent')
    default_layer = ids.get(DEFAULT_LAYER_ID)
    if default_layer is None:
        defects.append('default layer id="1" is missing')
    elif _mx_cell(default_layer).get("parent") != ROOT_LAYER_ID:
        defects.append('cell id="1" must have parent="0"')
    for cell_id, cell in ids.items():
        if cell.tag != "mxCell" and cell.find("mxCell") is None:
            defects.append(f"<{cell.tag}> {cell_id!r} wraps no <mxCell>, so it has no parent, style, or geometry")
            continue
        defects.extend(_cell_defects(cell_id, _mx_cell(cell), ids))
    defects.extend(_parent_cycles(ids))
    return defects


def _mx_cell(cell: ET.Element) -> ET.Element:
    # A cell with custom properties is an <object> or <UserObject> wrapping its <mxCell>.
    inner = cell.find("mxCell")
    return inner if cell.tag != "mxCell" and inner is not None else cell


def _parent_cycles(ids: dict[str, ET.Element]) -> list[str]:
    """Report each cell whose chain of parents loops back on itself instead of ending at a cell with no parent.

    The root cell is part of the walk, so a loop that runs through it is found too.
    """
    parents = {cell_id: _mx_cell(cell).get("parent") for cell_id, cell in ids.items()}
    ends_at_parentless: set[str] = set()
    defects: list[str] = []
    for start in parents:
        chain: list[str] = []
        current: str | None = start
        while current is not None and current in parents and current not in ends_at_parentless and current not in chain:
            chain.append(current)
            current = parents[current]
        if current is not None and current in chain:
            loop = chain[chain.index(current) :]
            if loop[0] == start:
                defects.append(f"cell {start!r} is its own ancestor through {' -> '.join([*loop, start])}")
        else:
            ends_at_parentless.update(chain)
    return defects


def _cell_defects(cell_id: str, cell: ET.Element, ids: dict[str, ET.Element]) -> list[str]:
    if cell_id == ROOT_LAYER_ID:
        return []
    defects: list[str] = []
    parent = cell.get("parent")
    if parent is None:
        defects.append(f"cell {cell_id!r} has no parent")
    elif parent not in ids:
        defects.append(f"cell {cell_id!r} names missing parent {parent!r}")
    is_vertex, is_edge = cell.get("vertex") == "1", cell.get("edge") == "1"
    geometry = cell.find("mxGeometry")
    kind = "edge" if is_edge and not is_vertex else "vertex"
    if (is_vertex or is_edge) and any(child.get("as") != "geometry" for child in cell.findall("mxGeometry")):
        defects.append(f'{kind} {cell_id!r} <mxGeometry> must carry as="geometry"')
    if is_vertex and is_edge:
        defects.append(f"cell {cell_id!r} is marked both vertex and edge")
    if is_vertex and geometry is None:
        defects.append(f"vertex {cell_id!r} has no <mxGeometry>, so it has no position or size")
    if is_edge:
        if geometry is None:
            defects.append(f'edge {cell_id!r} has no <mxGeometry relative="1" as="geometry"/>; it will not render')
        for end in ("source", "target"):
            terminal = cell.get(end)
            if terminal is not None and terminal not in ids:
                defects.append(f"edge {cell_id!r} {end} names missing cell {terminal!r}")
    return defects


def serialize(diagram_file: DiagramFile) -> str:
    """Build an uncompressed mxfile document, keeping the file's and each page's attributes.

    Links between pages name a page by its id, so dropping it would break them when the file is copied back.
    """
    mxfile = ET.Element("mxfile", diagram_file.attributes)
    # A file written uncompressed must not claim to be compressed.
    _ = mxfile.attrib.pop("compressed", None)
    for page in diagram_file.pages:
        diagram = ET.SubElement(mxfile, "diagram", page.attributes or {"name": page.name})
        diagram.append(page.model)
    ET.indent(mxfile)
    return ET.tostring(mxfile, encoding="unicode") + "\n"


def run_check(paths: list[Path]) -> int:
    status = 0
    for path in paths:
        try:
            pages = read_file(path).pages
        except DiagramReadError as error:
            print(f"{path}: cannot read: {error}", file=sys.stderr)
            status = 2
            continue
        for page in pages:
            for defect in page_defects(page):
                print(f"{path}: {page.name}: {defect}")
                status = max(status, 1)
    return status


def run_extract(path: Path, output: Path) -> int:
    try:
        diagram_file = read_file(path)
    except DiagramReadError as error:
        print(f"{path}: cannot read: {error}", file=sys.stderr)
        return 2
    try:
        _ = output.write_text(serialize(diagram_file), encoding="utf-8")
    except OSError as error:
        print(f"{output}: cannot write: {error}", file=sys.stderr)
        return 2
    print(f"{path} -> {output} ({len(diagram_file.pages)} page(s))")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="report structural defects")
    check.add_argument("files", nargs="+", type=Path)
    extract = commands.add_parser("extract", help="write the diagram as an uncompressed .drawio file")
    extract.add_argument("file", type=Path)
    extract.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "check":
        return run_check(args.files)
    return run_extract(args.file, args.output)


if __name__ == "__main__":
    sys.exit(main())
