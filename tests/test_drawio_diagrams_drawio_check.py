"""Behavioral tests for the drawio-diagrams skill's drawio-check.py, run as the command agents call."""

from __future__ import annotations

import base64
import contextlib
import os
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path
from xml.sax.saxutils import quoteattr

from skill_locator import skill_directory

SCRIPT = skill_directory("drawio-diagrams") / "scripts" / "drawio-check.py"

EXIT_CLEAN = 0
EXIT_DEFECTS = 1
EXIT_UNREADABLE = 2

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

ROOT_AND_LAYER = '<mxCell id="0"/><mxCell id="1" parent="0"/>'
VERTEX_A = '<mxCell id="2" value="A" vertex="1" parent="1"><mxGeometry width="80" height="40" as="geometry"/></mxCell>'
VERTEX_B = '<mxCell id="3" value="B" vertex="1" parent="1"><mxGeometry width="80" height="40" as="geometry"/></mxCell>'
EDGE_A_TO_B = (
    '<mxCell id="4" edge="1" parent="1" source="2" target="3"><mxGeometry relative="1" as="geometry"/></mxCell>'
)
CLEAN_CELLS = ROOT_AND_LAYER + VERTEX_A + VERTEX_B + EDGE_A_TO_B


def model(cells: str) -> str:
    return f"<mxGraphModel><root>{cells}</root></mxGraphModel>"


def mxfile(*pages: tuple[str, str]) -> str:
    """Build a file with uncompressed pages from (name, cells) pairs."""
    diagrams = "".join(f'<diagram name="{name}">{model(cells)}</diagram>' for name, cells in pages)
    return f"<mxfile>{diagrams}</mxfile>"


def compress_page(page_xml: str, *, url_encode: bool = True) -> str:
    """Encode a page the way draw.io does: URL-encode, raw DEFLATE, then Base64."""
    encoded = (urllib.parse.quote(page_xml, safe="") if url_encode else page_xml).encode("utf-8")
    compressor = zlib.compressobj(wbits=-zlib.MAX_WBITS)
    return base64.b64encode(compressor.compress(encoded) + compressor.flush()).decode("ascii")


def mxfile_compressed(name: str, cells: str) -> str:
    return f'<mxfile><diagram name="{name}">{compress_page(model(cells))}</diagram></mxfile>'


def png_chunk(kind: bytes, body: bytes) -> bytes:
    crc = zlib.crc32(kind + body)
    return len(body).to_bytes(4, "big") + kind + body + crc.to_bytes(4, "big")


def png_with(*chunks: bytes) -> bytes:
    return PNG_SIGNATURE + png_chunk(b"IHDR", b"\x00" * 13) + b"".join(chunks) + png_chunk(b"IEND", b"")


class DrawioCheckTestCase(unittest.TestCase):
    directory: Path

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)

    def write(self, name: str, content: str | bytes) -> Path:
        path = self.directory / name
        data = content.encode("utf-8") if isinstance(content, str) else content
        _ = path.write_bytes(data)
        return path

    def run_script(self, *args: str | Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            check=False,
            capture_output=True,
            text=True,
        )


