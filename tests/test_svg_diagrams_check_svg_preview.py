"""Behavioral tests for the `preview` command of the svg-diagrams skill's check-svg.py.

The browser is `fake_browser.py` behind an executable named like a real browser, so no test needs Firefox, Chromium,
or a display. The fake records what the script gave it, including the page it was told to open.
"""

from __future__ import annotations

import base64
import json
import os
import shlex
import subprocess
import sys
import unittest
from pathlib import Path
from urllib.parse import unquote, urlparse

from fake_browser import make_average_paeth_png, make_png
from svg_test_support import (
    BROWSER_VARIABLE,
    EXIT_DIAGRAM_PROBLEM,
    EXIT_OK,
    EXIT_USAGE,
    VALID,
    SvgTestCase,
    changed,
    valid_svg,
)

FAKE_BROWSER = Path(__file__).resolve().parent / "fake_browser.py"
INCOMPLETE_PNG = "incomplete or invalid PNG"
DAMAGED_PNG_MODES = ("garbage", "truncated", "bad-crc", "no-idat", "no-iend", "ihdr-late", "bad-colour-type")
UNIFORM_PNG_MODES = ("blank", "blank-filtered", "blank-average-paeth")
# Fake-browser mode -> how the warning names a valid PNG that the blank check cannot read.
UNREADABLE_FORMATS = {
    "palette": "8-bit palette",
    "grayscale": "8-bit grayscale",
    "deep": "16-bit RGB",
    "interlaced": "8-bit RGB, interlaced",
}


class PreviewTestCase(SvgTestCase):
    """`preview` runs the fake browser through `--browser`, the environment variable, or a fake PATH."""

    bin_directory: Path
    log: Path

    def setUp(self) -> None:
        super().setUp()
        self.bin_directory = self.root / "bin"
        self.bin_directory.mkdir()
        self.log = self.root / "browser.log"

    def install_browser(self, name: str, directory: Path | None = None, style: str | None = None) -> Path:
        """Put an executable `name` in `directory` that runs the fake browser as the browser called `name`.

        `style` is the option style the fake demands, `firefox` or `chromium`; by default `firefox` for a name that
        contains it and `chromium` for any other.
        """
        folder = directory or self.bin_directory
        folder.mkdir(parents=True, exist_ok=True)
        wrapper = folder / name
        browser_style = style or ("firefox" if "firefox" in name else "chromium")
        _ = wrapper.write_text(
            f"#!/bin/sh\nexec {shlex.quote(sys.executable)} {shlex.quote(str(FAKE_BROWSER))} {shlex.quote(name)} "
            f'{browser_style} "$@"\n',
            encoding="utf-8",
        )
        wrapper.chmod(0o700)
        return wrapper

    def run_preview(
        self,
        svg: Path,
        png: Path,
        *args: str | Path,
        mode: str | None = None,
        size: str | None = None,
        path: Path | None = None,
        variable: str | Path | None = None,
    ) -> subprocess.CompletedProcess[str]:
        """Run `preview SVG PNG ARGS`; `mode` and `size` steer the fake browser, `path` replaces PATH."""
        env = {k: v for k, v in os.environ.items() if k != BROWSER_VARIABLE}
        env["FAKE_BROWSER_LOG"] = str(self.log)
        for key, value in (
            ("FAKE_BROWSER_MODE", mode),
            ("FAKE_BROWSER_SIZE", size),
            ("PATH", path),
            (BROWSER_VARIABLE, variable),
        ):
            if value is not None:
                env[key] = str(value)
        return self.run_script("preview", svg, png, *args, env=env)

    def calls(self) -> list[dict[str, str | list[str] | None]]:
        """Return every call the fake browser logged, in order: its name, argument list, and the page it opened."""
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]

    def only_call(self) -> tuple[str, list[str]]:
        calls = self.calls()
        self.assertEqual(len(calls), 1, calls)
        name, argv = calls[0]["browser"], calls[0]["argv"]
        assert isinstance(name, str) and isinstance(argv, list)
        return name, argv

    def only_page(self) -> str:
        """Return the text of the page the browser was told to open, as it was while the browser ran."""
        page = self.calls()[0]["page"]
        assert isinstance(page, str), "the browser was not given an existing local page"
        return page

    @staticmethod
    def value_after(argv: list[str], option: str) -> str:
        return argv[argv.index(option) + 1]

    @staticmethod
    def value_of(argv: list[str], prefix: str) -> str:
        return next(a for a in argv if a.startswith(prefix)).removeprefix(prefix)

    @staticmethod
    def folder_listing(folder: Path) -> list[str]:
        return sorted(p.name for p in folder.iterdir())

    def assert_opens_a_generated_page(self, argv: list[str], svg: Path) -> None:
        """The browser's last argument is the `file://` address of a page named `preview.html`, never the SVG."""
        address = argv[-1]
        self.assertTrue(address.startswith("file:///"), address)
        self.assertEqual(Path(unquote(urlparse(address).path)).name, "preview.html")
        self.assertNotEqual(address, svg.as_uri())


