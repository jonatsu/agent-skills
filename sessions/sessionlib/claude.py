"""Reader for Claude Code session files.

One JSON record per line under ``$CLAUDE_CONFIG_DIR/projects/<slug>/<session-id>.jsonl``.

The trap this reader exists to encode: **tool results arrive as records of type ``user``**,
so the record's role does not tell you a human spoke. The content shape does — a bare
string or a ``text`` block is a person, a ``tool_result`` block is not.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import attrs

from sessionlib.completeness import Accounting
from sessionlib.detect import observe
from sessionlib.events import CallClass, Event, Kind, Origin, Session
from sessionlib.skillref import Roots, first_skill

# Tools whose operand is a single file, so a repeat touch is a countable signal.
FILE_TOOLS = {"Read", "Edit", "Write", "NotebookEdit", "MultiEdit"}

# Record types carrying no behavioral signal: UI state, titles, queue bookkeeping.
#
# `system` is here for its ordinary contents, but one subtype is not bookkeeping: a
# `compact_boundary` marks the point where the conversation was replaced by a summary, and
# it is counted before this set applies.
# Every type here was checked in real sessions before being listed: each
# carries accounting, UI state, or file-backup bookkeeping, and none carries behaviour this
# tool measures. An edit appears in the stream as a tool call, so the file-history records
# duplicate it; cost and token totals are real data but not behaviour.
#
# `relocated` is the one worth knowing about. It records a mid-session working-directory
# change, and repository attribution takes the first `cwd` a session reports, so a session
# that moved is attributed to where it started. Ignoring the record does not cause that; it
# is where the evidence for fixing it would come from.
IGNORED_TYPES = {
    "attachment",
    "system",
    "permission-mode",
    "mode",
    "ai-title",
    "last-prompt",
    "queue-operation",
    "atis-latch",
    "file-history-snapshot",
    "file-history-delta",
    "worktree-state",
    "relocated",
    "agent-name",
    "custom-title",
    "cost-state",
    # The `api-request` family is the client's
    # own copy of what it sent: routing, request shapes, and messages the stream already holds.
    # `call-started` repeats a `tool_use` block by id. The rest is
    # account, pull request, tool list, and session-link bookkeeping.
    "api-request",
    "api-request-blob",
    "api-request-route",
    "api-request-shape",
    "call-started",
    "continued-in",
    "pr-link",
    "session-owner",
    "tools-used",
}

# Content-block types the reader dispatches on. Anything else inside an accepted record is
# counted as an unknown nested type rather than vanishing.
USER_BLOCK_TYPES = {"text", "tool_result"}
ASSISTANT_BLOCK_TYPES = {"text", "tool_use"}

# Machine-generated text the client delivers as a record of type `user`. Counting these as human
# turns inflates `turns.user`, and because every user turn is an excerpt anchor whose text is
# never capped, it also parks text nobody typed in an excerpt built to hold what a person said —
# the same defect `isCompactSummary` carried, arriving through a different shape.
#
# A slash command contributes three of them: the caveat, the `<command-name>` block, and the
# `<local-command-stdout>` that follows. Task notifications and system reminders are injected
# rather than typed.
#
# Matched as a prefix on the stripped text, never as a substring: a user asking about
# `<system-reminder>` is still a user.
# A loaded skill's body arrives the same way, as a user-role message carrying the whole
# SKILL.md. Such turns are few but long, and user turns are anchors whose text is never capped, so
# most of an excerpt's highest-priority content could be skill text that nobody typed.
#
# Dropping it costs no detection. A skill load is recognised from the `Skill` tool call and
# from graded path observations, neither of which reads this message.
INJECTED_PREFIXES = (
    "<local-command-caveat>",
    "<command-name>",
    "<local-command-stdout>",
    "<task-notification>",
    "<system-reminder>",
    "Base directory for this skill:",
)

# Context mode's call classes. A Bash command searches when any of its segments starts with a
# listing or search command, and touches version control when a segment starts with `git`.
# Segments split on the shell's command separators, command substitution, and loop bodies.
_BASH_SEGMENT_SPLIT = re.compile(r"&&|\|\||;|\||\n|\$\(|\bdo\b")
_BASH_SEARCH_SEGMENT = re.compile(r"^\s*(rg|fd|find|grep|git grep|git ls-files|ls|tree)\b")
_SEARCH_TOOLS = {"Grep", "Glob"}


def _classify_call(name: str, tool_input: dict[str, Any]) -> tuple[CallClass, tuple[str, ...]]:
    """Context mode: what one tool call does, and the Markdown paths it reads."""
    if name in _SEARCH_TOOLS:
        return CallClass.SEARCH, ()
    if name == "Bash":
        command = tool_input.get("command")
        segments = _BASH_SEGMENT_SPLIT.split(command) if isinstance(command, str) else []
        if any(_BASH_SEARCH_SEGMENT.match(segment) for segment in segments):
            return CallClass.SEARCH, ()
        if "git" in ((segment.split() or [""])[0] for segment in segments):
            return CallClass.VCS, ()
        return CallClass.OTHER, ()
    file_path = tool_input.get("file_path")
    if name == "Read" and isinstance(file_path, str) and file_path.endswith(".md"):
        return CallClass.OTHER, (file_path,)
    return CallClass.OTHER, ()


def _text_of_nested(content: Any) -> str:
    """Context mode: flatten a tool result whole, including blocks nested under `content`.

    The default reader keeps only top-level `text` blocks, which is enough for its metrics.
    A path that a tool result names inside a nested block was still in the model's context,
    and context mode exists to answer where a path was visible.
    """
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            _text_of_nested(item.get("text") or item.get("content") or "") if isinstance(item, dict) else str(item)
            for item in content
        )
    return ""


def _text_of(content: Any) -> str:
    """Flatten a content value to text, tolerating every shape seen in the wild."""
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
    if isinstance(content, dict):
        text = content.get("text")
        if isinstance(text, str):
            return text
    return ""


def _is_compact_summary(record: dict[str, Any]) -> bool:
    """A machine-written summary the format flags, arriving as a record of type ``user``.

    After a compaction Claude Code replaces the earlier conversation with a summary and
    writes it back as a user turn. Counting it as one inflates `turns.user`, and because
    every user turn is an excerpt anchor whose text is never capped, it also parks tens of
    kilobytes nobody typed in an excerpt built to hold what a person said.

    Excluding a record the format itself marks as machine-generated is normalization, not
    interpretation — the reader is not deciding what the summary means, only declining to
    call it a human turn.
    """
    return record.get("isCompactSummary") is True


def _is_injected_user(record: dict[str, Any]) -> bool:
    """A `user` record the client generated rather than a person typing.

    Decided at record level, before the record is counted as inspected, because an injected
    record is dispositioned as ignored rather than consumed — the same placement the compaction
    summary needs, and for the same accounting reason.

    A tool-result record flattens to empty text here, since its payload sits under `content`
    rather than `text`, so it can never match a prefix and take this branch.
    """
    text = _text_of(record.get("message", {}).get("content"))
    stripped = text.lstrip()
    return any(stripped.startswith(prefix) for prefix in INJECTED_PREFIXES)


def _emit_user(
    record: dict[str, Any],
    ts: str | None,
    seq: int,
    acct: Accounting,
    *,
    context: bool = False,
    origin: Origin | None = None,
) -> list[Event]:
    """User records carry either a human turn or a tool result, never both.

    In context mode a record nobody typed still emits its text, as CONTEXT with `origin`,
    and a tool result keeps its nested blocks.
    """
    content = record.get("message", {}).get("content")
    text_kind = Kind.CONTEXT if origin else Kind.USER
    if isinstance(content, str):
        return [Event(seq=seq, kind=text_kind, text=content, ts=ts, origin=origin)]

    events: list[Event] = []
    if not isinstance(content, list):
        acct.invalid("claude.user.content")
        return events
    for block in content:
        if not isinstance(block, dict):
            acct.invalid("claude.user.block")
            continue
        block_type = block.get("type")
        if block_type == "text":
            events.append(
                Event(
                    seq=seq + len(events),
                    kind=text_kind,
                    text=_text_of(block),
                    ts=ts,
                    origin=origin,
                )
            )
        elif block_type == "tool_result":
            use_id = block.get("tool_use_id")
            result_content = block.get("content")
            events.append(
                Event(
                    seq=seq + len(events),
                    kind=Kind.TOOL_RESULT,
                    text=(_text_of_nested(result_content) if context else _text_of(result_content)),
                    ts=ts,
                    is_error=bool(block.get("is_error")),
                    call_id=use_id if isinstance(use_id, str) else None,
                )
            )
        elif block_type not in USER_BLOCK_TYPES:
            acct.unknown_nested_type("claude.user.block", str(block_type))
    return events


def _emit_assistant(
    record: dict[str, Any],
    ts: str | None,
    seq: int,
    skill_names: frozenset[str],
    roots: Roots,
    acct: Accounting,
    *,
    context: bool = False,
) -> list[Event]:
    content = record.get("message", {}).get("content")
    if not isinstance(content, list):
        acct.invalid("claude.assistant.content")
        return []

    events: list[Event] = []
    for block in content:
        if not isinstance(block, dict):
            acct.invalid("claude.assistant.block")
            continue
        block_type = block.get("type")
        if block_type not in ASSISTANT_BLOCK_TYPES and block_type != "thinking":
            acct.unknown_nested_type("claude.assistant.block", str(block_type))
        if block_type == "text":
            events.append(Event(seq=seq + len(events), kind=Kind.ASSISTANT, text=_text_of(block), ts=ts))
        elif block_type == "tool_use":
            name = str(block.get("name") or "unknown")
            tool_input = block.get("input")
            tool_input = tool_input if isinstance(tool_input, dict) else {}
            arguments = json.dumps(tool_input, sort_keys=True)
            skill = tool_input.get("skill") if name == "Skill" else None
            if not skill:
                # An agent that reads a SKILL.md directly has used the skill just as much as
                # one that called the Skill tool. Without this, Claude is detected only by
                # the tool and Codex only by the path, and a per-harness comparison would be
                # measuring the detectors rather than the behaviour.
                skill = first_skill(arguments, skill_names, roots)
            target = tool_input.get("file_path") if name in FILE_TOOLS else None
            block_id = block.get("id")
            call_class, doc_reads = _classify_call(name, tool_input) if context else (None, ())
            events.append(
                Event(
                    seq=seq + len(events),
                    kind=Kind.SKILL_LOAD if skill else Kind.TOOL_CALL,
                    text=arguments,
                    ts=ts,
                    name=name,
                    target=str(target) if isinstance(target, str) else None,
                    skill=str(skill) if isinstance(skill, str) else None,
                    call_id=block_id if isinstance(block_id, str) else None,
                    call_class=call_class,
                    doc_reads=doc_reads,
                )
            )
    return events


def read_session(
    path: Path,
    skill_names: frozenset[str] = frozenset(),
    roots: Roots | None = None,
    *,
    context: bool = False,
) -> Session | None:
    """Parse one session file into the harness-neutral stream.

    Subagents are excluded here rather than by the caller's glob: the ``isSidechain`` flag
    survives a directory-layout change, and the layout has already moved once.

    Args:
        path: The `<session-id>.jsonl` file to read.
        skill_names: Names skill detection may match; an empty set disables detection.
        roots: Where a matched path may legitimately resolve. Unconfigured roots leave every
            match UNRESOLVED rather than guessing.
        context: Keep everything that reached the model's context, for `first_reads`: subagent
            transcripts, marked `is_subagent`; injected, `isMeta` and summary records as CONTEXT
            events; and each tool call's class and Markdown reads. Off by default, so every
            metric built before this mode reads exactly what it always read.

    Returns:
        The parsed session, or None for a subagent transcript outside context mode or an
        unreadable file. Both are ordinary input, so neither raises.
    """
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
    # Subagent transcripts live under a `subagents/` directory as well as carrying the flag.
    is_subagent = "subagents" in path.parts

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
        if record.get("isSidechain") is True:
            if not context:
                return None
            is_subagent = True

        record_type = record.get("type")
        if record_type == "system" and record.get("subtype") == "compact_boundary":
            # Counted before IGNORED_TYPES drops it: the conversation was replaced here, so
            # events before and after this point were never in one context together.
            acct.compaction()
        if record_type in IGNORED_TYPES:
            acct.ignored(str(record_type))
            continue
        if cwd is None and isinstance(record.get("cwd"), str):
            cwd = record["cwd"]
        if isinstance(record.get("sessionId"), str):
            session_id = record["sessionId"]

        ts = record.get("timestamp") if isinstance(record.get("timestamp"), str) else None
        if record_type == "user":
            origin: Origin | None = None
            if _is_compact_summary(record):
                # Not counted as a compaction: the `compact_boundary` record above already
                # counted this one, and a summary is its consequence rather than a second
                # event. Counting both reported six compactions for three.
                if not context:
                    acct.ignored("user:compact-summary")
                    continue
                origin = Origin.SUMMARY
            elif _is_injected_user(record) or (context and record.get("isMeta") is True):
                if not context:
                    acct.ignored("user:injected")
                    continue
                origin = Origin.INJECTED
            acct.inspected()
            new = _emit_user(record, ts, seq, acct, context=context, origin=origin)
        elif record_type == "assistant":
            acct.inspected()
            new = _emit_assistant(record, ts, seq, skill_names, roots, acct, context=context)
        else:
            acct.unknown_outer(str(record_type))
            continue
        events.extend(new)
        seq += len(new)

    acct.emitted(len(events))
    session = Session(
        session_id=session_id,
        harness="claude",
        cwd=cwd,
        raw_bytes=len(raw.encode()),
        events=tuple(events),
        completeness=acct.freeze(),
        is_subagent=context and is_subagent,
    )
    return attrs.evolve(session, skill_observations=observe(session, skill_names, roots))
