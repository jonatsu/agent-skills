"""Reader for Codex rollout files.

One JSON record per line under ``$CODEX_HOME/sessions/**/rollout-*.jsonl``.

Two things differ from the Claude side and neither is cosmetic:

**Skill use is readable only from tool-call arguments.** Codex injects the entire installed
skill catalogue into every session preamble, so the raw session text names every skill that
exists on the machine, also in sessions that used no skill at all. Matching against session text would
report total skill coverage, always.

**There is no error flag.** Claude Code marks a failed tool result explicitly; here it has to
be inferred from output text, which is a weaker measurement. The difference travels with the
data as ``Session.error_fidelity`` rather than being averaged away.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import attrs

from sessionlib.completeness import Accounting
from sessionlib.detect import observe
from sessionlib.events import (
    CallClass,
    CommandExecution,
    Event,
    Kind,
    Origin,
    Session,
    SkillServerLoad,
)
from sessionlib.skillref import Roots, first_skill

# Outer record types carrying no behavioural signal, each checked in real rollouts before
# being listed: per-turn token accounting, the turn's cwd and workspace
# roots, the injected instruction-file snapshot, and a single `trigger_turn` flag.
#
# `world_state` holds the whole injected AGENTS.md text. It is the largest single thing the
# reader declines, and declining it is the point: it is what the client pushed in, not what
# the agent did.
IGNORED_RECORD_TYPES = {
    "token_usage_record",
    "turn_context",
    "world_state",
    "inter_agent_communication_metadata",
}

TOOL_CALL_TYPES = {"function_call", "custom_tool_call", "local_shell_call"}
TOOL_OUTPUT_TYPES = {"function_call_output", "custom_tool_call_output"}

# `response_item` payload types the reader recognises. Anything else inside one is counted as
# an unknown nested type rather than disappearing inside a record scored as consumed.
#
# `agent_message` is recognised and deliberately not emitted. It is the envelope Codex wraps
# around inter-agent dispatch, and the dispatch itself already appears as a `spawn_agent` or
# `send_message` tool call, one for each `agent_message`. Emitting it would double `tools.total`, the same
# trap `CommandExecution` carries. Its text is machine routing rather than model prose, and
# part of its content is encrypted, so it would not survive as evidence either way.
#
# `additional_tools` and `configuration_update` are the client telling the model which tools and
# reasoning settings it has. Neither carries anything the agent did.
HANDLED_PAYLOAD_TYPES = (
    TOOL_CALL_TYPES
    | TOOL_OUTPUT_TYPES
    | {"message", "reasoning", "agent_message", "additional_tools", "configuration_update"}
)

# The tool name that an MCP skill server loads one skill with.
SKILL_SERVER_TOOL = "load_skill"

# Substrings that mark a failed tool result when no flag is available. Deliberately narrow:
# a false positive inflates the error count, which is a metric a judge is asked to cite.
ERROR_MARKERS = ("traceback (most recent call last)", "command failed", "error:", "fatal:")

# How much of a tool result to scan for those markers. A failure announces itself at the top
# of the output; scanning a multi-megabyte body would cost the whole corpus a pass to find
# the word "error:" quoted somewhere in a file the command happened to print.
ERROR_SCAN_CHARS = 2000

# Codex delivers its own preamble as `user` messages: instruction files, the environment
# block, the plugin catalogue, the skills catalogue. The injected AGENTS.md alone
# can run to tens of kilobytes, and counting it as a human turn both inflates `turns.user`
# and dominates the excerpt budget with text nobody typed.
#
# Matched as a prefix on the stripped message, not as a substring: a user who quotes
# `<environment_context>` while asking about it is still a user.
INJECTED_PREFIXES = (
    "<environment_context>",
    "<recommended_plugins>",
    "<skills_instructions>",
    "<user_instructions>",
    "<INSTRUCTIONS>",
    "# AGENTS.md instructions",
)


def _is_injected(text: str) -> bool:
    stripped = text.lstrip()
    return any(stripped.startswith(prefix) for prefix in INJECTED_PREFIXES)


# Codex injects the repository's instruction file as a user message with this heading.
INSTRUCTIONS_PREFIX = "# AGENTS.md instructions"

# Context mode's call classes and Markdown reads. Codex reads files through shell commands, so a
# call reads a Markdown path when the command segment leading up to the path holds a reading
# verb, or an `rg` with a `^` pattern. The verb rule exists because a path merely passed to a
# command, as in `pre-commit run --files x.md`, is not a read. A call searches when its
# arguments hold a search or listing command anywhere.
_MD_PATH = re.compile(r"""(?<![\w/.-])((?:/|\.{0,2}/)?[\w.@+-]+(?:/[\w.@+-]+)*\.md)\b""")
_READ_VERB = re.compile(r"""\b(cat|sed|head|tail|nl|bat|less|awk)\b|\brg\b[^;|&]*['"]\^['"]""")
_SEGMENT_START = re.compile(r"""[;|&\n]|cmd:\s*["']|"cmd"\s*:\s*["']""")
_SEARCH_COMMAND = re.compile(r"\b(rg|fd|find|grep|ls|tree|git ls-files|git grep)\b")


