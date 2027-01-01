"""Reader for Oh-My-Pi (omp) session files.

One JSON record per line under ``$PI_CODING_AGENT_DIR/sessions/<encoded-cwd>/<stamp>_<uuid>.jsonl``.
Every record except the ``session`` header is an entry with ``id`` and ``parentId``, so a session
is a tree on disk and a flat file in practice.

Three things differ from the other readers, and none is cosmetic:

**A tool result is its own message.** ``message.role == "toolResult"`` carries ``toolCallId``,
``toolName`` and a boolean ``isError``. Claude Code also records an explicit flag, so omp's error
signal is a flag and not an inference, but it is omp's own: it also fires when omp's permission
layer blocks a call, and ``Session.error_fidelity`` reports the provenance rather than averaging
the three harnesses together.

**A skill is loaded through a ``read`` of ``skill://<name>``.** That address is not a path under
any skills root, so path detection cannot see it. The reader labels the call a skill load, and
``detect`` grades it. A ``read`` of a deployed ``SKILL.md`` by path is still caught the usual way,
through the call's ``target``.

**A subagent is a separate file**, written to ``<session-stem>/<AgentId>.jsonl`` beside its
parent, and it opens with a ``session_init`` entry. Discovery finds main sessions by layout; the
reader drops a file that sits under a session-stem directory or carries a ``session_init``,
which is the same backstop Claude's ``isSidechain`` check gives.

There is no context mode: ``first_reads`` has no omp baseline, so nothing asks for one.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import attrs

from sessionlib.completeness import Accounting
from sessionlib.detect import observe
from sessionlib.events import Event, Kind, Session
from sessionlib.skillref import Roots, first_skill, skill_from_url

# Entry types carrying no behavioural signal, each checked in real sessions or against omp's own
# entry definitions: model and token accounting, thinking-level and title bookkeeping, the
# account pin, the TTSR rule-injection log (names only), and extension state. A `custom` entry is
# not sent to the model; `tool_execution_start` duplicates a tool call already in the stream.
IGNORED_TYPES = {
    "custom",
    "model_usage",
    "model_change",
    "service_tier_change",
    "thinking_level_change",
    "mode_change",
    "title",
    "title_change",
    "label",
    "credential_pin",
    "ttsr_injection",
}

# An extension's injected context: it reaches the model, but nobody typed it.
INJECTED_TYPES = {"custom_message"}

# A compaction, a branch summary or a `/clear` replaces earlier conversation in the model's context.
SUMMARY_TYPES = {"compaction", "branch_summary", "reset_boundary"}

# Entries that carry conversation and so decide whether a session has branched.
CONVERSATION_TYPES = {"message", "custom_message", "compaction", "branch_summary"}

# `message.role` values the reader dispatches on. Anything else inside a message entry, such as a
# user's `!cmd` execution, is counted as an unknown nested type rather than vanishing.
HANDLED_ROLES = {"user", "developer", "assistant", "toolResult"}
ASSISTANT_BLOCK_TYPES = {"text", "thinking", "redactedThinking", "toolCall"}

# Tools whose operand is a single file in `arguments.path`, so a repeat touch is a countable signal.
FILE_TOOLS = {"read", "edit", "write"}

# A subagent's transcript sits in a directory named after its parent session's file stem:
# `2026-01-02T03-04-05-678Z_00000000-0000-7000-8000-000000000001/<AgentId>.jsonl`.
_SESSION_STEM = re.compile(r"\d{4}-\d{2}-\d{2}T[\d-]+Z_[0-9a-f-]{36}")


def _text_of(content: Any) -> str:
    """Flatten message content to text: a bare string, or the `text` of each block."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict) and isinstance(block.get("text"), str):
                parts.append(block["text"])
            elif isinstance(block, str):
                parts.append(block)
        return "\n".join(parts)
    if isinstance(content, dict) and isinstance(content.get("text"), str):
        return str(content["text"])
    return ""


def _is_injected_user(message: dict[str, Any]) -> bool:
    """A `user` message the harness generated rather than a person typing.

    omp records who initiated each message in `attribution`. A queued `steering` message is
    still typed by a person, so it stays a user turn.
    """
    return (
        message.get("attribution") == "agent"
        or message.get("synthetic") is True
        or isinstance(message.get("parentIrc"), dict)
    )


def _file_target(name: str, tool_input: dict[str, Any]) -> str | None:
    """The file a file tool touches. A harness address such as `skill://x` is not a file."""
    path = tool_input.get("path")
    if name in FILE_TOOLS and isinstance(path, str) and "://" not in path:
        return path
    return None


