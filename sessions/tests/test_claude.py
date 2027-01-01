"""Reader tests, written against the record shapes observed in real session files."""

from __future__ import annotations

import json
from pathlib import Path

from sessionlib.claude import read_session
from sessionlib.events import Kind


def write_session(tmp_path: Path, records: list[dict[str, object]]) -> Path:
    path = tmp_path / "session.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in records))
    return path


def test_string_content_is_a_user_turn(tmp_path: Path) -> None:
    path = write_session(tmp_path, [{"type": "user", "message": {"content": "do the thing"}}])
    session = read_session(path)
    assert session is not None
    assert [e.kind for e in session.events] == [Kind.USER]
    assert session.events[0].text == "do the thing"


def test_tool_result_in_a_user_record_is_not_a_user_turn(tmp_path: Path) -> None:
    """The trap: role says user, content says otherwise, and the content wins."""
    path = write_session(
        tmp_path,
        [
            {
                "type": "user",
                "message": {"content": [{"type": "tool_result", "content": "ok", "is_error": False}]},
            }
        ],
    )
    session = read_session(path)
    assert session is not None
    assert [e.kind for e in session.events] == [Kind.TOOL_RESULT]


def test_error_flag_is_read_from_the_block(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [
            {
                "type": "user",
                "message": {"content": [{"type": "tool_result", "content": "boom", "is_error": True}]},
            }
        ],
    )
    session = read_session(path)
    assert session is not None
    assert session.events[0].is_error is True


def test_skill_invocation_becomes_a_skill_load(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [
            {
                "type": "assistant",
                "message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": "grilling"}}]},
            }
        ],
    )
    session = read_session(path)
    assert session is not None
    assert session.events[0].kind is Kind.SKILL_LOAD
    assert session.events[0].skill == "grilling"


def test_file_tool_records_its_target(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [
            {
                "type": "assistant",
                "message": {"content": [{"type": "tool_use", "name": "Edit", "input": {"file_path": "/a/b.py"}}]},
            }
        ],
    )
    session = read_session(path)
    assert session is not None
    assert session.events[0].target == "/a/b.py"


def test_bash_call_has_no_target(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [
            {
                "type": "assistant",
                "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": "ls"}}]},
            }
        ],
    )
    session = read_session(path)
    assert session is not None
    assert session.events[0].target is None


def test_subagent_transcript_is_rejected(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [{"type": "user", "isSidechain": True, "message": {"content": "sub"}}],
    )
    assert read_session(path) is None


def test_seq_is_dense_and_ordered(tmp_path: Path) -> None:
    """One record can emit several events, and seq must not skip or repeat across them."""
    path = write_session(
        tmp_path,
        [
            {
                "type": "assistant",
                "message": {
                    "content": [
                        {"type": "text", "text": "first"},
                        {"type": "tool_use", "name": "Bash", "input": {"command": "ls"}},
                    ]
                },
            },
            {"type": "user", "message": {"content": "next"}},
        ],
    )
    session = read_session(path)
    assert session is not None
    assert [e.seq for e in session.events] == [0, 1, 2]


def test_absent_sidechain_flag_is_treated_as_a_main_session(tmp_path: Path) -> None:
    """The flag is not universal: some sessions have `isSidechain` on no record at all.

    So absence cannot mean "unknown, drop it", and the flag alone cannot identify subagent
    transcripts — the `subagents/` path exclusion in discovery is the primary filter and
    this check is the backstop, not the other way round.
    """
    path = write_session(tmp_path, [{"type": "user", "message": {"content": "hi"}}])
    session = read_session(path)
    assert session is not None
    assert len(session.events) == 1
