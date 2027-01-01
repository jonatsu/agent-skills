"""The command's exit codes: 0 done, 1 no session was read, 2 the invocation was wrong."""

from __future__ import annotations

from pathlib import Path

import pytest

from sessionlib import cli, discovery


@pytest.fixture
def empty_history(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every harness report no sessions, so no test reads this machine's real history."""
    monkeypatch.setattr(cli, "load_sessions", lambda harness, limit: [])
    monkeypatch.setattr(cli, "_load_claude_sessions", lambda limit: [])
    monkeypatch.setattr(discovery, "owned_skill_names", frozenset)


@pytest.mark.parametrize(
    "argv",
    [
        ["coverage"],
        ["candidates", "--out", "unused", "--skill", "any"],
        ["measure"],
        ["stats"],
    ],
)
def test_a_history_with_no_session_exits_one(argv: list[str], empty_history: None) -> None:
    assert cli.main(argv) == 1


def test_extract_with_no_session_exits_one(
    empty_history: None, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["extract", "--out", str(tmp_path / "run")]) == 1
    assert "no sessions read" in capsys.readouterr().err
    assert not (tmp_path / "run").exists()


def test_first_reads_with_no_session_exits_one(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(cli, "_context_sessions", lambda harness: [])
    assert cli.main(["first-reads", "--out", str(tmp_path / "run")]) == 1
    assert "no session was read" in capsys.readouterr().err
    assert not (tmp_path / "run").exists()


@pytest.mark.parametrize("value", ["2026-11-18", "2026-11-18T16:20", "yesterday"])
def test_first_reads_window_needs_an_offset(value: str, capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as raised:
        cli.build_parser().parse_args(["first-reads", "--out", "run", "--since", value])
    assert raised.value.code == 2
    assert "--since" in capsys.readouterr().err
