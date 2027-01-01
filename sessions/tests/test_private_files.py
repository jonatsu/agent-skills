"""Files holding session history are readable by their owner only."""

from __future__ import annotations

import os
import stat
from collections.abc import Iterator
from pathlib import Path

import pytest

from sessionlib.private_files import write_private_text


@pytest.fixture
def open_umask() -> Iterator[None]:
    previous = os.umask(0)
    yield
    os.umask(previous)


@pytest.mark.usefixtures("open_umask")
def test_a_new_file_is_private_whatever_the_umask(tmp_path: Path) -> None:
    path = tmp_path / "labels.json"
    write_private_text(path, "new")
    assert stat.S_IMODE(path.stat().st_mode) == 0o600


def test_an_older_looser_file_is_restricted_and_replaced(tmp_path: Path) -> None:
    path = tmp_path / "labels.json"
    path.write_text("a much longer earlier run", encoding="utf-8")
    path.chmod(0o644)
    write_private_text(path, "new")
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert path.read_text(encoding="utf-8") == "new"
