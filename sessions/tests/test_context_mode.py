"""Context mode in both readers: what reached the model, kept for `first_reads`.

Each test pins one thing context mode keeps that the default mode drops or never computes.
The default mode's own behaviour is pinned in `test_claude.py` and `test_codex.py`.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from pathlib import Path

import pytest

from sessionlib import claude, codex
from sessionlib.events import CallClass, Kind


def write(tmp_path: Path, records: Sequence[Mapping[str, object]], name: str = "s.jsonl") -> Path:
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text("\n".join(json.dumps(r) for r in records))
    return path


def tool_use(name: str, tool_input: dict[str, object]) -> dict[str, object]:
    block = {"type": "tool_use", "id": "t1", "name": name, "input": tool_input}
    return {"type": "assistant", "message": {"content": [block]}}


# Claude Code


def test_claude_subagent_is_kept_and_marked_in_context_mode(tmp_path: Path) -> None:
    path = write(tmp_path, [{"type": "user", "isSidechain": True, "message": {"content": "go"}}])
    assert claude.read_session(path) is None
    session = claude.read_session(path, context=True)
    assert session is not None
    assert session.is_subagent


def test_claude_transcript_under_subagents_directory_is_a_subagent(tmp_path: Path) -> None:
    path = write(tmp_path, [{"type": "user", "message": {"content": "go"}}], "subagents/a.jsonl")
    session = claude.read_session(path, context=True)
    assert session is not None
    assert session.is_subagent


@pytest.mark.parametrize(
    ("record", "origin"),
    [
        ({"isCompactSummary": True, "message": {"content": "summary"}}, "summary"),
        ({"message": {"content": "<system-reminder>x</system-reminder>"}}, "injected"),
        ({"isMeta": True, "message": {"content": "caveat"}}, "injected"),
    ],
    ids=["summary", "injected-prefix", "is-meta"],
)
def test_claude_machine_text_becomes_context(tmp_path: Path, record: dict[str, object], origin: str) -> None:
    session = claude.read_session(write(tmp_path, [{"type": "user", **record}]), context=True)
    assert session is not None
    assert [(e.kind, e.origin) for e in session.events] == [(Kind.CONTEXT, origin)]


def test_claude_is_meta_stays_a_user_turn_outside_context_mode(tmp_path: Path) -> None:
    record = {"type": "user", "isMeta": True, "message": {"content": "caveat"}}
    session = claude.read_session(write(tmp_path, [record]))
    assert session is not None
    assert [e.kind for e in session.events] == [Kind.USER]


@pytest.mark.parametrize(
    ("name", "tool_input", "call_class", "doc_reads"),
    [
        ("Grep", {"pattern": "x"}, CallClass.SEARCH, ()),
        ("Bash", {"command": "cd /w && rg -l route"}, CallClass.SEARCH, ()),
        ("Bash", {"command": "echo hi | grep h"}, CallClass.SEARCH, ()),
        ("Bash", {"command": "git log -1"}, CallClass.VCS, ()),
        ("Bash", {"command": "just test"}, CallClass.OTHER, ()),
        ("Read", {"file_path": "/w/docs/a.md"}, CallClass.OTHER, ("/w/docs/a.md",)),
        ("Read", {"file_path": "/w/src/a.py"}, CallClass.OTHER, ()),
    ],
    ids=["grep", "bash-rg", "bash-piped-grep", "git", "other", "read-md", "read-code"],
)
def test_claude_calls_are_classified_in_context_mode(
    tmp_path: Path,
    name: str,
    tool_input: dict[str, object],
    call_class: CallClass,
    doc_reads: tuple[str, ...],
) -> None:
    session = claude.read_session(write(tmp_path, [tool_use(name, tool_input)]), context=True)
    assert session is not None
    assert (session.events[0].call_class, session.events[0].doc_reads) == (call_class, doc_reads)


def test_claude_tool_result_keeps_nested_text_in_context_mode(tmp_path: Path) -> None:
    nested = [{"type": "tool_reference", "content": [{"type": "text", "text": "docs/a.md"}]}]
    block = {"type": "tool_result", "tool_use_id": "t1", "content": nested}
    session = claude.read_session(write(tmp_path, [{"type": "user", "message": {"content": [block]}}]), context=True)
    assert session is not None
    assert "docs/a.md" in session.events[0].text


# Codex


def meta(**payload: object) -> dict[str, object]:
    return {"type": "session_meta", "payload": {"id": "s1", "cwd": "/w", **payload}}


def message(role: str, text: str) -> dict[str, object]:
    content = [{"type": "input_text", "text": text}]
    return {
        "type": "response_item",
        "payload": {"type": "message", "role": role, "content": content},
    }


def shell(command: str) -> dict[str, object]:
    arguments = json.dumps({"cmd": command})
    payload = {"type": "function_call", "name": "exec", "arguments": arguments, "call_id": "c1"}
    return {"type": "response_item", "payload": payload}


SUBAGENT = {"thread_source": "subagent", "source": {"subagent": {"thread_spawn": {}}}}


def test_codex_subagent_is_kept_and_marked_in_context_mode(tmp_path: Path) -> None:
    path = write(tmp_path, [meta(**SUBAGENT)])
    assert codex.read_session(path) is None
    session = codex.read_session(path, context=True)
    assert session is not None
    assert session.is_subagent


def test_codex_parent_meta_repeated_later_does_not_unmark_a_subagent(tmp_path: Path) -> None:
    """A subagent rollout repeats its parent's `session_meta` after its own."""
    path = write(tmp_path, [meta(**SUBAGENT), meta(id="parent", thread_source="user")])
    session = codex.read_session(path, context=True)
    assert session is not None
    assert (session.is_subagent, session.session_id) == (True, "s1")


