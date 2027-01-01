"""Parse accounting: every record is counted, and nothing is lost in silence.

The reconciliation test is the load-bearing one: it is what catches a future reader branch
that adds a `continue` without a disposition, so that records go missing in silence.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from sessionlib import claude, codex
from sessionlib.events import Kind


def write(tmp_path: Path, name: str, records: list[dict[str, object]]) -> Path:
    path = tmp_path / name
    path.write_text("\n".join(json.dumps(r) for r in records), encoding="utf-8")
    return path


def user(text: str, **extra: object) -> dict[str, object]:
    return {"type": "user", "message": {"content": text}, **extra}


def test_every_record_lands_in_exactly_one_bucket(tmp_path: Path) -> None:
    """The invariant. A record counted twice, or not at all, is a reader defect."""
    path = write(
        tmp_path,
        "s.jsonl",
        [
            user("hello"),
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "hi"}]}},
            {"type": "ai-title", "title": "x"},
            {"type": "some-future-type"},
        ],
    )
    session = claude.read_session(path)
    assert session is not None
    assert session.completeness.accounted == session.completeness.records_total


def test_compaction_is_flagged_not_dispositioned(tmp_path: Path) -> None:
    """A compaction record is also ignored by rule, so counting it in both over-counts."""
    path = write(
        tmp_path,
        "s.jsonl",
        [
            user("real question"),
            {"type": "system", "subtype": "compact_boundary"},
            user("SUMMARY", isCompactSummary=True, isVisibleInTranscriptOnly=True),
        ],
    )
    session = claude.read_session(path)
    assert session is not None
    assert session.completeness.compaction_events == 1
    assert session.completeness.accounted == session.completeness.records_total


def test_a_flagged_compaction_summary_is_not_a_human_turn(tmp_path: Path) -> None:
    """Claude writes the post-compaction summary back as a record of type `user`.

    It is flagged `isCompactSummary`. Counting it would inflate `turns.user`, and because every
    user turn is an excerpt anchor whose text is never capped, it would also fill the excerpt
    with text nobody typed.
    """
    path = write(
        tmp_path,
        "s.jsonl",
        [
            user("what I actually asked"),
            {"type": "system", "subtype": "compact_boundary"},
            user("A" * 20_000, isCompactSummary=True, isVisibleInTranscriptOnly=True),
        ],
    )
    session = claude.read_session(path)
    assert session is not None
    texts = [e.text for e in session.events if e.kind is Kind.USER]
    assert texts == ["what I actually asked"]
    assert session.completeness.ignored_by_rule["user:compact-summary"] == 1


def test_a_slash_command_is_not_three_human_turns(tmp_path: Path) -> None:
    """A slash command arrives as a caveat, a `<command-name>` block, and its stdout.

    All three are records of type `user`, so counting them would inflate `turns.user` by three per
    invocation and put machine text in an excerpt anchored on human turns.
    """
    path = write(
        tmp_path,
        "s.jsonl",
        [
            user("what I actually asked"),
            user("<local-command-caveat>Caveat: generated while running local commands.</local-command-caveat>"),
            user("<command-name>/compact</command-name> <command-args></command-args>"),
            user("<local-command-stdout>Compacted</local-command-stdout>"),
        ],
    )
    session = claude.read_session(path)
    assert session is not None
    assert [e.text for e in session.events if e.kind is Kind.USER] == ["what I actually asked"]
    assert session.completeness.ignored_by_rule["user:injected"] == 3
    assert session.completeness.accounted == session.completeness.records_total


def test_a_user_quoting_an_injected_marker_is_still_a_user(tmp_path: Path) -> None:
    """Matched as a prefix on stripped text, never as a substring.

    A user may well ask about `<system-reminder>`, and a substring match
    would silently delete the question.
    """
    path = write(
        tmp_path,
        "s.jsonl",
        [user("why does <system-reminder> keep appearing in my transcripts?")],
    )
    session = claude.read_session(path)
    assert session is not None
    assert len([e for e in session.events if e.kind is Kind.USER]) == 1


def test_an_unknown_record_type_is_named_rather_than_skipped(tmp_path: Path) -> None:
    """A type in neither the handled nor the ignored set must be counted, not dropped.

    The fixture uses a type the format does not emit, because the
    behaviour under test is what happens to the *next* unknown type — the clients keep adding
    them, and the counter is how the next one becomes visible rather than silent.
    """
    path = write(tmp_path, "s.jsonl", [user("hi"), {"type": "some-future-record"}])
    session = claude.read_session(path)
    assert session is not None
    assert session.completeness.unknown_outer_types == {"some-future-record": 1}
    assert not session.completeness.clean


def test_an_unknown_nested_type_inside_an_accepted_record_is_counted(tmp_path: Path) -> None:
    """The gap outer-type counting cannot see.

    Both readers dispatch again inside a record they accepted, so an unsupported nested
    shape vanishes inside one scored as consumed. An adapter can then certify complete raw
    capture while the reader loses evidence.
    """
    path = write(
        tmp_path,
        "s.jsonl",
        [{"type": "assistant", "message": {"content": [{"type": "server_tool_use"}]}}],
    )
    session = claude.read_session(path)
    assert session is not None
    assert session.completeness.unknown_nested_types == {"claude.assistant.block": {"server_tool_use": 1}}


def test_an_unparseable_line_is_counted_rather_than_skipped(tmp_path: Path) -> None:
    """A damaged line is rare, so the counter is the only thing that would show one."""
    path = tmp_path / "s.jsonl"
    path.write_text('{"type": "user", "message": {"content": "hi"}}\nnot json\n', encoding="utf-8")
    session = claude.read_session(path)
    assert session is not None
    assert session.completeness.unparseable == 1
    assert not session.completeness.clean


def test_clean_is_true_only_when_nothing_was_lost_unnamed(tmp_path: Path) -> None:
    path = write(tmp_path, "s.jsonl", [user("hi"), {"type": "ai-title"}])
    session = claude.read_session(path)
    assert session is not None
    assert session.completeness.clean


def test_codex_captures_command_executions_without_inflating_the_tool_count(
    tmp_path: Path,
) -> None:
    """`CommandExecution` is evidence, not a behavioural event.

    The same command already appears as a `custom_tool_call`, so emitting both would double
    `tools.total`. The records are captured because they carry the argv, exit code and
    `parsed_cmd` that the wrapper envelope drops — so the command must appear exactly once in
    the event stream and exactly once as an execution.
    """
    path = write(
        tmp_path,
        "rollout-x.jsonl",
        [
            {"type": "session_meta", "payload": {"id": "s1"}},
            {
                "type": "response_item",
                "payload": {
                    "type": "custom_tool_call",
                    "name": "shell",
                    "call_id": "call_1",
                    "input": '{"command": "cat a"}',
                },
            },
            {
                "type": "event_msg",
                "payload": {
                    "type": "item_completed",
                    "item": {
                        "type": "CommandExecution",
                        "command": ["/bin/bash", "-lc", "cat a"],
                        "exit_code": 0,
                    },
                },
            },
        ],
    )
    session = codex.read_session(path)
    assert session is not None
    assert [e.kind for e in session.events] == [Kind.TOOL_CALL]
    assert len(session.command_executions) == 1
    assert session.command_executions[0].argv == ("/bin/bash", "-lc", "cat a")


@pytest.mark.parametrize(
    ("exit_code", "expected"),
    [(0, 0), (1, 1), (None, None)],
)
def test_a_command_execution_keeps_its_own_exit_code(
    tmp_path: Path, exit_code: int | None, expected: int | None
) -> None:
    """Per-command outcomes, which one wrapper `call_id` cannot supply for several commands."""
    item: dict[str, object] = {
        "type": "CommandExecution",
        "command": ["/bin/bash", "-lc", "cat a"],
        "status": "completed",
    }
    if exit_code is not None:
        item["exit_code"] = exit_code
    path = write(
        tmp_path,
        "rollout-x.jsonl",
        [
            {"type": "session_meta", "payload": {"id": "s1", "cwd": "/tmp"}},
            {"type": "event_msg", "payload": {"type": "item_completed", "item": item}},
        ],
    )
    session = codex.read_session(path)
    assert session is not None
    assert len(session.command_executions) == 1
    assert session.command_executions[0].exit_code == expected
    assert session.completeness.accounted == session.completeness.records_total


def test_parsed_cmd_absence_means_unknown_not_absent(tmp_path: Path) -> None:
    """A platform-internal field with no stability guarantee.

    Its absence must degrade to "no classification", never to "this was not a read" — a
    format change should cost recall, not produce a confident wrong answer.
    """
    path = write(
        tmp_path,
        "rollout-x.jsonl",
        [
            {"type": "session_meta", "payload": {"id": "s1"}},
            {
                "type": "event_msg",
                "payload": {
                    "type": "item_completed",
                    "item": {
                        "type": "CommandExecution",
                        "command": ["/bin/bash", "-lc", "cat a b"],
                        "exit_code": 0,
                    },
                },
            },
        ],
    )
    session = codex.read_session(path)
    assert session is not None
    assert session.command_executions[0].parsed == ()


def test_a_parsed_read_without_a_path_is_dropped(tmp_path: Path) -> None:
    """A classification with no operand settles nothing the argv does not already say."""
    path = write(
        tmp_path,
        "rollout-x.jsonl",
        [
            {"type": "session_meta", "payload": {"id": "s1"}},
            {
                "type": "event_msg",
                "payload": {
                    "type": "item_completed",
                    "item": {
                        "type": "CommandExecution",
                        "command": ["sh", "-c", "ls"],
                        "exit_code": 0,
                        "parsed_cmd": [{"type": "read"}, {"type": "read", "path": "/x/SKILL.md"}],
                    },
                },
            },
        ],
    )
    session = codex.read_session(path)
    assert session is not None
    assert session.command_executions[0].parsed == ({"type": "read", "path": "/x/SKILL.md"},)


def test_bookkeeping_records_are_dispositioned_so_clean_can_mean_something(
    tmp_path: Path,
) -> None:
    """A gate that never passes is a gate a judge learns to skip.

    Every real session holds such records: file-backup bookkeeping, token and cost accounting,
    UI titles, and working-directory state.
    """
    path = write(
        tmp_path,
        "s.jsonl",
        [
            user("a real question"),
            {"type": "file-history-snapshot", "messageId": "m1"},
            {"type": "worktree-state", "worktreeSession": {}},
            {"type": "cost-state", "totalCostUSD": 1.04},
            {"type": "relocated", "relocatedCwd": "/elsewhere"},
            {"type": "api-request"},
            {"type": "api-request-blob"},
            {"type": "api-request-route"},
            {"type": "api-request-shape"},
            {"type": "call-started"},
            {"type": "continued-in"},
            {"type": "pr-link"},
            {"type": "session-owner"},
            {"type": "tools-used"},
        ],
    )
    session = claude.read_session(path)
    assert session is not None
    assert session.completeness.clean
    assert session.completeness.accounted == session.completeness.records_total


def test_codex_bookkeeping_is_dispositioned_too(tmp_path: Path) -> None:
    """`world_state` carries the injected instruction file, which is input rather than work."""
    path = write(
        tmp_path,
        "rollout-x.jsonl",
        [
            {"type": "session_meta", "payload": {"id": "s1"}},
            {"type": "token_usage_record", "payload": {"turn_id": "t1"}},
            {"type": "world_state", "payload": {"full": True, "state": {}}},
            {"type": "turn_context", "payload": {"cwd": "/x"}},
            {"type": "response_item", "payload": {"type": "additional_tools"}},
            {"type": "response_item", "payload": {"type": "configuration_update"}},
        ],
    )
    session = codex.read_session(path)
    assert session is not None
    assert session.completeness.clean
    assert session.completeness.accounted == session.completeness.records_total


def test_a_loaded_skill_body_is_not_a_human_turn(tmp_path: Path) -> None:
    """Claude delivers a `Skill` load as a user-role message carrying the whole SKILL.md.

    User turns are anchors whose text is never capped, so a few of these could fill an excerpt.

    Detection is unaffected: a load is recognised from the `Skill` tool call, not from this.
    """
    body = "Base directory for this skill: /home/u/.config/claude/skills/grilling\n\n# Grilling"
    path = write(tmp_path, "s.jsonl", [user("interview me"), user(body)])
    session = claude.read_session(path)
    assert session is not None
    assert [e.text for e in session.events if e.kind is Kind.USER] == ["interview me"]
    assert session.completeness.ignored_by_rule["user:injected"] == 1
    assert session.completeness.accounted == session.completeness.records_total