class BrowserCommandTests(PreviewTestCase):
    def test_firefox_style_options_are_used_for_a_browser_named_firefox(self) -> None:
        browser = self.install_browser("firefox")
        svg = self.write("a.svg", valid_svg(120, 80))
        png = self.root / "out.png"
        result = self.run_preview(svg, png, "--browser", browser)
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        name, argv = self.only_call()
        self.assertEqual(name, "firefox")
        self.assertIn("--headless", argv)
        self.assertIn("--window-size=120,80", argv)
        self.assertNotEqual(self.value_after(argv, "--screenshot"), str(png))
        self.assertTrue(self.value_after(argv, "--profile"))
        self.assertFalse([a for a in argv if a.startswith(("--user-data-dir", "--screenshot="))], argv)
        self.assert_opens_a_generated_page(argv, svg)

    def test_chromium_style_options_are_used_for_any_other_browser(self) -> None:
        browser = self.install_browser("google-chrome")
        svg = self.write("a.svg", valid_svg(40, 30))
        png = self.root / "out.png"
        result = self.run_preview(svg, png, "--browser", browser)
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        name, argv = self.only_call()
        self.assertEqual(name, "google-chrome")
        self.assertIn("--headless", argv)
        self.assertIn("--window-size=40,30", argv)
        self.assertNotEqual(self.value_of(argv, "--screenshot="), str(png))
        self.assertTrue(self.value_of(argv, "--user-data-dir="))
        self.assertNotIn("--screenshot", argv)
        self.assertNotIn("--profile", argv)
        self.assert_opens_a_generated_page(argv, svg)

    def test_style_follows_the_file_name_and_not_the_folder_it_is_in(self) -> None:
        browser = self.install_browser("chromium", directory=self.root / "firefox-tools")
        svg = self.write("a.svg", VALID)
        result = self.run_preview(svg, self.root / "out.png", "--browser", browser)
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        name, argv = self.only_call()
        self.assertEqual(name, "chromium")
        self.assertTrue(any(a.startswith("--user-data-dir=") for a in argv), argv)

    def test_engine_option_overrides_the_choice_by_name(self) -> None:
        cases = (
            ("browser-wrapper", "firefox", "--screenshot"),
            ("firefox", "chromium", "--user-data-dir="),
        )
        for name, engine, marker in cases:
            with self.subTest(name=name, engine=engine):
                browser = self.install_browser(name, directory=self.root / engine, style=engine)
                svg = self.write("a.svg", VALID)
                result = self.run_preview(svg, self.root / "out.png", "--browser", browser, "--engine", engine)
                self.assertEqual(result.returncode, EXIT_OK, result.stderr)
                _, argv = self.only_call()
                self.assertTrue(any(a.startswith(marker) for a in argv), argv)
                self.log.unlink()

    def test_unknown_engine_exits_two_without_running_the_browser(self) -> None:
        browser = self.install_browser("chromium")
        svg = self.write("a.svg", VALID)
        result = self.run_preview(svg, self.root / "out.png", "--browser", browser, "--engine", "safari")
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertEqual(self.calls(), [])

    def test_browser_is_given_a_page_that_embeds_the_checked_svg_and_its_size(self) -> None:
        browser = self.install_browser("chromium")
        svg = self.write("sub/a.svg", valid_svg(120, 80, body="<text>café</text>"))
        encoded = base64.b64encode(svg.read_bytes()).decode("ascii")
        result = self.run_preview(Path("sub/a.svg"), self.root / "out.png", "--browser", browser)
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        _, argv = self.only_call()
        self.assert_opens_a_generated_page(argv, svg)
        page = self.only_page()
        self.assertIn(f'src="data:image/svg+xml;base64,{encoded}"', page)
        self.assertIn('width="120"', page)
        self.assertIn('height="80"', page)
        self.assertNotIn(svg.name, page.replace(encoded, ""))
        self.assertFalse(Path(unquote(urlparse(argv[-1]).path)).exists())

    def test_fractional_size_is_rounded_up_for_the_window_and_the_page(self) -> None:
        browser = self.install_browser("chromium")
        text = changed("0 0 40 30", "0 0 40.5 30.5")
        text = changed('width="40"', 'width="40.5"', changed('height="30"', 'height="30.5"', text))
        svg = self.write("a.svg", text)
        png = self.root / "out.png"
        result = self.run_preview(svg, png, "--browser", browser)
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        _, argv = self.only_call()
        self.assertIn("--window-size=41,31", argv)
        self.assertIn('width="41" height="31"', self.only_page())
        self.assertEqual(png.read_bytes(), make_png(41, 31))


