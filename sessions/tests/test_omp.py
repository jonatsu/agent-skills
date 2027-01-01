"""Oh-My-Pi reader tests, written against the entry shapes observed in real session files.

Every fixture is built here from invented content; none is copied from a real session.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from sessionlib import cli, discovery
from sessionlib.coverage import build
from sessionlib.events import Kind
from sessionlib.omp import read_session

STEM = "2026-01-02T03-04-05-678Z_00000000-0000-7000-8000-000000000001"


def write_session(tmp_path: Path, records: list[dict[str, object]], name: str = "s.jsonl") -> Path:
    path = tmp_path / name
    path.write_text("\n".join(json.dumps(r) for r in records), encoding="utf-8")
    return path


def header(**fields: object) -> dict[str, object]:
    return {
        "type": "session",
        "version": 3,
        "id": "s1",
        "timestamp": "2026-01-02T03:04:05.678Z",
        "cwd": "/w",
        **fields,
    }


def entry(entry_id: str, parent: str | None, record_type: str = "message", **fields: object) -> dict[str, object]:
    return {
        "type": record_type,
        "id": entry_id,
        "parentId": parent,
        "timestamp": "2026-01-02T03:04:06.000Z",
        **fields,
    }


def user(entry_id: str, parent: str | None, text: str, **message: object) -> dict[str, object]:
    return entry(
        entry_id,
        parent,
        message={
            "role": "user",
            "content": [{"type": "text", "text": text}],
            "attribution": "user",
            **message,
        },
    )


def call(entry_id: str, parent: str | None, call_id: str, name: str, **arguments: object) -> dict[str, object]:
    block = {"type": "toolCall", "id": call_id, "name": name, "arguments": arguments}
    return entry(
        entry_id,
        parent,
        message={"role": "assistant", "content": [block], "stopReason": "toolUse"},
    )


def result(entry_id: str, parent: str | None, call_id: str, text: str, *, is_error: bool = False) -> dict[str, object]:
    return entry(
        entry_id,
        parent,
        message={
            "role": "toolResult",
            "toolCallId": call_id,
            "toolName": "x",
            "content": [{"type": "text", "text": text}],
            "isError": is_error,
        },
    )


def test_reads_identity_and_cwd(tmp_path: Path) -> None:
    session = read_session(write_session(tmp_path, [header()]))
    assert session is not None
    assert session.session_id == "s1"
    assert session.cwd == "/w"
    assert session.harness == "omp"


def test_a_session_with_a_tool_call_and_its_result(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [
            header(),
            user("a", None, "list the files"),
            call("b", "a", "call_1", "bash", command="ls"),
            result("c", "b", "call_1", "one.txt"),
            entry(
                "d",
                "c",
                message={"role": "assistant", "content": [{"type": "text", "text": "done"}]},
            ),
        ],
    )
    session = read_session(path)
    assert session is not None
    assert [e.kind for e in session.events] == [
        Kind.USER,
        Kind.TOOL_CALL,
        Kind.TOOL_RESULT,
        Kind.ASSISTANT,
    ]
    tool_call, tool_result = session.events[1], session.events[2]
    assert tool_call.name == "bash"
    assert json.loads(tool_call.text) == {"command": "ls"}
    assert tool_result.call_id == tool_call.call_id == "call_1"
    assert tool_result.is_error is False
    assert tool_result.text == "one.txt"
    assert session.events[0].ts == "2026-01-02T03:04:06.000Z"
    assert session.completeness.clean
    assert session.completeness.accounted == session.completeness.records_total


def test_a_failed_tool_result_is_read_from_the_flag(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [
            header(),
            call("b", None, "call_1", "write", path="/w/a.txt"),
            result("c", "b", "call_1", "refused", is_error=True),
            call("d", "c", "call_2", "write", path="/w/b.txt"),
            result("e", "d", "call_2", "Traceback (most recent call last): shown, but no flag"),
        ],
    )
    session = read_session(path)
    assert session is not None
    flags = [e.is_error for e in session.events if e.kind is Kind.TOOL_RESULT]
    assert flags == [True, False]
    assert session.error_fidelity == "flag"


def test_a_skill_address_read_is_a_skill_load_that_coverage_counts(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [
            header(),
            call("b", None, "call_1", "read", path="skill://grilling"),
            result("c", "b", "call_1", "# the skill body"),
            call("d", "c", "call_2", "read", path="skill://grilling/references/more.md"),
            result("e", "d", "call_2", "# a reference"),
        ],
    )
    session = read_session(path, frozenset({"grilling"}))
    assert session is not None
    loads = [e for e in session.events if e.kind is Kind.SKILL_LOAD]
    assert [e.skill for e in loads] == ["grilling", "grilling"]
    # The address is a harness URL, not a file, so it must not count as a repeated file touch.
    assert all(e.target is None for e in loads)
    assert {o.skill for o in session.skill_observations if o.attempted_use} == {"grilling"}
    report = build([(session, "r")], frozenset({"grilling"}))
    assert report.used[0].name == "grilling"
    assert report.used[0].by_harness == {"omp": 1}


def test_a_failed_skill_read_does_not_credit_coverage(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [
            header(),
            call("b", None, "call_1", "read", path="skill://grilling"),
            result("c", "b", "call_1", "no such skill", is_error=True),
        ],
    )
    session = read_session(path, frozenset({"grilling"}))
    assert session is not None
    assert session.skill_observations
    assert not any(o.attempted_use for o in session.skill_observations)


def test_a_file_tool_names_its_target(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [
            header(),
            call("b", None, "call_1", "edit", path="/w/a.py"),
            call("c", "b", "call_2", "grep", path="/w", pattern="x"),
        ],
    )
    session = read_session(path)
    assert session is not None
    assert [e.target for e in session.events] == ["/w/a.py", None]


def test_a_truncated_line_is_counted_not_fatal(tmp_path: Path) -> None:
    path = write_session(tmp_path, [header(), user("a", None, "hello")])
    path.write_text(path.read_text() + '\n{"type": "message", "id": "b", "mess', encoding="utf-8")
    session = read_session(path)
    assert session is not None
    assert [e.kind for e in session.events] == [Kind.USER]
    assert session.completeness.unparseable == 1
    assert not session.completeness.clean
    assert session.completeness.accounted == session.completeness.records_total


def test_a_line_that_is_not_an_object_is_counted(tmp_path: Path) -> None:
    path = tmp_path / "s.jsonl"
    path.write_text(json.dumps(header()) + "\n[1, 2]\n", encoding="utf-8")
    session = read_session(path)
    assert session is not None
    assert session.completeness.unparseable == 1


def test_an_unreadable_file_is_none(tmp_path: Path) -> None:
    assert read_session(tmp_path / "missing.jsonl") is None


def test_text_nobody_typed_is_not_a_user_turn(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [
            header(),
            entry(
                "a",
                None,
                message={"role": "developer", "content": [{"type": "text", "text": "reminder"}]},
            ),
            entry("b", "a", "custom_message", customType="prelude", content="injected"),
            user("c", "b", "from the agent", attribution="agent"),
            user("d", "c", "queued while it ran", steering=True),
        ],
    )
    session = read_session(path)
    assert session is not None
    assert [e.text for e in session.events] == ["queued while it ran"]
    ignored = session.completeness.ignored_by_rule
    assert ignored["developer:injected"] == 1
    assert ignored["custom_message"] == 1
    assert ignored["user:injected"] == 1
    assert session.completeness.accounted == session.completeness.records_total


def test_bookkeeping_entries_are_dispositioned_and_emit_nothing(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [
            header(),
            {"type": "title", "title": "t"},
            entry("a", None, "model_change", model="m"),
            entry("b", "a", "custom", customType="tool_execution_start", data={}),
            entry("c", "b", "model_usage", usage={}, activeLeafId="b"),
        ],
    )
    session = read_session(path)
    assert session is not None
    assert session.events == ()
    assert session.completeness.clean
    assert session.completeness.accounted == session.completeness.records_total


def test_an_unknown_entry_type_is_flagged(tmp_path: Path) -> None:
    path = write_session(tmp_path, [header(), entry("a", None, "some-future-entry")])
    session = read_session(path)
    assert session is not None
    assert session.completeness.unknown_outer_types == {"some-future-entry": 1}
    assert not session.completeness.clean


def test_an_unknown_role_and_block_are_flagged(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [
            header(),
            entry("a", None, message={"role": "bashExecution", "command": "ls"}),
            entry(
                "b",
                "a",
                message={"role": "assistant", "content": [{"type": "hologram"}]},
            ),
        ],
    )
    session = read_session(path)
    assert session is not None
    assert session.completeness.unknown_nested_types == {
        "omp.message": {"bashExecution": 1},
        "omp.assistant.block": {"hologram": 1},
    }
    assert not session.completeness.clean


def test_a_compaction_is_counted(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [header(), user("a", None, "hi"), entry("b", "a", "compaction", summary="earlier work")],
    )
    session = read_session(path)
    assert session is not None
    assert session.completeness.compaction_events == 1
    assert [e.kind for e in session.events] == [Kind.USER]


def test_a_second_child_of_one_entry_is_a_branch(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [
            header(),
            user("a", None, "start"),
            user("b", "a", "first way"),
            user("c", "a", "second way"),
        ],
    )
    session = read_session(path)
    assert session is not None
    assert session.completeness.invalid_shape == {"omp.branch": 1}
    assert not session.completeness.clean


def test_a_late_usage_record_is_not_a_branch(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [
            header(),
            user("a", None, "start"),
            user("b", "a", "next"),
            entry("c", "a", "model_usage", usage={}, activeLeafId="b"),
        ],
    )
    session = read_session(path)
    assert session is not None
    assert session.completeness.clean


def test_a_subagent_transcript_is_rejected_by_its_opening_entry(tmp_path: Path) -> None:
    path = write_session(
        tmp_path,
        [header(), entry("a", None, "session_init", systemPrompt="p", task="t", tools=[])],
    )
    assert read_session(path) is None


def test_a_transcript_under_a_session_directory_is_rejected(tmp_path: Path) -> None:
    nested = tmp_path / STEM
    nested.mkdir()
    path = write_session(nested, [header(), user("a", None, "brief")], "Helper.jsonl")
    assert read_session(path) is None


def test_a_main_session_named_by_its_stem_is_kept(tmp_path: Path) -> None:
    path = write_session(tmp_path, [header(), user("a", None, "hi")], f"{STEM}.jsonl")
    assert read_session(path) is not None


def test_discovery_finds_main_sessions_under_the_agent_dir(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("PI_CODING_AGENT_DIR", str(tmp_path))
    root = discovery.omp_root()
    assert root.path == tmp_path / "sessions"
    assert root.source == "PI_CODING_AGENT_DIR"
    assert not root.exists

    project = root.path / "-w"
    project.mkdir(parents=True)
    main = write_session(project, [header()], f"{STEM}.jsonl")
    sub = project / STEM
    sub.mkdir()
    write_session(sub, [header()], "Helper.jsonl")
    (project / f".{STEM}.jsonl.lock.os").write_text("", encoding="utf-8")
    (project / "old.jsonl.gz").write_bytes(b"")
    assert discovery.omp_session_files(root) == [main]


def test_discovery_defaults_to_the_documented_directory(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.delenv("PI_CODING_AGENT_DIR", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    root = discovery.omp_root()
    assert root.path == tmp_path / ".omp" / "agent" / "sessions"
    assert root.source == "default"
    assert discovery.omp_session_files(root) == []


def test_the_cli_loads_omp_history_and_extract_accepts_the_harness(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("PI_CODING_AGENT_DIR", str(tmp_path / "agent"))
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "none"))
    monkeypatch.setenv("CODEX_HOME", str(tmp_path / "none"))
    monkeypatch.setenv("HOME", str(tmp_path))
    project = tmp_path / "agent" / "sessions" / "-w"
    project.mkdir(parents=True)
    write_session(project, [header(), user("a", None, "hi")], f"{STEM}.jsonl")

    assert [s.harness for s in cli.load_sessions("omp", 10)] == ["omp"]
    assert [s.harness for s in cli.load_sessions("all", 10)] == ["omp"]
    out = tmp_path / "out"
    assert cli.main(["extract", "--harness", "omp", "--out", str(out)]) == 0
    assert list(out.glob("*.json"))


def test_first_reads_refuses_omp_until_it_has_rules(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["first-reads", "--harness", "omp", "--out", "unused"]) == 2
    assert "no rules for omp" in capsys.readouterr().err