class CheckExitStatusTests(DrawioCheckTestCase):
    """`check` exits 0 for a clean file, 1 for a defect, and 2 for a file it cannot read."""

    def test_clean_diagram_exits_zero_and_prints_nothing(self) -> None:
        path = self.write("clean.drawio", mxfile(("Page-1", CLEAN_CELLS)))
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_defect_exits_one_and_names_file_page_and_defect(self) -> None:
        path = self.write("broken.drawio", mxfile(("Overview", ROOT_AND_LAYER + EDGE_A_TO_B)))
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_DEFECTS, result.stderr)
        self.assertIn(f"{path}: Overview: edge '4' source names missing cell '2'", result.stdout)

    def test_unreadable_file_exits_two_and_says_so_on_stderr(self) -> None:
        path = self.write("not-xml.drawio", "this is not XML")
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn(f"{path}: cannot read:", result.stderr)

    def test_missing_file_exits_two(self) -> None:
        result = self.run_script("check", self.directory / "absent.drawio")
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn("cannot read:", result.stderr)

    def test_defect_in_a_later_file_still_fails_after_a_clean_one(self) -> None:
        clean = self.write("clean.drawio", mxfile(("Page-1", CLEAN_CELLS)))
        broken = self.write("broken.drawio", mxfile(("Page-1", ROOT_AND_LAYER + VERTEX_A + VERTEX_A)))
        result = self.run_script("check", clean, broken)
        self.assertEqual(result.returncode, EXIT_DEFECTS)
        self.assertIn(f"{broken}: Page-1: id '2' is used twice", result.stdout)
        self.assertNotIn(str(clean), result.stdout)

    def test_unreadable_file_outranks_a_defect_in_a_later_file(self) -> None:
        unreadable = self.write("not-xml.drawio", "<mxfile>")
        broken = self.write("broken.drawio", mxfile(("Page-1", ROOT_AND_LAYER + VERTEX_A + VERTEX_A)))
        result = self.run_script("check", unreadable, broken)
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn("used twice", result.stdout)

    def test_unreadable_file_outranks_a_defect_in_an_earlier_file(self) -> None:
        broken = self.write("broken.drawio", mxfile(("Page-1", ROOT_AND_LAYER + VERTEX_A + VERTEX_A)))
        unreadable = self.write("not-xml.drawio", "<mxfile>")
        result = self.run_script("check", broken, unreadable)
        self.assertEqual(result.returncode, EXIT_UNREADABLE)

    def test_a_defect_on_any_page_fails_the_file(self) -> None:
        path = self.write("pages.drawio", mxfile(("Good", CLEAN_CELLS), ("Bad", ROOT_AND_LAYER + "<mxCell/>")))
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_DEFECTS)
        self.assertIn("Bad: a <mxCell> has no id", result.stdout)
        self.assertNotIn("Good", result.stdout)


class CheckUsageTests(DrawioCheckTestCase):
    """A malformed command line exits 2 through argparse, before any file is read."""

    def test_no_command_is_a_usage_error(self) -> None:
        result = self.run_script()
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn("usage:", result.stderr)

    def test_check_without_files_is_a_usage_error(self) -> None:
        result = self.run_script("check")
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn("usage:", result.stderr)

    def test_extract_without_output_is_a_usage_error(self) -> None:
        path = self.write("clean.drawio", mxfile(("Page-1", CLEAN_CELLS)))
        result = self.run_script("extract", path)
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn("--output", result.stderr)