class BrowserSelectionTests(PreviewTestCase):
    def test_browser_variable_names_the_browser(self) -> None:
        browser = self.install_browser("chromium", directory=self.root / "elsewhere")
        svg = self.write("a.svg", VALID)
        result = self.run_preview(svg, self.root / "out.png", variable=browser)
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        name, _ = self.only_call()
        self.assertEqual(name, "chromium")

    def test_browser_option_wins_over_the_variable(self) -> None:
        wanted = self.install_browser("chromium", directory=self.root / "wanted")
        svg = self.write("a.svg", VALID)
        result = self.run_preview(
            svg, self.root / "out.png", "--browser", wanted, variable=self.root / "no-such-browser"
        )
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        name, _ = self.only_call()
        self.assertEqual(name, "chromium")

    def test_default_search_takes_the_first_known_browser_on_the_path(self) -> None:
        for name in ("google-chrome", "chromium", "firefox"):
            _ = self.install_browser(name)
        svg = self.write("a.svg", VALID)
        result = self.run_preview(svg, self.root / "out.png", path=self.bin_directory)
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        name, _ = self.only_call()
        self.assertEqual(name, "firefox")

    def test_default_search_falls_back_to_a_later_candidate(self) -> None:
        _ = self.install_browser("google-chrome")
        svg = self.write("a.svg", VALID)
        result = self.run_preview(svg, self.root / "out.png", path=self.bin_directory)
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        name, _ = self.only_call()
        self.assertEqual(name, "google-chrome")

    def test_no_browser_on_the_path_exits_two_and_says_how_to_name_one(self) -> None:
        empty = self.root / "empty-bin"
        empty.mkdir()
        svg = self.write("a.svg", VALID)
        png = self.root / "out.png"
        result = self.run_preview(svg, png, path=empty)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("no browser found", result.stderr)
        self.assertIn(BROWSER_VARIABLE, result.stderr)
        self.assertIn("--browser", result.stderr)
        self.assertFalse(png.exists())

    def test_a_browser_that_is_not_found_exits_two_and_names_it(self) -> None:
        empty = self.root / "empty-bin"
        empty.mkdir()
        svg = self.write("a.svg", VALID)
        for label, arguments, variable in (
            ("option", ("--browser", "no-such-browser"), None),
            ("variable", (), "no-such-browser"),
        ):
            with self.subTest(label):
                result = self.run_preview(svg, self.root / "out.png", *arguments, path=empty, variable=variable)
                self.assertEqual(result.returncode, EXIT_USAGE)
                self.assertIn("'no-such-browser' not found", result.stderr)


