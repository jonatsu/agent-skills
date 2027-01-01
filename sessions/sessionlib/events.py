"""The harness-neutral event stream every reader produces and everything else consumes.

Both session formats reduce to this shape before any metric or excerpt logic runs, so a
harness difference lives in one reader rather than spreading through the tool.
"""

from __future__ import annotations

import enum

import attrs

from sessionlib.completeness import Completeness
from sessionlib.skillref import SkillObservation


class Kind(enum.StrEnum):
    """What a stream event is. `skill_load` is a tool call, counted separately."""

    USER = "user"
    ASSISTANT = "assistant"
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"
    SKILL_LOAD = "skill_load"
    # Text that reached the model's context without a person typing it or a tool returning
    # it: an injected reminder, a compaction summary, a harness's instruction-file snapshot.
    # Readers emit it only in context mode, so no metric built before that mode sees it.
    CONTEXT = "context"


class Origin(enum.StrEnum):
    """Where a CONTEXT event came from."""

    INJECTED = "injected"
    SUMMARY = "summary"
    # A harness's own snapshot of the repository's instruction file, as Codex injects it.
    INSTRUCTIONS = "instructions"


class CallClass(enum.StrEnum):
    """What a tool call does to the agent's knowledge of the tree, as its harness's reader judges it.

    Each reader applies its own harness's rule, so the same command can classify differently
    across harnesses. `first_reads` reports that as provenance rather than reconciling it.
    Reading a document is not a class: it is the call's `doc_reads`, because whether a read
    counts depends on the filesystem, which no reader looks at.
    """

    SEARCH = "search"
    VCS = "vcs"
    OTHER = "other"


@attrs.frozen
class Event:
    """One moment in a session.

    `seq` is assigned once, over the whole stream, before any selection happens. It is what
    lets a metric and an excerpt line name the same moment, and what makes an omission
    marker checkable against the source.
    """

    seq: int
    kind: Kind
    text: str
    ts: str | None = None
    name: str | None = None
    target: str | None = None
    is_error: bool = False
    skill: str | None = None
    # Links a call to the result that answers it. Claude echoes `tool_use.id` as
    # `tool_result.tool_use_id`; Codex carries `call_id` on both sides. An unpaired call is
    # ordinary — a truncated or interrupted session is normal input — so this is optional
    # and its absence means "no result found", never an error.
    call_id: str | None = None
    # Context mode only. `origin` says where a CONTEXT event came from. `call_class` and
    # `doc_reads` describe a tool call: its class, and the Markdown paths it reads, as named
    # in the call and not yet resolved against any directory.
    origin: Origin | None = None
    call_class: CallClass | None = None
    doc_reads: tuple[str, ...] = ()


@attrs.frozen
class CommandExecution:
    """One shell command Codex ran, with the outcome the wrapper envelope does not keep.

    Codex records these as `event_msg` → `item_completed` → `CommandExecution`, separately
    from the `custom_tool_call` that requested them. One call can wrap several commands, and
    its outer result need not carry their individual statuses — but each of these does.

    **No identifier links one back to its call.** They are `exec-<uuid>` while calls are
    `call_<id>`, so correlation would have to be positional. It does not need to be: each
    record already carries its own argv and exit code, so it is a complete operand on its
    own, which is the unit skill detection needs.

    `parsed_cmd` is Codex's own classification of the command — `{type, path}` for a
    recognised read. It is a platform-internal field with no stability guarantee, so its
    absence is normal and means *unknown*, never *not a read*.
    """

    seq: int
    argv: tuple[str, ...]
    exit_code: int | None
    status: str | None
    parsed: tuple[dict[str, str], ...] = ()
    ts: str | None = None
    # Size only, never the bytes: a session's outputs run to megabytes and nothing here
    # needs to read them. Non-zero says the command produced something, which is the
    # difference between `head -n 0` exiting clean and an actual read.
    output_bytes: int = 0


@attrs.frozen
class SkillServerLoad:
    """One skill Codex asked an MCP skill server for, by name.

    Recorded as `item_completed` → `McpToolCall`. Like a command execution it carries no
    identifier that links it to its call, and needs none: it holds its own name and status.
    """

    seq: int
    skill: str
    # None when the record names neither success nor failure.
    succeeded: bool | None


@attrs.frozen
class Session:
    """One session's full event stream plus the identity needed to attribute it."""

    session_id: str
    harness: str
    cwd: str | None
    raw_bytes: int
    events: tuple[Event, ...]
    completeness: Completeness = attrs.field(factory=Completeness)
    command_executions: tuple[CommandExecution, ...] = ()
    skill_server_loads: tuple[SkillServerLoad, ...] = ()
    skill_observations: tuple[SkillObservation, ...] = ()
    # Context mode keeps subagent transcripts that the default mode drops, and marks them.
    is_subagent: bool = False

    @property
    def error_fidelity(self) -> str:
        """How `is_error` was determined, which is not the same measurement per harness.

        Claude Code and Oh-My-Pi record an explicit flag, each its own: omp's also fires when its
        permission layer blocks a call. Codex has none and the reader infers it from output
        text. Mixing them into one average is the defect this tool exists to avoid, so the
        provenance travels with the data, and `harness` says whose flag it is.
        """
        return "flag" if self.harness in ("claude", "omp") else "inferred"
