"""Writing files that hold session history, readable by their owner from the first byte.

A file created with the process umask and restricted afterwards is open to others in between,
so the mode is set when the file is created.
"""

from __future__ import annotations

import os
from pathlib import Path

PRIVATE_FILE = 0o600
PRIVATE_DIR = 0o700


def make_private_dir(path: Path) -> None:
    """Create `path` and its parents; restrict `path` itself, even where it already existed."""
    path.mkdir(mode=PRIVATE_DIR, parents=True, exist_ok=True)
    path.chmod(PRIVATE_DIR)


def write_private_text(path: Path, text: str) -> None:
    """Write `text` as UTF-8, replacing the file and any looser mode it had."""
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT, PRIVATE_FILE)
    with os.fdopen(descriptor, "w", encoding="utf-8") as file:
        # A file from an earlier run keeps its old mode, so restrict it before writing.
        os.fchmod(file.fileno(), PRIVATE_FILE)
        file.truncate()
        file.write(text)
