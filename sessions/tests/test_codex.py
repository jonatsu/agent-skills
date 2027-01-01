"""Codex reader tests, written against the rollout shapes observed in real files."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from sessionlib.codex import read_session
from sessionlib.events import Kind
from sessionlib.skillref import Roots, deployed_prefixes

DEPLOYED = Roots(deployed=deployed_prefixes([Path("/home/u/.codex/skills")]))


def write_rollout(tmp_path: Path, records: list[dict[str, object]]) -> Path:
    path = tmp_path / "rollout-test.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in records))
    return path


def meta(**payload: object) -> dict[str, object]:
    return {"type": "session_meta", "payload": {"id": "s1", "cwd": "/w", **payload}}


def test_reads_identity_and_cwd(tmp_path: Path) -> None:
    session = read_session(write_rollout(tmp_path, [meta()]))
    assert session is not None
    assert session.session_id == "s1"
    assert session.cwd == "/w"
    assert session.harness == "codex"


def test_subagent_thread_is_rejected(tmp_path: Path) -> None:
    path = write_rollout(tmp_path, [meta(thread_source="subagent")])
    assert read_session(path) is None


def test_guardian_review_thread_is_rejected(tmp_path: Path) -> None:
    """Observed in real history: a thread_source value that is not the string 'subagent'.

    The `source.subagent` key is what catches it, which is why both checks exist.
    """
    path = write_rollout(
        tmp_path,
        [meta(thread_source="guardian_review", source={"subagent": {"other": "guardian"}})],
    )
    assert read_session(path) is None


def test_messages_become_turns(tmp_path: Path) -> None:
    path = write_rollout(
        tmp_path,
        [
            meta(),
            {
                "type": "response_item",
                "payload": {"type": "message", "role": "user", "content": [{"text": "hi"}]},
            },
            {
                "type": "response_item",
                "payload": {"type": "message", "role": "assistant", "content": [{"text": "yo"}]},
            },
        ],
    )
    session = read_session(path)
    assert session is not None
    assert [e.kind for e in session.events] == [Kind.USER, Kind.ASSISTANT]


def test_shell_call_is_a_tool_call(tmp_path: Path) -> None:
    path = write_rollout(
        tmp_path,
        [
            meta(),
            {
                "type": "response_item",
                "payload": {"type": "local_shell_call", "name": "shell", "arguments": "ls"},
            },
        ],
    )
    session = read_session(path)
    assert session is not None
    assert session.events[0].kind is Kind.TOOL_CALL


def test_skill_use_is_read_from_tool_arguments(tmp_path: Path) -> None:
    path = write_rollout(
        tmp_path,
        [
            meta(),
            {
                "type": "response_item",
                "payload": {
                    "type": "function_call",
                    "name": "shell",
                    "arguments": "cat /home/u/.codex/skills/grilling/SKILL.md",
                },
            },
        ],
    )
    session = read_session(path, frozenset({"grilling"}), DEPLOYED)
    assert session is not None
    assert session.events[0].kind is Kind.SKILL_LOAD
    assert session.events[0].skill == "grilling"


def test_preamble_mentions_do_not_count_as_skill_use(tmp_path: Path) -> None:
    """The trap: Codex names every installed skill in every session's preamble.

    Matching session text rather than tool arguments would report full skill coverage on every session.
    """
    path = write_rollout(
        tmp_path,
        [
            meta(),
            {
                "type": "response_item",
                "payload": {
                    "type": "message",
                    "role": "user",
                    "content": [{"text": "skills/grilling/SKILL.md is available"}],
                },
            },
        ],
    )
    session = read_session(path, frozenset({"grilling"}), DEPLOYED)
    assert session is not None
    assert all(e.kind is not Kind.SKILL_LOAD for e in session.events)


def test_error_is_inferred_from_output_text(tmp_path: Path) -> None:
    path = write_rollout(
        tmp_path,
        [
            meta(),
            {
                "type": "response_item",
                "payload": {
                    "type": "function_call_output",
                    "output": "Traceback (most recent call last):\n  boom",
                },
            },
        ],
    )
    session = read_session(path)
    assert session is not None
    assert session.events[0].is_error is True
    assert session.error_fidelity == "inferred"


def test_ordinary_output_is_not_an_error(tmp_path: Path) -> None:
    path = write_rollout(
        tmp_path,
        [
            meta(),
            {"type": "response_item", "payload": {"type": "function_call_output", "output": "ok"}},
        ],
    )
    session = read_session(path)
    assert session is not None
    assert session.events[0].is_error is False


def test_seq_is_dense_across_record_types(tmp_path: Path) -> None:
    path = write_rollout(
        tmp_path,
        [
            meta(),
            {
                "type": "response_item",
                "payload": {"type": "message", "role": "user", "content": [{"text": "a"}]},
            },
            {"type": "response_item", "payload": {"type": "function_call", "arguments": "x"}},
            {"type": "response_item", "payload": {"type": "function_call_output", "output": "y"}},
        ],
    )
    session = read_session(path)
    assert session is not None
    assert [e.seq for e in session.events] == [0, 1, 2]


def test_injected_preamble_is_not_a_user_turn(tmp_path: Path) -> None:
    """Codex delivers its own instruction blocks as user messages.

    They can run to tens of kilobytes. Counting them inflates `turns.user` and swamps the excerpt with text nobody typed.
    """
    path = write_rollout(
        tmp_path,
        [
            meta(),
            {
                "type": "response_item",
                "payload": {
                    "type": "message",
                    "role": "user",
                    "content": [{"text": "# AGENTS.md instructions\n\nlots of rules"}],
                },
            },
            {
                "type": "response_item",
                "payload": {
                    "type": "message",
                    "role": "user",
                    "content": [{"text": "<environment_context>\n<cwd>/w</cwd>"}],
                },
            },
            {
                "type": "response_item",
                "payload": {"type": "message", "role": "user", "content": [{"text": "do a thing"}]},
            },
        ],
    )
    session = read_session(path)
    assert session is not None
    assert [e.text for e in session.events] == ["do a thing"]


def test_a_user_quoting_a_marker_is_still_a_user(tmp_path: Path) -> None:
    """Prefix match, not substring: asking *about* the preamble is a real turn."""
    path = write_rollout(
        tmp_path,
        [
            meta(),
            {
                "type": "response_item",
                "payload": {
                    "type": "message",
                    "role": "user",
                    "content": [{"text": "why does <environment_context> show the wrong cwd?"}],
                },
            },
        ],
    )
    session = read_session(path)
    assert session is not None
    assert len(session.events) == 1
    assert session.events[0].kind is Kind.USER


def test_an_agent_message_is_recognised_but_not_emitted(tmp_path: Path) -> None:
    """The envelope around inter-agent dispatch, which is already counted as a tool call.

    Emitting it would double `tools.total`. Recognising it
    is still required — an unrecognised nested type marks the session unclean, and a judge
    cannot tell that from a badly parsed one.
    """
    path = write_rollout(
        tmp_path,
        [
            {"type": "session_meta", "payload": {"id": "s1"}},
            {
                "type": "response_item",
                "payload": {
                    "type": "agent_message",
                    "author": "/root",
                    "recipient": "/root/worker",
                    "content": [{"type": "input_text", "text": "Message Type: NEW_TASK"}],
                },
            },
        ],
    )
    session = read_session(path)
    assert session is not None
    assert session.events == ()
    assert session.completeness.unknown_nested_types == {}
    assert session.completeness.clean


@pytest.mark.parametrize(("status", "loaded"), [("completed", True), ("failed", False)])
def test_a_skill_server_load_counts_as_use_only_when_it_completed(tmp_path: Path, *, status: str, loaded: bool) -> None:
    item = {
        "type": "McpToolCall",
        "tool": "load_skill",
        "arguments": {"name": "x"},
        "status": status,
    }
    path = write_rollout(
        tmp_path,
        [meta(), {"type": "event_msg", "payload": {"type": "item_completed", "item": item}}],
    )
    session = read_session(path, frozenset({"grilling"}), DEPLOYED)
    assert session is not None
    covered = [o.skill for o in session.skill_observations if o.credits_coverage]
    attempted = [o.skill for o in session.skill_observations if o.attempted_use]
    assert covered == attempted == (["x"] if loaded else [])
    # The call is already in the stream as a response item; the load must not add a second.
    assert session.events == ()
