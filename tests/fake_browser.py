#!/usr/bin/env python3
"""A stand-in headless browser, so the svg-diagrams preview runs without Firefox or Chromium.

A test installs it as an executable that calls `fake_browser.py NAME STYLE ARGS...`, where NAME is the browser name
the script sees and STYLE is `firefox` or `chromium`, the options that browser takes. Every call appends one JSON line,
`{"browser": NAME, "argv": ARGS, "page": TEXT}`, to the file named by `FAKE_BROWSER_LOG`. TEXT is the content of the
file the last argument names as a `file://` address, read while the command runs, because the script deletes it
afterwards; it is null when that file does not exist.

The command line must have the shape the real browser needs, or the command exits 97 and writes nothing, so a script that
drops or misspells an option fails its tests. STYLE `firefox` needs `--headless`, `--screenshot PATH`, `--profile DIR`,
and `--window-size=W,H`; STYLE `chromium` needs `--headless`, `--screenshot=PATH`, `--user-data-dir=DIR`, and
`--window-size=W,H`.

`FAKE_BROWSER_MODE` decides what the command does after that:

- `image` (the default) writes a PNG to the screenshot path, `W` by `H` pixels as the window size says, or the size
  `FAKE_BROWSER_SIZE` gives as `W,H`, and exits 0;
- `blank` writes a uniform white PNG and exits 0;
- `blank-filtered` writes a uniform white RGBA PNG with PNG row filters and exits 0;
- `average-paeth` writes a white RGBA PNG with one black pixel in the last corner, its rows filtered alternately with
  Average and Paeth, and exits 0; `blank-average-paeth` does the same without the black pixel;
- `palette`, `grayscale`, `deep` (16-bit RGB), and `interlaced` write a valid black PNG of the right size in a format
  the blank check cannot read, and exit 0; `bad-colour-type` writes a header with a colour type PNG does not define;
- `short-data` writes an 8-bit RGB header for the right size with far less image data than that size needs, and
  `short-palette`, `short-grayscale`, `short-deep`, and `short-interlaced` do the same in those formats, so a PNG
  whose structure is sound but whose scanline data is not passes every check but the data check;
- `none` exits 0 and writes nothing;
- `fail` prints an error to stderr, writes nothing, and exits 3;
- `garbage` writes bytes that are not a PNG and exits 0;
- `truncated`, `bad-crc`, `no-idat`, `no-iend`, and `ihdr-late` write a PNG of the right size with that one damage and
  exit 0: the file ends early, a chunk checksum is wrong, the image data chunk is missing, the end chunk is missing,
  or the header chunk is not first;
- `image-then-fail` writes a correct PNG and exits 3;
- `unreadable` writes a correct PNG, removes every permission from it, and exits 0, so the script finds the file
  and cannot read it;
- `sleep` sleeps 30 seconds, then behaves as `image`, so a test with a short timeout sees the command killed.
"""

from __future__ import annotations

import json
import os
import struct
import sys
import time
import zlib
from pathlib import Path
from urllib.parse import unquote, urlparse

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MISSING_OPTION_STATUS = 97
FAIL_STATUS = 3
SLEEP_SECONDS = 30
WINDOW_SIZE_PREFIX = "--window-size="
DAMAGES = ("truncated", "bad-crc", "no-idat", "no-iend", "ihdr-late")
# Mode -> (bit depth, colour type, interlaced) of a black image the blank check cannot read.
OTHER_FORMATS = {
    "palette": (8, 3, False),
    "grayscale": (8, 0, False),
    "deep": (16, 2, False),
    "interlaced": (8, 2, True),
    "bad-colour-type": (8, 5, False),
}
SHORT_DATA_FORMATS = {
    "short-data": (8, 2, False),
    **{f"short-{name}": spec for name, spec in OTHER_FORMATS.items() if name != "bad-colour-type"},
}
CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
# Adam7 passes as (first column, first row, column step, row step).
ADAM7 = ((0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2))
AVERAGE = 3
PAETH = 4
FILTERED_BYTES_PER_PIXEL = 4


def png_chunk(kind: bytes, data: bytes, checksum_flip: int = 0) -> bytes:
    checksum = zlib.crc32(kind + data) ^ checksum_flip
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", checksum)