class PreviewWriteTests(PreviewTestCase):
    def test_png_is_written_at_the_svg_size(self) -> None:
        browser = self.install_browser("chromium")
        svg = self.write("a.svg", valid_svg(120, 80))
        png = self.root / "out" / "a.png"
        png.parent.mkdir()
        result = self.run_preview(svg, png, "--browser", browser)
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        self.assertEqual(png.read_bytes(), make_png(120, 80))
        self.assertEqual(self.folder_listing(png.parent), ["a.png"])
        self.assertIn("120x80", result.stderr)

    def test_existing_png_is_replaced_without_writing_through_a_hard_link(self) -> None:
        browser = self.install_browser("chromium")
        svg = self.write("a.svg", VALID)
        png = self.root / "out.png"
        _ = png.write_bytes(b"old")
        other_name = self.root / "elsewhere.png"
        os.link(png, other_name)
        result = self.run_preview(svg, png, "--browser", browser)
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        self.assertEqual(png.read_bytes(), make_png(40, 30))
        self.assertEqual(other_name.read_bytes(), b"old")
        self.assertEqual(self.folder_listing(self.root), ["a.svg", "bin", "browser.log", "elsewhere.png", "out.png"])

    def test_a_neighbouring_file_with_the_old_fixed_temporary_name_is_left_alone(self) -> None:
        browser = self.install_browser("chromium")
        svg = self.write("a.svg", VALID)
        neighbour = self.root / ".out.png.tmp"
        _ = neighbour.write_bytes(b"mine")
        result = self.run_preview(svg, self.root / "out.png", "--browser", browser)
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        self.assertEqual(neighbour.read_bytes(), b"mine")
        self.assertEqual(self.folder_listing(self.root), [".out.png.tmp", "a.svg", "bin", "browser.log", "out.png"])

    def test_a_target_that_cannot_be_replaced_exits_two_and_leaves_no_temporary_file(self) -> None:
        browser = self.install_browser("chromium")
        svg = self.write("a.svg", VALID)
        target = self.root / "out.png"
        target.mkdir()
        listing = self.folder_listing(self.root)
        result = self.run_preview(svg, target, "--browser", browser)
        self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
        self.assertIn("cannot write", result.stderr)
        self.assertTrue(target.is_dir())
        self.assertEqual([n for n in self.folder_listing(self.root) if n != "browser.log"], listing)

    def test_symbolic_link_at_the_target_is_refused_and_its_destination_left_alone(self) -> None:
        browser = self.install_browser("chromium")
        svg = self.write("a.svg", VALID)
        destination = self.root / "precious.png"
        _ = destination.write_bytes(b"precious")
        link = self.root / "out.png"
        link.symlink_to(destination)
        result = self.run_preview(svg, link, "--browser", browser)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("symbolic link", result.stderr)
        self.assertTrue(link.is_symlink())
        self.assertEqual(destination.read_bytes(), b"precious")
        self.assertEqual(self.calls(), [])

    def test_missing_target_folder_is_created(self) -> None:
        browser = self.install_browser("chromium")
        svg = self.write("a.svg", VALID)
        png = self.root / "absent" / "nested" / "out.png"
        result = self.run_preview(svg, png, "--browser", browser)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(png.is_file())

    def test_target_folder_that_is_a_file_exits_two_without_running_the_browser(self) -> None:
        browser = self.install_browser("chromium")
        svg = self.write("a.svg", VALID)
        blocker = self.write("blocker", "not a folder")
        result = self.run_preview(svg, blocker / "out.png", "--browser", browser)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertIn("cannot create the folder", result.stderr)
        self.assertEqual(self.calls(), [])

    def test_missing_svg_exits_two_without_running_the_browser(self) -> None:
        browser = self.install_browser("chromium")
        result = self.run_preview(self.root / "absent.svg", self.root / "out.png", "--browser", browser)
        self.assertEqual(result.returncode, EXIT_USAGE)
        self.assertEqual(self.calls(), [])

    def test_svg_that_fails_check_exits_one_without_running_the_browser(self) -> None:
        browser = self.install_browser("chromium")
        svg = self.write("a.svg", changed(' role="img"', ""))
        png = self.root / "out.png"
        result = self.run_preview(svg, png, "--browser", browser)
        self.assertEqual(result.returncode, EXIT_DIAGRAM_PROBLEM, result.stderr)
        self.assertEqual(result.stdout, f'{svg}: the root lacks role="img"\n')
        self.assertEqual(self.calls(), [])
        self.assertFalse(png.exists())


