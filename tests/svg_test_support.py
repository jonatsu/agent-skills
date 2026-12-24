"""Shared fixtures for the tests of the svg-diagrams skill's check-svg.py, which they run as the command agents call."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from skill_locator import skill_directory

SKILL = skill_directory("svg-diagrams")
SCRIPT = SKILL / "scripts" / "check-svg.py"
TEMPLATE = SKILL / "assets" / "template.svg"
BROWSER_VARIABLE = "SVG_PREVIEW_BROWSER"

EXIT_OK = 0
EXIT_DIAGRAM_PROBLEM = 1
EXIT_USAGE = 2


def valid_svg(width: int = 40, height: int = 30, body: str = '<rect id="box" width="10" height="10"/>') -> str:
    """Return an SVG that passes every check, with `body` after the title and description."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="t d">\n'
        f'  <title id="t">A title</title>\n'
        f'  <desc id="d">A description.</desc>\n'
        f"  {body}\n"
        f"</svg>\n"
    )


VALID = valid_svg()


def changed(old: str, new: str, text: str = VALID) -> str:
    """Return `text` with `old` replaced by `new`, failing the test setup when `old` is not there."""
    assert old in text, f"fixture has no {old!r} to change"
    return text.replace(old, new, 1)


class SvgTestCase(unittest.TestCase):
    root: Path

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="check-svg-test-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()

    def write(self, relative: str, content: str) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        _ = path.write_text(content, encoding="utf-8")
        return path

    def run_script(self, *args: str | Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        """Run the script from the fixture root with `env`, default the environment without a preview browser."""
        environment = env if env is not None else {k: v for k, v in os.environ.items() if k != BROWSER_VARIABLE}
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            check=False,
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,
            env=environment,
            cwd=self.root,
            timeout=60,
        )