def _doc_reads(arguments: str) -> tuple[str, ...]:
    """Context mode: the Markdown paths a call's arguments read, as written in the call."""
    flat = arguments.replace("\\n", "\n").replace('\\"', '"')
    found: list[str] = []
    for match in _MD_PATH.finditer(flat):
        starts = [start.end() for start in _SEGMENT_START.finditer(flat, 0, match.start())]
        segment = flat[(starts[-1] if starts else 0) : match.start()]
        if _READ_VERB.search(segment):
            found.append(match.group(1))
    return tuple(found)


def _call_class(arguments: str) -> CallClass:
    return CallClass.SEARCH if _SEARCH_COMMAND.search(arguments) else CallClass.OTHER


@attrs.frozen
class _Identity:
    """What a rollout's `session_meta` record says about the thread."""

    session_id: str | None
    cwd: str | None
    is_subagent: bool
    is_guardian: bool


def _session_identity(payload: dict[str, Any], *, context: bool) -> _Identity:
    """Read a thread's identity. Context mode also counts a `thread_spawn` source a subagent."""
    source = payload.get("source")
    source_text = json.dumps(source)
    is_subagent = payload.get("thread_source") == "subagent" or (isinstance(source, dict) and "subagent" in source)
    if context:
        is_subagent = is_subagent or "thread_spawn" in source_text
    session_id = next((payload[key] for key in ("id", "session_id") if isinstance(payload.get(key), str)), None)
    cwd = payload.get("cwd")
    return _Identity(
        session_id=session_id,
        cwd=cwd if isinstance(cwd, str) else None,
        is_subagent=is_subagent,
        is_guardian="guardian" in source_text,
    )


def _message_event(role: object, text: str, ts: str | None, seq: int, *, context: bool) -> Event | None:
    """The event one message emits, or None for a message the mode does not keep."""
    if role == "assistant":
        return Event(seq=seq, kind=Kind.ASSISTANT, text=text, ts=ts)
    if role == "user" and not _is_injected(text):
        return Event(seq=seq, kind=Kind.USER, text=text, ts=ts)
    if not context or role not in ("user", "developer"):
        return None
    is_instructions = role == "user" and text.lstrip().startswith(INSTRUCTIONS_PREFIX)
    origin = Origin.INSTRUCTIONS if is_instructions else Origin.INJECTED
    return Event(seq=seq, kind=Kind.CONTEXT, text=text, ts=ts, origin=origin)


def _output_text(output: Any, *, context: bool) -> str:
    """A tool output's text. Context mode joins a block list's text, as the model saw it."""
    if isinstance(output, str):
        return output
    if context and isinstance(output, list):
        return "\n".join(
            _output_text(block.get("text") or block.get("output") or "", context=True)
            if isinstance(block, dict)
            else str(block)
            for block in output
        )
    return json.dumps(output, sort_keys=True)


def _text_of(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict):
                text = block.get("text")
                if isinstance(text, str):
                    parts.append(text)
            elif isinstance(block, str):
                parts.append(block)
        return "\n".join(parts)
    return ""


def _looks_like_an_error(output: str) -> bool:
    head = output[:ERROR_SCAN_CHARS].lower()
    return any(marker in head for marker in ERROR_MARKERS)


