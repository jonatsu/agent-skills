"""A stand-in `markitdown` package, so the document-conversion scripts run without the real converter.

The scripts only call `MarkItDown(enable_plugins=...)` and `convert_local(path)`, and read the package's
distribution metadata. The fake provides exactly those. What it converts is decided by the source file's text:

- text starting with `FAIL` raises `RuntimeError("cannot parse")`;
- text equal to `EMPTY` converts to empty Markdown;
- text starting with `TITLE:` gives the rest of its first line as the document title;
- any other text converts to `# Converted` followed by that text, with no title.

Every construction and conversion appends a line to the file named by `FAKE_MARKITDOWN_LOG`, so a test can
tell which files were handed to the converter and with which options.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

FAKE_VERSION = "9.9.9"

_PACKAGE_SOURCE = """\
import os
import pathlib


def _log(line):
    with open(os.environ["FAKE_MARKITDOWN_LOG"], "a", encoding="utf-8") as log:
        log.write(line + "\\n")


class _Result:
    def __init__(self, markdown, title):
        self.markdown = markdown
        self.title = title


class MarkItDown:
    def __init__(self, enable_plugins=False):
        _log(f"init enable_plugins={enable_plugins}")

    def convert_local(self, path):
        path = pathlib.Path(path)
        _log(f"convert {path.name}")
        text = path.read_text(encoding="utf-8")
        if text.startswith("FAIL"):
            raise RuntimeError("cannot parse")
        if text == "EMPTY":
            return _Result("", None)
        title = text.splitlines()[0][len("TITLE:"):].strip() if text.startswith("TITLE:") else None
        return _Result("# Converted\\n" + text, title)
"""

_METADATA = (
    f"Metadata-Version: 2.1\nName: markitdown\nVersion: {FAKE_VERSION}\nProvides-Extra: docx\nProvides-Extra: pdf\n"
)


def install_fake(directory: Path) -> Path:
    """Write the fake package and its distribution metadata under `directory`; return the directory."""
    package = directory / "markitdown"
    package.mkdir(parents=True)
    _ = (package / "__init__.py").write_text(_PACKAGE_SOURCE, encoding="utf-8")
    dist_info = directory / f"markitdown-{FAKE_VERSION}.dist-info"
    dist_info.mkdir()
    _ = (dist_info / "METADATA").write_text(_METADATA, encoding="utf-8")
    return directory


class ConversionScriptTestCase(unittest.TestCase):
    """A scratch directory, the fake converter on `PYTHONPATH`, and a runner for one conversion script."""

    script: Path
    root: Path
    inputs: Path
    outputs: Path
    log: Path

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.inputs = self.root / "in"
        self.outputs = self.root / "out"
        self.inputs.mkdir()
        self.log = self.root / "markitdown.log"
        self.fake = install_fake(self.root / "fake-site")

    def write(self, relative: str, content: str | bytes = "body") -> Path:
        path = self.inputs / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        _ = path.write_bytes(content.encode() if isinstance(content, str) else content)
        return path

    def run_script(self, *args: str | Path, with_fake: bool = True) -> subprocess.CompletedProcess[str]:
        env = {"PATH": os.environ["PATH"], "HOME": str(self.root / "home"), "FAKE_MARKITDOWN_LOG": str(self.log)}
        if with_fake:
            env["PYTHONPATH"] = str(self.fake)
        return subprocess.run(
            [sys.executable, str(self.script), *map(str, args)],
            check=False,
            capture_output=True,
            text=True,
            env=env,
            cwd=self.root,
        )

    def converted_names(self) -> list[str]:
        """Return the names of the files the fake converter was asked to convert, in call order."""
        if not self.log.exists():
            return []
        lines = self.log.read_text(encoding="utf-8").splitlines()
        return [line.removeprefix("convert ") for line in lines if line.startswith("convert ")]

    def init_lines(self) -> list[str]:
        if not self.log.exists():
            return []
        return [line for line in self.log.read_text(encoding="utf-8").splitlines() if line.startswith("init ")]

    def output_files(self) -> list[str]:
        """Return every file under the output directory, relative and sorted."""
        if not self.outputs.exists():
            return []
        return sorted(path.relative_to(self.outputs).as_posix() for path in self.outputs.rglob("*") if path.is_file())