def _emit_assistant(
    message: dict[str, Any],
    ts: str | None,
    seq: int,
    skill_names: frozenset[str],
    roots: Roots,
    acct: Accounting,
) -> list[Event]:
    content = message.get("content")
    if not isinstance(content, list):
        acct.invalid("omp.assistant.content")
        return []

    events: list[Event] = []
    for block in content:
        if not isinstance(block, dict):
            acct.invalid("omp.assistant.block")
            continue
        block_type = block.get("type")
        if block_type not in ASSISTANT_BLOCK_TYPES:
            acct.unknown_nested_type("omp.assistant.block", str(block_type))
        if block_type == "text":
            text = _text_of(block)
            if text:
                events.append(Event(seq=seq + len(events), kind=Kind.ASSISTANT, text=text, ts=ts))
        elif block_type == "toolCall":
            name = str(block.get("name") or "unknown")
            tool_input = block.get("arguments")
            tool_input = tool_input if isinstance(tool_input, dict) else {}
            arguments = json.dumps(tool_input, sort_keys=True)
            address = tool_input.get("path") if name == "read" else None
            skill = skill_from_url(address) if isinstance(address, str) else None
            if not skill:
                # A deployed SKILL.md read by path has been used as much as one read by address.
                skill = first_skill(arguments, skill_names, roots)
            call_id = block.get("id")
            events.append(
                Event(
                    seq=seq + len(events),
                    kind=Kind.SKILL_LOAD if skill else Kind.TOOL_CALL,
                    text=arguments,
                    ts=ts,
                    name=name,
                    target=_file_target(name, tool_input),
                    skill=skill,
                    call_id=call_id if isinstance(call_id, str) else None,
                )
            )
    return events


def _emit_message(
    message: dict[str, Any],
    ts: str | None,
    seq: int,
    skill_names: frozenset[str],
    roots: Roots,
    acct: Accounting,
) -> list[Event]:
    """The events one `message` entry emits, dispositioning it in `acct` as it goes."""
    role = message.get("role")
    if role not in HANDLED_ROLES:
        acct.unknown_nested_type("omp.message", str(role))
        return []
    if role == "developer" or (role == "user" and _is_injected_user(message)):
        acct.ignored(f"{role}:injected")
        return []
    if role == "user":
        acct.inspected()
        text = _text_of(message.get("content"))
        return [Event(seq=seq, kind=Kind.USER, text=text, ts=ts)] if text else []
    if role == "assistant":
        acct.inspected()
        return _emit_assistant(message, ts, seq, skill_names, roots, acct)

    acct.inspected()
    call_id = message.get("toolCallId")
    return [
        Event(
            seq=seq,
            kind=Kind.TOOL_RESULT,
            text=_text_of(message.get("content")),
            ts=ts,
            is_error=message.get("isError") is True,
            call_id=call_id if isinstance(call_id, str) else None,
        )
    ]


def read_session(
    path: Path,
    skill_names: frozenset[str] = frozenset(),
    roots: Roots | None = None,
) -> Session | None:
    """Parse one omp session file into the harness-neutral stream.

    A session that branched is read in file order, branches included, and its extra branches
    are counted under `invalid_shape["omp.branch"]` so `completeness.clean` says the stream is
    not one conversation.

    Args:
        path: The `<stamp>_<uuid>.jsonl` file to read.
        skill_names: Names skill detection may match; an empty set disables detection.
        roots: Where a matched path may legitimately resolve. Unconfigured roots leave every
            match UNRESOLVED rather than guessing.

    Returns:
        The parsed session, or None for a subagent transcript or an unreadable file. Both are
        ordinary input, so neither raises.
    """
    if any(_SESSION_STEM.fullmatch(part) for part in path.parts[:-1]):
        return None
    try:
        # The format is UTF-8 JSONL regardless of the locale this runs under, so the encoding
        # is stated rather than inherited. `errors="replace"` keeps one bad byte from costing
        # the whole session, and `unparseable` below counts whatever that breaks.
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None

    roots = roots or Roots()
    events: list[Event] = []
    session_id = path.stem
    cwd: str | None = None
    seq = 0
    acct = Accounting()
    seen_header = False
    # Conversation entries already hanging off a parent, to see a second one branch it. An
    # entry carrying `activeLeafId` was written off the active branch and is not a branch.
    children: set[str] = set()

    for line in raw.splitlines():
        acct.record()
        try:
            record = json.loads(line)
        except (json.JSONDecodeError, ValueError):
            acct.bad_line()
            continue
        if not isinstance(record, dict):
            acct.bad_line()
            continue

        record_type = record.get("type")
        ts = record.get("timestamp") if isinstance(record.get("timestamp"), str) else None

        if record_type == "session":
            acct.ignored("session")
            if not seen_header:
                seen_header = True
                if isinstance(record.get("id"), str):
                    session_id = record["id"]
                if isinstance(record.get("cwd"), str):
                    cwd = record["cwd"]
            continue
        if record_type == "session_init":
            # Only a subagent's transcript opens with its brief and system prompt.
            return None
        if record_type in IGNORED_TYPES:
            acct.ignored(str(record_type))
            continue

        parent = record.get("parentId")
        if record_type in CONVERSATION_TYPES and isinstance(parent, str) and "activeLeafId" not in record:
            if parent in children:
                acct.invalid("omp.branch")
            children.add(parent)

        if record_type in SUMMARY_TYPES:
            # The conversation was replaced here, so events either side of this point were never
            # in one context together.
            acct.compaction()
            acct.ignored(str(record_type))
        elif record_type in INJECTED_TYPES:
            acct.ignored(str(record_type))
        elif record_type == "message":
            message = record.get("message")
            if not isinstance(message, dict):
                acct.invalid("omp.message")
                continue
            new = _emit_message(message, ts, seq, skill_names, roots, acct)
            events.extend(new)
            seq += len(new)
        else:
            acct.unknown_outer(str(record_type))

    acct.emitted(len(events))
    session = Session(
        session_id=session_id,
        harness="omp",
        cwd=cwd,
        raw_bytes=len(raw.encode()),
        events=tuple(events),
        completeness=acct.freeze(),
    )
    return attrs.evolve(session, skill_observations=observe(session, skill_names, roots))