class PageDefectTests(DrawioCheckTestCase):
    """Each structural defect is reported, and the matching well-formed cell is not."""

    DEFECTS = {
        "root cell missing": ('<mxCell id="1" parent="0"/>', 'root cell id="0" is missing'),
        "default layer missing": ('<mxCell id="0"/>', 'default layer id="1" is missing'),
        "default layer not under root": (
            '<mxCell id="0"/><mxCell id="1" parent="5"/>',
            'cell id="1" must have parent="0"',
        ),
        "duplicate id": (ROOT_AND_LAYER + VERTEX_A + VERTEX_A, "id '2' is used twice"),
        "cell without id": (ROOT_AND_LAYER + "<mxCell/>", "a <mxCell> has no id"),
        "cell without parent": (
            ROOT_AND_LAYER + '<mxCell id="2" vertex="1"><mxGeometry as="geometry"/></mxCell>',
            "cell '2' has no parent",
        ),
        "parent names a missing cell": (
            ROOT_AND_LAYER + VERTEX_A.replace('parent="1"', 'parent="9"'),
            "cell '2' names missing parent '9'",
        ),
        "vertex without geometry": (
            ROOT_AND_LAYER + '<mxCell id="2" vertex="1" parent="1"/>',
            "vertex '2' has no <mxGeometry>",
        ),
        "edge without geometry": (
            ROOT_AND_LAYER + VERTEX_A + VERTEX_B + '<mxCell id="4" edge="1" parent="1" source="2" target="3"/>',
            "edge '4' has no <mxGeometry",
        ),
        "edge with missing source": (
            ROOT_AND_LAYER + VERTEX_B + EDGE_A_TO_B,
            "edge '4' source names missing cell '2'",
        ),
        "edge with missing target": (
            ROOT_AND_LAYER + VERTEX_A + EDGE_A_TO_B,
            "edge '4' target names missing cell '3'",
        ),
        "vertex and edge at once": (
            ROOT_AND_LAYER + VERTEX_A.replace('vertex="1"', 'vertex="1" edge="1"'),
            "cell '2' is marked both vertex and edge",
        ),
        "root cell with a parent": (
            '<mxCell id="0" parent="1"/><mxCell id="1" parent="0"/>',
            'root cell id="0" must not have a parent',
        ),
        "vertex geometry without as": (
            ROOT_AND_LAYER + '<mxCell id="2" vertex="1" parent="1"><mxGeometry width="80" height="40"/></mxCell>',
            "vertex '2' <mxGeometry> must carry as=\"geometry\"",
        ),
        "edge geometry with another as": (
            ROOT_AND_LAYER
            + VERTEX_A
            + VERTEX_B
            + '<mxCell id="4" edge="1" parent="1" source="2" target="3"><mxGeometry relative="1" as="points"/></mxCell>',
            "edge '4' <mxGeometry> must carry as=\"geometry\"",
        ),
        "object wrapper without inner geometry": (
            ROOT_AND_LAYER + '<object id="2" label="A"><mxCell vertex="1" parent="1"/></object>',
            "vertex '2' has no <mxGeometry>",
        ),
    }

    def test_each_defect_is_reported(self) -> None:
        for label, (cells, message) in self.DEFECTS.items():
            with self.subTest(label):
                path = self.write("defect.drawio", mxfile(("Page-1", cells)))
                result = self.run_script("check", path)
                self.assertEqual(result.returncode, EXIT_DEFECTS, result.stderr)
                self.assertIn(message, result.stdout)

    def test_cells_whose_parents_loop_are_reported(self) -> None:
        looped = (
            ROOT_AND_LAYER + VERTEX_A.replace('parent="1"', 'parent="3"') + VERTEX_B.replace('parent="1"', 'parent="2"')
        )
        path = self.write("loop.drawio", mxfile(("Page-1", looped)))
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_DEFECTS, result.stderr)
        self.assertIn("Page-1: cell '2' is its own ancestor through 2 -> 3 -> 2", result.stdout)

    def test_a_parent_loop_through_the_root_cell_is_reported(self) -> None:
        looped = '<mxCell id="0" parent="1"/><mxCell id="1" parent="0"/>' + VERTEX_A
        path = self.write("root-loop.drawio", mxfile(("Page-1", looped)))
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_DEFECTS, result.stderr)
        self.assertIn("Page-1: cell '0' is its own ancestor through 0 -> 1 -> 0", result.stdout)

    def test_a_cell_that_is_its_own_parent_is_reported(self) -> None:
        own_parent = ROOT_AND_LAYER + VERTEX_A.replace('parent="1"', 'parent="2"')
        path = self.write("self.drawio", mxfile(("Page-1", own_parent)))
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_DEFECTS, result.stderr)
        self.assertIn("Page-1: cell '2' is its own ancestor through 2 -> 2", result.stdout)

    def test_nested_containers_are_not_a_parent_loop(self) -> None:
        container = VERTEX_A  # id 2, on the layer
        child = VERTEX_B  # id 3, moved into the container
        grandchild = VERTEX_B.replace('id="3"', 'id="5"')
        nested = (
            ROOT_AND_LAYER
            + container
            + child.replace('parent="1"', 'parent="2"')
            + grandchild.replace('parent="1"', 'parent="3"')
        )
        path = self.write("nested.drawio", mxfile(("Page-1", nested)))
        result = self.run_script("check", path)
        self.assertEqual((result.returncode, result.stdout), (EXIT_CLEAN, ""), result.stderr)

    def test_object_and_userobject_without_an_inner_cell_are_reported(self) -> None:
        for tag in ("object", "UserObject"):
            with self.subTest(tag):
                path = self.write("bare.drawio", mxfile(("Page-1", ROOT_AND_LAYER + f'<{tag} id="2" label="A"/>')))
                result = self.run_script("check", path)
                self.assertEqual(result.returncode, EXIT_DEFECTS, result.stderr)
                self.assertIn(f"<{tag}> '2' wraps no <mxCell>", result.stdout)

    def test_model_without_root_element_is_a_defect(self) -> None:
        path = self.write("no-root.drawio", "<mxfile><diagram name='P'><mxGraphModel/></diagram></mxfile>")
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_DEFECTS)
        self.assertIn("mxGraphModel has no <root>", result.stdout)

    def test_cells_wrapped_in_object_and_userobject_are_clean(self) -> None:
        wrapped = (
            ROOT_AND_LAYER
            + '<object id="2" label="A"><mxCell vertex="1" parent="1"><mxGeometry as="geometry"/></mxCell></object>'
            + '<UserObject id="3" label="B"><mxCell vertex="1" parent="1"><mxGeometry as="geometry"/></mxCell>'
            + "</UserObject>"
            + '<object id="4" label="e"><mxCell edge="1" parent="1" source="2" target="3">'
            + '<mxGeometry relative="1" as="geometry"/></mxCell></object>'
        )
        path = self.write("wrapped.drawio", mxfile(("Page-1", wrapped)))
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stdout)

    def test_bare_model_file_is_checked(self) -> None:
        path = self.write("bare.xml", model(ROOT_AND_LAYER + VERTEX_A + VERTEX_A))
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_DEFECTS)
        self.assertIn("(bare model): id '2' is used twice", result.stdout)

    def test_unnamed_page_is_reported_by_position(self) -> None:
        body = f"<mxfile><diagram>{model(ROOT_AND_LAYER + VERTEX_A + VERTEX_A)}</diagram></mxfile>"
        result = self.run_script("check", self.write("unnamed.drawio", body))
        self.assertIn("page 1: id '2' is used twice", result.stdout)