class PreviewOutputTests(PreviewTestCase):
    """The output must be a `.png` file other than the SVG, and a canvas must fit the size limit, before any browser runs."""

    def assert_refused_before_the_browser(self, svg: Path, png: Path, message: str) -> None:
        browser = self.install_browser("chromium")
        source = svg.read_bytes()
        listing = self.folder_listing(self.root)
        result = self.run_preview(svg, png, "--browser", browser)
        self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertIn(message, result.stderr)
        self.assertEqual(svg.read_bytes(), source)
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.folder_listing(self.root), listing)

    def test_the_svg_itself_is_refused_as_the_output(self) -> None:
        svg = self.write("a.svg", VALID)
        self.assert_refused_before_the_browser(svg, svg, "must end in .png")

    def test_an_output_that_does_not_end_in_png_is_refused_without_creating_its_folder(self) -> None:
        svg = self.write("a.svg", VALID)
        for name in ("out.txt", "out", "newfolder/out.svg", "out.png.bak"):
            with self.subTest(name):
                self.assert_refused_before_the_browser(svg, self.root / name, "must end in .png")

    def test_a_png_named_output_that_resolves_to_the_svg_is_refused(self) -> None:
        svg = self.write("a.png", VALID)
        (self.root / "sub").mkdir()
        link = self.root / "link.png"
        link.symlink_to(svg)
        for label, target in {
            "same path": svg,
            "path through a parent folder": self.root / "sub" / ".." / "a.png",
            "symbolic link to it": link,
        }.items():
            with self.subTest(label):
                self.assert_refused_before_the_browser(svg, target, "would overwrite the SVG")

    def test_a_canvas_beyond_the_size_limit_never_starts_the_browser_and_keeps_the_old_preview(self) -> None:
        for width, height in ((20000, 20000), (20_000_000, 1), (1, 20_000_000)):
            with self.subTest(f"{width}x{height}"):
                svg = self.write("big.svg", valid_svg(width, height))
                png = self.root / "out.png"
                _ = png.write_bytes(b"old")
                self.assert_refused_before_the_browser(svg, png, "64 MiB preview size limit")
                self.assertEqual(png.read_bytes(), b"old")