def _parsed_reads(item: dict[str, Any]) -> tuple[dict[str, str], ...]:
    """Codex's own classification of the command, where it supplies one.

    `parsed_cmd` entries look like ``{"type": "read", "path": "...", "name": "..."}``. Only
    entries carrying both a type and a path are kept: a classification without an operand
    settles nothing that the argv does not already say.
    """
    parsed = item.get("parsed_cmd")
    if not isinstance(parsed, list):
        return ()
    out: list[dict[str, str]] = []
    for entry in parsed:
        if not isinstance(entry, dict):
            continue
        kind = entry.get("type")
        path = entry.get("path")
        if isinstance(kind, str) and isinstance(path, str):
            out.append({"type": kind, "path": path})
    return tuple(out)


def _command_execution(item: dict[str, Any], seq: int, ts: str | None) -> CommandExecution | None:
    """Lift one `CommandExecution` item, or None if it carries no usable command."""
    command = item.get("command")
    if isinstance(command, list):
        argv = tuple(str(part) for part in command)
    elif isinstance(command, str):
        argv = (command,)
    else:
        return None
    exit_code = item.get("exit_code")
    status = item.get("status")
    output = item.get("aggregated_output") or item.get("stdout") or ""
    return CommandExecution(
        seq=seq,
        argv=argv,
        exit_code=exit_code if isinstance(exit_code, int) else None,
        status=status if isinstance(status, str) else None,
        parsed=_parsed_reads(item),
        ts=ts,
        output_bytes=len(output.encode()) if isinstance(output, str) else 0,
    )


def _skill_server_load(item: dict[str, Any], seq: int) -> SkillServerLoad | None:
    """Lift one `McpToolCall` item that asked a skill server for a skill, or None."""
    arguments = item.get("arguments")
    skill = arguments.get("name") if isinstance(arguments, dict) else None
    if item.get("tool") != SKILL_SERVER_TOOL or not isinstance(skill, str) or not skill:
        return None
    status = item.get("status")
    return SkillServerLoad(
        seq=seq,
        skill=skill,
        succeeded={"completed": True, "failed": False}.get(str(status)),
    )