class ContainerTests(DrawioCheckTestCase):
    """Compressed pages and PNG or SVG exports are decoded before they are checked."""

    def test_clean_compressed_page_exits_zero(self) -> None:
        path = self.write("packed.drawio", mxfile_compressed("Packed", CLEAN_CELLS))
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)

    def test_defect_inside_a_compressed_page_is_found(self) -> None:
        path = self.write("packed.drawio", mxfile_compressed("Packed", ROOT_AND_LAYER + VERTEX_A + VERTEX_A))
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_DEFECTS)
        self.assertIn("Packed: id '2' is used twice", result.stdout)

    def test_undecodable_compressed_page_exits_two(self) -> None:
        path = self.write("garbled.drawio", '<mxfile><diagram name="G">!!not base64 or deflate!!</diagram></mxfile>')
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn("compressed page does not decode", result.stderr)

    def test_empty_page_exits_two(self) -> None:
        path = self.write("empty.drawio", '<mxfile><diagram name="E"/></mxfile>')
        result = self.run_script("check", path)
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn("E: page is empty", result.stderr)

    def test_file_without_pages_exits_two(self) -> None:
        result = self.run_script("check", self.write("none.drawio", "<mxfile/>"))
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn("holds no <diagram> page", result.stderr)

    def test_other_root_element_exits_two(self) -> None:
        result = self.run_script("check", self.write("html.xml", "<html/>"))
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn("root element is <html>", result.stderr)

    def test_compressed_page_whose_root_is_not_a_model_exits_two(self) -> None:
        wrapped = f"<wrapper><root>{CLEAN_CELLS}</root></wrapper>"
        body = f'<mxfile><diagram name="W">{compress_page(wrapped)}</diagram></mxfile>'
        result = self.run_script("check", self.write("wrapped.drawio", body))
        self.assertEqual(result.returncode, EXIT_UNREADABLE, result.stdout)
        self.assertIn("W: decompressed page root is <wrapper>, expected <mxGraphModel>", result.stderr)

    def test_truncated_compressed_page_exits_two(self) -> None:
        packed = base64.b64decode(compress_page(model(CLEAN_CELLS)))
        truncated = base64.b64encode(packed[:-1]).decode("ascii")
        body = f'<mxfile><diagram name="T">{truncated}</diagram></mxfile>'
        result = self.run_script("check", self.write("truncated.drawio", body))
        self.assertEqual(result.returncode, EXIT_UNREADABLE, result.stdout)
        self.assertIn("compressed data is incomplete", result.stderr)

    def test_png_text_chunk_whose_zlib_stream_lacks_its_trailer_exits_two(self) -> None:
        packed = zlib.compress(model(CLEAN_CELLS).encode("utf-8"))
        png = png_with(png_chunk(b"zTXt", b"mxGraphModel\x00\x00" + packed[:-4]))
        result = self.run_script("check", self.write("trailerless.drawio.png", png))
        self.assertEqual(result.returncode, EXIT_UNREADABLE, result.stdout)
        self.assertIn("compressed data is incomplete", result.stderr)

    def test_editable_svg_is_decoded_from_its_content_attribute(self) -> None:
        body = mxfile(("Svg page", ROOT_AND_LAYER + VERTEX_A + VERTEX_A))
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" content={quoteattr(body)}><g/></svg>'
        result = self.run_script("check", self.write("diagram.drawio.svg", svg))
        self.assertEqual(result.returncode, EXIT_DEFECTS)
        self.assertIn("Svg page: id '2' is used twice", result.stdout)

    def test_svg_without_an_embedded_diagram_exits_two(self) -> None:
        result = self.run_script("check", self.write("plain.svg", '<svg xmlns="http://www.w3.org/2000/svg"/>'))
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn("SVG carries no embedded diagram", result.stderr)

    def test_png_text_chunk_with_url_encoded_diagram_is_decoded(self) -> None:
        body = mxfile(("Png page", ROOT_AND_LAYER + VERTEX_A + VERTEX_A))
        text = urllib.parse.quote(body, safe="").encode("ascii")
        png = png_with(png_chunk(b"tEXt", b"mxfile\x00" + text))
        result = self.run_script("check", self.write("diagram.drawio.png", png))
        self.assertEqual(result.returncode, EXIT_DEFECTS)
        self.assertIn("Png page: id '2' is used twice", result.stdout)

    def test_png_compressed_text_chunk_with_plain_model_is_decoded(self) -> None:
        body = model(ROOT_AND_LAYER + VERTEX_A + VERTEX_A)
        png = png_with(png_chunk(b"zTXt", b"mxGraphModel\x00\x00" + zlib.compress(body.encode("utf-8"))))
        result = self.run_script("check", self.write("cli.drawio.png", png))
        self.assertEqual(result.returncode, EXIT_DEFECTS)
        self.assertIn("(bare model): id '2' is used twice", result.stdout)

    def test_png_without_an_embedded_diagram_exits_two(self) -> None:
        result = self.run_script("check", self.write("plain.png", png_with(png_chunk(b"tEXt", b"Comment\x00hi"))))
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn("PNG carries no embedded diagram", result.stderr)

    def test_png_text_chunk_with_corrupt_zlib_data_exits_two_without_a_traceback(self) -> None:
        png = png_with(png_chunk(b"zTXt", b"mxGraphModel\x00\x00this is not zlib data"))
        result = self.run_script("check", self.write("corrupt.drawio.png", png))
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn("cannot read:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_png_text_chunk_with_an_unknown_compression_method_exits_two(self) -> None:
        packed = zlib.compress(model(CLEAN_CELLS).encode("utf-8"))
        known = self.write("method0.drawio.png", png_with(png_chunk(b"zTXt", b"mxGraphModel\x00\x00" + packed)))
        unknown = self.write("method1.drawio.png", png_with(png_chunk(b"zTXt", b"mxGraphModel\x00\x01" + packed)))
        self.assertEqual(self.run_script("check", known).returncode, EXIT_CLEAN)
        result = self.run_script("check", unknown)
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn("unknown compression method", result.stderr)

    def test_png_chunk_that_runs_past_the_end_of_the_file_exits_two(self) -> None:
        body = b"mxfile\x00" + urllib.parse.quote(mxfile(("Cut off", CLEAN_CELLS)), safe="").encode("ascii")
        whole = png_chunk(b"tEXt", body)
        longer_than_the_file = len(body + b"x" * 50).to_bytes(4, "big") + b"tEXt" + body
        without_its_crc = whole[:-4]
        for label, chunk in (("length too large", longer_than_the_file), ("crc missing", without_its_crc)):
            with self.subTest(label):
                path = self.write("cut.drawio.png", PNG_SIGNATURE + png_chunk(b"IHDR", b"\x00" * 13) + chunk)
                result = self.run_script("check", path)
                self.assertEqual(result.returncode, EXIT_UNREADABLE, result.stdout)
                self.assertIn("runs past the end of the file", result.stderr)


# Runs the script's `main` with module limits lowered, so a cap can be reached without a 64 MiB fixture. The script's
# path is argv[1], argv[2] is comma-separated NAME=VALUE overrides, and the rest is the script's own command line.
LOWERED_CAP_WRAPPER = """
import importlib.util
import sys

spec = importlib.util.spec_from_file_location("drawio_check", sys.argv[1])
module = importlib.util.module_from_spec(spec)
sys.modules["drawio_check"] = module
spec.loader.exec_module(module)
for assignment in sys.argv[2].split(","):
    name, _, value = assignment.partition("=")
    setattr(module, name, int(value))
sys.exit(module.main(sys.argv[3:]))
"""

BIG_VALUE = "a" * 5000
BIG_CELLS = ROOT_AND_LAYER + VERTEX_A.replace('value="A"', f'value="{BIG_VALUE}"')


class DecodeCapTests(DrawioCheckTestCase):
    """A compressed page or PNG chunk that inflates beyond MAX_DECODED_BYTES is refused with exit 2."""

    def run_with_limits(self, limits: str, path: Path) -> subprocess.CompletedProcess[str]:
        wrapper = self.write("lowered-cap.py", LOWERED_CAP_WRAPPER)
        return subprocess.run(
            [sys.executable, "-I", "-B", str(wrapper), str(SCRIPT), limits, "check", str(path)],
            check=False,
            capture_output=True,
            text=True,
            timeout=60,
        )

    def run_with_decode_cap(self, cap: int, path: Path) -> subprocess.CompletedProcess[str]:
        return self.run_with_limits(f"MAX_DECODED_BYTES={cap}", path)

    def test_a_compressed_page_beyond_the_cap_exits_two(self) -> None:
        path = self.write("big.drawio", mxfile_compressed("Big", BIG_CELLS))
        self.assertEqual(self.run_with_decode_cap(100_000, path).returncode, EXIT_CLEAN)
        result = self.run_with_decode_cap(1_000, path)
        self.assertEqual(result.returncode, EXIT_UNREADABLE, result.stdout)
        self.assertIn("decodes to more than 1000 bytes", result.stderr)

    def test_a_png_text_chunk_beyond_the_cap_exits_two(self) -> None:
        packed = zlib.compress(model(BIG_CELLS).encode("utf-8"))
        path = self.write("big.drawio.png", png_with(png_chunk(b"zTXt", b"mxGraphModel\x00\x00" + packed)))
        self.assertEqual(self.run_with_decode_cap(100_000, path).returncode, EXIT_CLEAN)
        result = self.run_with_decode_cap(1_000, path)
        self.assertEqual(result.returncode, EXIT_UNREADABLE, result.stdout)
        self.assertIn("decodes to more than 1000 bytes", result.stderr)

    def test_pages_that_each_fit_but_together_exceed_the_cap_exit_two(self) -> None:
        one = self.write("one.drawio", mxfile_compressed("One", BIG_CELLS))
        body = (
            f'<mxfile><diagram name="A">{compress_page(model(BIG_CELLS))}</diagram>'
            f'<diagram name="B">{compress_page(model(BIG_CELLS))}</diagram></mxfile>'
        )
        two = self.write("two.drawio", body)
        page_bytes = len(urllib.parse.quote(model(BIG_CELLS), safe=""))
        cap = page_bytes + page_bytes // 2
        self.assertEqual(self.run_with_decode_cap(cap, one).returncode, EXIT_CLEAN)
        result = self.run_with_decode_cap(cap, two)
        self.assertEqual(result.returncode, EXIT_UNREADABLE, result.stdout)
        self.assertIn(f"decodes to more than {cap} bytes", result.stderr)

    def test_a_file_that_is_not_a_regular_file_is_read_no_further_than_the_size_limit(self) -> None:
        fifo = self.directory / "stream.drawio"
        os.mkfifo(fifo)

        def feed() -> None:
            with fifo.open("wb") as stream, contextlib.suppress(BrokenPipeError):
                _ = stream.write(b"a" * 5000)

        writer = threading.Thread(target=feed)
        writer.start()
        try:
            result = self.run_with_limits("MAX_FILE_BYTES=100", fifo)
        finally:
            writer.join(timeout=10)
        self.assertEqual(result.returncode, EXIT_UNREADABLE, result.stdout)
        self.assertIn("file is larger than 100 bytes", result.stderr)


class ExtractTests(DrawioCheckTestCase):
    """`extract` writes an uncompressed .drawio file and exits 0, or exits 2 without writing."""

    def test_page_and_file_attributes_survive_extraction_of_plain_pages(self) -> None:
        body = (
            '<mxfile host="app.diagrams.net" version="24.0.0" compressed="false">'
            f'<diagram id="p1" name="First">{model(CLEAN_CELLS)}</diagram>'
            f'<diagram id="p2" name="Second">{model(CLEAN_CELLS)}</diagram>'
            "</mxfile>"
        )
        source = self.write("plain.drawio", body)
        output = self.directory / "out.drawio"
        self.assertEqual(self.run_script("extract", source, "-o", output).returncode, EXIT_CLEAN)
        written = ET.fromstring(output.read_text(encoding="utf-8"))
        self.assertEqual(written.attrib, {"host": "app.diagrams.net", "version": "24.0.0"})
        self.assertEqual(
            [diagram.attrib for diagram in written.findall("diagram")],
            [{"id": "p1", "name": "First"}, {"id": "p2", "name": "Second"}],
        )

    def test_page_and_file_attributes_survive_extraction_of_compressed_pages(self) -> None:
        body = (
            '<mxfile host="app.diagrams.net" version="24.0.0" compressed="true">'
            f'<diagram id="p1" name="First">{compress_page(model(CLEAN_CELLS))}</diagram>'
            f'<diagram id="p2" name="Second">{compress_page(model(CLEAN_CELLS))}</diagram>'
            "</mxfile>"
        )
        source = self.write("packed.drawio", body)
        output = self.directory / "out.drawio"
        self.assertEqual(self.run_script("extract", source, "-o", output).returncode, EXIT_CLEAN)
        written = ET.fromstring(output.read_text(encoding="utf-8"))
        self.assertEqual(written.attrib, {"host": "app.diagrams.net", "version": "24.0.0"})
        self.assertEqual(
            [diagram.attrib for diagram in written.findall("diagram")],
            [{"id": "p1", "name": "First"}, {"id": "p2", "name": "Second"}],
        )
        self.assertEqual(len(written.findall("./diagram/mxGraphModel/root/mxCell")), 10)

    def test_unwritable_output_exits_two_and_says_so_on_stderr(self) -> None:
        source = self.write("clean.drawio", mxfile(("Page-1", CLEAN_CELLS)))
        output = self.directory / "no-such-directory" / "out.drawio"
        result = self.run_script("extract", source, "-o", output)
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn(f"{output}: cannot write:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_compressed_page_is_written_as_plain_xml_and_still_checks_clean(self) -> None:
        source = self.write("packed.drawio", mxfile_compressed("Packed", CLEAN_CELLS))
        output = self.directory / "plain.drawio"
        result = self.run_script("extract", source, "-o", output)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertEqual(result.stdout, f"{source} -> {output} (1 page(s))\n")
        written = ET.fromstring(output.read_text(encoding="utf-8"))
        self.assertEqual([d.get("name") for d in written.findall("diagram")], ["Packed"])
        self.assertEqual(len(written.findall("./diagram/mxGraphModel/root/mxCell")), 5)
        self.assertEqual(self.run_script("check", output).returncode, EXIT_CLEAN)

    def test_plus_sign_in_a_page_without_url_encoding_stays_a_plus(self) -> None:
        # draw.io encodes with encodeURIComponent, where "+" is literal; it must not decode to a space.
        cells = ROOT_AND_LAYER + VERTEX_A.replace('value="A"', 'value="a+b"')
        page = compress_page(model(cells), url_encode=False)
        source = self.write("packed.drawio", f'<mxfile><diagram name="Plus">{page}</diagram></mxfile>')
        output = self.directory / "plain.drawio"
        self.assertEqual(self.run_script("extract", source, "-o", output).returncode, EXIT_CLEAN)
        written = ET.fromstring(output.read_text(encoding="utf-8"))
        self.assertEqual(written.find(".//mxCell[@id='2']").get("value"), "a+b")  # type: ignore[union-attr]

    def test_every_page_is_extracted_in_order(self) -> None:
        source = self.write("two.drawio", mxfile(("First", CLEAN_CELLS), ("Second", CLEAN_CELLS)))
        output = self.directory / "out.drawio"
        result = self.run_script("extract", source, "-o", output)
        self.assertEqual(result.returncode, EXIT_CLEAN, result.stderr)
        self.assertIn("(2 page(s))", result.stdout)
        written = ET.fromstring(output.read_text(encoding="utf-8"))
        self.assertEqual([d.get("name") for d in written.findall("diagram")], ["First", "Second"])

    def test_bare_model_becomes_a_single_named_page(self) -> None:
        source = self.write("bare.xml", model(CLEAN_CELLS))
        output = self.directory / "out.drawio"
        self.assertEqual(self.run_script("extract", source, "-o", output).returncode, EXIT_CLEAN)
        written = ET.fromstring(output.read_text(encoding="utf-8"))
        self.assertEqual([d.get("name") for d in written.findall("diagram")], ["(bare model)"])

    def test_unreadable_source_exits_two_and_writes_nothing(self) -> None:
        source = self.write("not-xml.drawio", "nope")
        output = self.directory / "out.drawio"
        result = self.run_script("extract", source, "-o", output)
        self.assertEqual(result.returncode, EXIT_UNREADABLE)
        self.assertIn(f"{source}: cannot read:", result.stderr)
        self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