class PreviewFailureTests(PreviewTestCase):
    """A browser that does not deliver a correct image exits 2 and leaves an earlier preview as it was."""

    def assert_fails_and_keeps_the_old_png(
        self, *, mode: str | None = None, size: str | None = None, extra: tuple[str, ...] = ()
    ) -> subprocess.CompletedProcess[str]:
        browser = self.install_browser("chromium")
        svg = self.write("a.svg", VALID)
        png = self.root / "out.png"
        _ = png.write_bytes(b"old")
        self.log.unlink(missing_ok=True)
        listing = self.folder_listing(self.root)
        result = self.run_preview(svg, png, "--browser", browser, *extra, mode=mode, size=size)
        self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(png.read_bytes(), b"old")
        self.assertEqual([name for name in self.folder_listing(self.root) if name != "browser.log"], listing)
        self.assertEqual(len(self.calls()), 1)
        return result

    def test_browser_that_writes_no_image_exits_two(self) -> None:
        result = self.assert_fails_and_keeps_the_old_png(mode="none")
        self.assertIn("wrote no image", result.stderr)

    def test_uniform_screenshot_is_rejected_without_replacing_the_previous_preview(self) -> None:
        for mode in UNIFORM_PNG_MODES:
            with self.subTest(mode):
                result = self.assert_fails_and_keeps_the_old_png(mode=mode)
                self.assertRegex(result.stderr, r"blank|uniform")

    def test_browser_that_fails_without_an_image_exits_two_and_shows_its_error(self) -> None:
        result = self.assert_fails_and_keeps_the_old_png(mode="fail")
        self.assertIn("exited 3", result.stderr)
        self.assertIn("the renderer crashed", result.stderr)

    @unittest.skipIf(os.geteuid() == 0, "root reads a file whatever its permissions")
    def test_image_that_cannot_be_read_exits_two_with_a_message_and_no_traceback(self) -> None:
        result = self.assert_fails_and_keeps_the_old_png(mode="unreadable")
        self.assertIn("cannot read the image", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_browser_that_exits_nonzero_after_writing_a_correct_image_exits_two(self) -> None:
        result = self.assert_fails_and_keeps_the_old_png(mode="image-then-fail")
        self.assertIn("exited 3", result.stderr)

    def test_image_that_is_not_a_complete_png_exits_two(self) -> None:
        for mode in DAMAGED_PNG_MODES:
            with self.subTest(mode):
                result = self.assert_fails_and_keeps_the_old_png(mode=mode)
                self.assertIn(INCOMPLETE_PNG, result.stderr)

    def test_image_of_the_wrong_size_exits_two_in_either_dimension_and_names_both_sizes(self) -> None:
        for size in ("41,30", "40,31", "30,40"):
            with self.subTest(size=size):
                result = self.assert_fails_and_keeps_the_old_png(size=size)
                self.assertIn(f"wrote an image of {size.replace(',', 'x')}, expected 40x30", result.stderr)

    def test_browser_that_does_not_finish_in_time_exits_two(self) -> None:
        result = self.assert_fails_and_keeps_the_old_png(mode="sleep", extra=("--timeout", "1"))
        self.assertIn("did not finish within 1 seconds", result.stderr)


class BlankCheckTests(PreviewTestCase):
    """A screenshot the blank check cannot judge is published with a warning, and one it can judge is not warned about."""

    def publish_preview(self, svg_text: str, mode: str) -> tuple[subprocess.CompletedProcess[str], Path]:
        browser = self.install_browser("chromium")
        svg = self.write("a.svg", svg_text)
        png = self.root / "out.png"
        return self.run_preview(svg, png, "--browser", browser, mode=mode), png

    def test_valid_png_in_a_format_the_blank_check_cannot_read_is_published_with_a_warning(self) -> None:
        for mode, label in UNREADABLE_FORMATS.items():
            with self.subTest(mode):
                result, png = self.publish_preview(VALID, mode)
                self.assertEqual(result.returncode, EXIT_OK, result.stderr)
                self.assertTrue(png.is_file())
                self.assertIn("warning", result.stderr)
                self.assertIn(f"unsupported PNG format {label}", result.stderr)
                self.assertIn("blank check was skipped", result.stderr)
                self.assertNotIn(INCOMPLETE_PNG, result.stderr)

    def test_one_pixel_canvas_is_published_with_a_warning_and_no_blank_check(self) -> None:
        result, png = self.publish_preview(valid_svg(1, 1), "image")
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        self.assertEqual(png.read_bytes(), make_png(1, 1))
        self.assertIn("1x1 screenshot", result.stderr)
        self.assertIn("blank check was skipped", result.stderr)

    def test_png_whose_scanline_data_is_short_is_rejected_in_every_format_and_size(self) -> None:
        # The blank judgment is optional, the structure and scanline data are not: no format or canvas size skips them.
        cases = {f"short-{name}": (VALID, f"short-{name}") for name in UNREADABLE_FORMATS}
        cases["short-data"] = (VALID, "short-data")
        cases["one pixel"] = (valid_svg(1, 1), "short-data")
        for label, (svg_text, mode) in cases.items():
            with self.subTest(label):
                result, png = self.publish_preview(svg_text, mode)
                self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
                self.assertIn(INCOMPLETE_PNG, result.stderr)
                self.assertFalse(png.exists())

    def test_png_that_decodes_beyond_the_size_limit_in_a_deeper_format_is_rejected(self) -> None:
        # 16 million RGB pixels in one row fit the 4-byte bound, but 16-bit RGB data needs 96 MB.
        result, png = self.publish_preview(valid_svg(16_000_000, 1), "deep")
        self.assertEqual(result.returncode, EXIT_USAGE, result.stdout + result.stderr)
        self.assertIn("64 MiB preview size limit", result.stderr)
        self.assertFalse(png.exists())

    def test_image_that_is_not_uniform_is_accepted_when_rows_use_the_average_and_paeth_filters(self) -> None:
        result, png = self.publish_preview(VALID, "average-paeth")
        self.assertEqual(result.returncode, EXIT_OK, result.stderr)
        self.assertEqual(png.read_bytes(), make_average_paeth_png(40, 30))
        self.assertNotIn("warning", result.stderr)


if __name__ == "__main__":
    unittest.main()
