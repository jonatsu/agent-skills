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


def make_png(width: int, height: int, damage: str | None = None) -> bytes:
    """Return a valid white RGB PNG of the given pixel size, or one with the named damage from `DAMAGES`."""

    def chunk(kind: bytes, data: bytes, checksum_flip: int = 0) -> bytes:
        checksum = zlib.crc32(kind + data) ^ checksum_flip
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", checksum)

    header = chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    rows = b"".join(b"\x00" + b"\xff\xff\xff" * width for _ in range(height))
    data = chunk(b"IDAT", zlib.compress(rows), checksum_flip=1 if damage == "bad-crc" else 0)
    end = chunk(b"IEND", b"")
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
    _ = Path(target).write_bytes(make_png(width, height, mode if mode in DAMAGES else None))
    return FAIL_STATUS if mode == "image-then-fail" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