def test_codex_guardian_is_dropped_in_context_mode(tmp_path: Path) -> None:
    guardian = meta(thread_source="guardian_review", source={"subagent": {"other": "guardian"}})
    assert codex.read_session(write(tmp_path, [guardian]), context=True) is None


@pytest.mark.parametrize(
    ("role", "text", "origin"),
    [
        ("user", "# AGENTS.md instructions for /w\n\nbody", "instructions"),
        ("user", "<environment_context>x</environment_context>", "injected"),
        ("developer", "permissions", "injected"),
    ],
    ids=["instructions", "environment", "developer"],
)
def test_codex_injected_messages_become_context(tmp_path: Path, role: str, text: str, origin: str) -> None:
    session = codex.read_session(write(tmp_path, [meta(), message(role, text)]), context=True)
    assert session is not None
    assert [(e.kind, e.origin) for e in session.events] == [(Kind.CONTEXT, origin)]


@pytest.mark.parametrize(
    ("command", "call_class", "doc_reads"),
    [
        ("sed -n 1,40p docs/a.md", CallClass.OTHER, ("docs/a.md",)),
        ("cat AGENTS.md && cat /w/docs/b.md", CallClass.OTHER, ("AGENTS.md", "/w/docs/b.md")),
        ("pre-commit run --files docs/a.md", CallClass.OTHER, ()),
        ("rg -n route docs", CallClass.SEARCH, ()),
        ("just test", CallClass.OTHER, ()),
    ],
    ids=["sed", "two-cats", "path-without-read-verb", "search", "other"],
)
def test_codex_calls_are_classified_in_context_mode(
    tmp_path: Path, command: str, call_class: CallClass, doc_reads: tuple[str, ...]
) -> None:
    session = codex.read_session(write(tmp_path, [meta(), shell(command)]), context=True)
    assert session is not None
    assert (session.events[0].call_class, session.events[0].doc_reads) == (call_class, doc_reads)


def test_codex_output_block_list_is_joined_in_context_mode(tmp_path: Path) -> None:
    output = [{"type": "input_text", "text": "first"}, {"type": "input_text", "text": "second"}]
    payload = {"type": "function_call_output", "call_id": "c1", "output": output}
    record = {"type": "response_item", "payload": payload}
    session = codex.read_session(write(tmp_path, [meta(), record]), context=True)
    assert session is not None
    assert session.events[0].text == "first\nsecond"