def png_header(width: int, height: int, depth: int, colour_type: int, interlaced: bool = False) -> bytes:
    return png_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, depth, colour_type, 0, 0, int(interlaced)))


def make_png_of_format(width: int, height: int, depth: int, colour_type: int, interlaced: bool = False) -> bytes:
    """Return a black PNG of the given size and format, every row filtered with None."""
    bits_per_pixel = depth * CHANNELS.get(colour_type, 1)
    passes = ADAM7 if interlaced else ((0, 0, 1, 1),)
    rows = b""
    for first_column, first_row, column_step, row_step in passes:
        pass_width = -(-(width - first_column) // column_step)
        pass_height = -(-(height - first_row) // row_step)
        if pass_width > 0 and pass_height > 0:
            rows += (b"\x00" + bytes(-(-pass_width * bits_per_pixel // 8))) * pass_height
    palette = [png_chunk(b"PLTE", b"\x00\x00\x00")] if colour_type == 3 else []
    chunks = [png_header(width, height, depth, colour_type, interlaced), *palette]
    chunks += [png_chunk(b"IDAT", zlib.compress(rows)), png_chunk(b"IEND", b"")]
    return PNG_SIGNATURE + b"".join(chunks)


def make_stub_png(width: int, height: int, depth: int = 8, colour_type: int = 2, interlaced: bool = False) -> bytes:
    """Return a PNG with the header of the given size and format and one byte of data, far less than it needs."""
    chunks = [
        png_header(width, height, depth, colour_type, interlaced),
        png_chunk(b"IDAT", zlib.compress(b"\x00")),
        png_chunk(b"IEND", b""),
    ]
    return PNG_SIGNATURE + b"".join(chunks)


def paeth_predictor(left: int, above: int, upper_left: int) -> int:
    estimate = left + above - upper_left
    distances = (abs(estimate - left), abs(estimate - above), abs(estimate - upper_left))
    return (left, above, upper_left)[distances.index(min(distances))]


def make_average_paeth_png(width: int, height: int, *, blank: bool = False) -> bytes:
    """Return a white RGBA PNG, with one black pixel in the last corner unless `blank`, filtered row by row.

    Even rows use Average and odd rows use Paeth, each computed from the unfiltered pixels as an encoder does.
    """
    stride = width * FILTERED_BYTES_PER_PIXEL
    pixels = [bytearray(b"\xff" * stride) for _ in range(height)]
    if not blank:
        pixels[-1][-4:] = b"\x00\x00\x00\xff"
    rows = bytearray()
    for y, row in enumerate(pixels):
        above = pixels[y - 1] if y else bytearray(stride)
        mode = AVERAGE if y % 2 == 0 else PAETH
        rows.append(mode)
        for x, value in enumerate(row):
            left = row[x - FILTERED_BYTES_PER_PIXEL] if x >= FILTERED_BYTES_PER_PIXEL else 0
            upper_left = above[x - FILTERED_BYTES_PER_PIXEL] if x >= FILTERED_BYTES_PER_PIXEL else 0
            predictor = (left + above[x]) // 2 if mode == AVERAGE else paeth_predictor(left, above[x], upper_left)
            rows.append((value - predictor) & 0xFF)
    chunks = [png_header(width, height, 8, 6), png_chunk(b"IDAT", zlib.compress(bytes(rows))), png_chunk(b"IEND", b"")]
    return PNG_SIGNATURE + b"".join(chunks)


def make_png(
    width: int, height: int, damage: str | None = None, *, blank: bool = False, blank_filtered: bool = False
) -> bytes:
    """Return a PNG of the given size, optionally blank or with the named damage."""
    color_type = 6 if blank_filtered else 2
    header = png_header(width, height, 8, color_type)
    if blank_filtered:
        # With Sub, only the first pixel contributes white. With Up, each later row repeats the one above.
        first_row = b"\x01" + b"\xff" * 4 + b"\x00" * (4 * (width - 1))
        remaining_row = b"\x02" + b"\x00" * (4 * width)
    else:
        white = b"\xff\xff\xff"
        first_pixel = white if blank else b"\x00\x00\x00"
        first_row = b"\x00" + first_pixel + white * (width - 1)
        remaining_row = b"\x00" + white * width
    rows = first_row + remaining_row * (height - 1)
    data = png_chunk(b"IDAT", zlib.compress(rows), checksum_flip=1 if damage == "bad-crc" else 0)
    end = png_chunk(b"IEND", b"")
    chunks = {
        "no-idat": [header, end],
        "no-iend": [header, data],
        "ihdr-late": [data, header, end],
    }.get(damage or "", [header, data, end])
    png = PNG_SIGNATURE + b"".join(chunks)
    return png[:-5] if damage == "truncated" else png


def page_text(argv: list[str]) -> str | None:
    """Return the text of the file the last argument addresses, or None when it is not an existing local file."""
    address = urlparse(argv[-1]) if argv else None
    if address is None or address.scheme != "file":
        return None
    path = Path(unquote(address.path))
    return path.read_text(encoding="utf-8") if path.is_file() else None


def record(name: str, argv: list[str]) -> None:
    with open(os.environ["FAKE_BROWSER_LOG"], "a", encoding="utf-8") as log:
        _ = log.write(json.dumps({"browser": name, "argv": argv, "page": page_text(argv)}) + "\n")


def option_value(argv: list[str], option: str) -> str | None:
    """Return the argument after `option`, or the text after `option=`, else None."""
    for index, argument in enumerate(argv):
        if argument == option and index + 1 < len(argv):
            return argv[index + 1]
        if argument.startswith(f"{option}="):
            return argument.removeprefix(f"{option}=")
    return None


def screenshot_path(style: str, argv: list[str]) -> str | None:
    """Return the screenshot path when `argv` has the form a `style` browser takes, else None."""
    if "--headless" not in argv:
        return None
    window = next((a for a in argv if a.startswith(WINDOW_SIZE_PREFIX)), None)
    if window is None:
        return None
    if style == "firefox":
        has_separate_value = "--screenshot" in argv and argv.index("--screenshot") + 1 < len(argv)
        if not has_separate_value or "--profile" not in argv:
            return None
        return argv[argv.index("--screenshot") + 1]
    if option_value(argv, "--user-data-dir") is None or "--screenshot" in argv:
        return None
    return option_value(argv, "--screenshot")


def window_size(arguments: list[str]) -> tuple[int, int]:
    """Return the image size to write: `FAKE_BROWSER_SIZE` when set, else the size the window option gives."""
    window = next(a for a in arguments if a.startswith(WINDOW_SIZE_PREFIX)).removeprefix(WINDOW_SIZE_PREFIX)
    width, height = (int(part) for part in os.environ.get("FAKE_BROWSER_SIZE", window).split(","))
    return width, height


def main(argv: list[str]) -> int:
    name, style, arguments = argv[0], argv[1], argv[2:]
    record(name, arguments)
    target = screenshot_path(style, arguments)
    if target is None:
        print(f"fake_browser: {name} was not given the options a {style} browser needs", file=sys.stderr)
        return MISSING_OPTION_STATUS
    mode = os.environ.get("FAKE_BROWSER_MODE", "image")
    if mode == "none":
        return 0
    if mode == "fail":
        print("fake_browser: the renderer crashed", file=sys.stderr)
        return FAIL_STATUS
    if mode == "garbage":
        _ = Path(target).write_bytes(b"this is not a PNG")
        return 0
    if mode == "unreadable":
        _ = Path(target).write_bytes(make_png(*window_size(arguments)))
        Path(target).chmod(0o000)
        return 0
    if mode == "sleep":
        time.sleep(SLEEP_SECONDS)
    width, height = window_size(arguments)
    if mode in OTHER_FORMATS:
        _ = Path(target).write_bytes(make_png_of_format(width, height, *OTHER_FORMATS[mode]))
        return 0
    if mode in SHORT_DATA_FORMATS:
        _ = Path(target).write_bytes(make_stub_png(width, height, *SHORT_DATA_FORMATS[mode]))
        return 0
    if mode in {"average-paeth", "blank-average-paeth"}:
        _ = Path(target).write_bytes(make_average_paeth_png(width, height, blank=mode == "blank-average-paeth"))
        return 0
    _ = Path(target).write_bytes(
        make_png(
            width,
            height,
            mode if mode in DAMAGES else None,
            blank=mode == "blank",
            blank_filtered=mode == "blank-filtered",
        )
    )
    return FAIL_STATUS if mode == "image-then-fail" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