def read_session(
    path: Path,
    skill_names: frozenset[str] = frozenset(),
    roots: Roots | None = None,
    *,
    context: bool = False,
) -> Session | None:
    """Parse one rollout into the harness-neutral stream.

    Args:
        path: The `rollout-*.jsonl` file to read.
        skill_names: Names skill detection may match; an empty set disables detection.
        roots: Where a matched path may legitimately resolve. Unconfigured roots leave every
            match UNRESOLVED rather than guessing.
        context: Keep everything that reached the model's context, for `first_reads`: subagent
            threads, marked `is_subagent`; injected user and developer messages as CONTEXT
            events; and each tool call's class and Markdown reads. Guardian threads, which
            review another thread's actions, are dropped. Off by default, so every metric
            built before this mode reads exactly what it always read.

    Returns:
        The parsed session, or None for a subagent thread outside context mode, a guardian
        thread in it, or an unreadable file. All are ordinary input, so none raises.
    """
    try:
        # The format is UTF-8 JSONL regardless of the locale this runs under, so the encoding
        # is stated rather than inherited. `errors="replace"` keeps one bad byte from costing
        # the whole rollout, and `unparseable` below counts whatever that breaks.
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None

    roots = roots or Roots()
    events: list[Event] = []
    executions: list[CommandExecution] = []
    server_loads: list[SkillServerLoad] = []
    session_id = path.stem
    cwd: str | None = None
    seq = 0
    acct = Accounting()
    is_subagent = False
    seen_meta = False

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
        payload = record.get("payload")
        if not isinstance(payload, dict):
            acct.invalid("codex.payload")
            continue

        ts = record.get("timestamp") if isinstance(record.get("timestamp"), str) else None
        record_type = record.get("type")

        if record_type in IGNORED_RECORD_TYPES:
            acct.ignored(str(record_type))
            continue

        if record_type == "compacted":
            # The conversation was replaced by a summary. Events either side of this point
            # were never in one context together, so continuity cannot be assumed.
            acct.compaction()
            acct.ignored("compacted")
            continue

        if record_type == "event_msg":
            acct.ignored("event_msg")
            # Not part of the behavioural stream — emitting these would double `tools.total`,
            # since the same command already appears as a `custom_tool_call`. Captured
            # because `CommandExecution` carries the argv, exit code and `parsed_cmd` that
            # the wrapper envelope drops, and skill detection has no other source for them.
            if payload.get("type") == "item_completed":
                item = payload.get("item")
                if isinstance(item, dict) and item.get("type") == "CommandExecution":
                    execution = _command_execution(item, len(executions), ts)
                    if execution is not None:
                        executions.append(execution)
                    else:
                        acct.invalid("codex.command_execution")
                elif isinstance(item, dict) and item.get("type") == "McpToolCall":
                    load = _skill_server_load(item, len(server_loads))
                    if load is not None:
                        server_loads.append(load)
            continue

        if record_type == "session_meta":
            acct.ignored("session_meta")
            if context and seen_meta:
                # A subagent rollout repeats its parent's `session_meta` after its own, as
                # part of the history it inherits. The first record is the thread's own identity. The default mode
                # never gets here for those rollouts: it drops them at their first record.
                continue
            seen_meta = True
            identity = _session_identity(payload, context=context)
            if identity.is_subagent and not context:
                return None
            if context and identity.is_guardian:
                return None
            is_subagent = identity.is_subagent
            session_id = identity.session_id or session_id
            cwd = identity.cwd or cwd
            continue

        if record_type != "response_item":
            acct.unknown_outer(str(record_type))
            continue

        acct.inspected()
        payload_type = payload.get("type")
        if payload_type not in HANDLED_PAYLOAD_TYPES:
            acct.unknown_nested_type("codex.response_item", str(payload_type))
        if payload_type == "message":
            role = payload.get("role")
            text = _text_of(payload.get("content"))
            if not text:
                continue
            event = _message_event(role, text, ts, seq, context=context)
            if event is not None:
                events.append(event)
                seq += 1
        elif payload_type in TOOL_CALL_TYPES:
            name = str(payload.get("name") or payload_type)
            raw_arguments = payload.get("arguments") or payload.get("input") or ""
            arguments = raw_arguments if isinstance(raw_arguments, str) else json.dumps(raw_arguments, sort_keys=True)
            skill = first_skill(arguments, skill_names, roots)
            call_id = payload.get("call_id")
            call_class: CallClass | None = None
            doc_reads: tuple[str, ...] = ()
            # `local_shell_call` carries a structured action rather than a command string, and
            # its output arrives as a type the reader does not pair, so it stays unclassified.
            if context and payload_type != "local_shell_call":
                # Read from the arguments as written: sorting the keys can move a path into a
                # different command segment, which changes what the verb rule sees.
                written = raw_arguments if isinstance(raw_arguments, str) else json.dumps(raw_arguments)
                doc_reads = _doc_reads(written)
                call_class = _call_class(written)
            events.append(
                Event(
                    seq=seq,
                    kind=Kind.SKILL_LOAD if skill else Kind.TOOL_CALL,
                    text=arguments,
                    ts=ts,
                    name=name,
                    skill=skill,
                    call_id=call_id if isinstance(call_id, str) else None,
                    call_class=call_class,
                    doc_reads=doc_reads,
                )
            )
            seq += 1
        elif payload_type in TOOL_OUTPUT_TYPES:
            output = _output_text(payload.get("output") or "", context=context)
            call_id = payload.get("call_id")
            events.append(
                Event(
                    seq=seq,
                    kind=Kind.TOOL_RESULT,
                    text=output,
                    ts=ts,
                    is_error=_looks_like_an_error(output),
                    call_id=call_id if isinstance(call_id, str) else None,
                )
            )
            seq += 1

    acct.emitted(len(events))
    session = Session(
        session_id=session_id,
        harness="codex",
        cwd=cwd,
        raw_bytes=len(raw.encode()),
        events=tuple(events),
        completeness=acct.freeze(),
        command_executions=tuple(executions),
        skill_server_loads=tuple(server_loads),
        is_subagent=context and is_subagent,
    )
    return attrs.evolve(session, skill_observations=observe(session, skill_names, roots))
