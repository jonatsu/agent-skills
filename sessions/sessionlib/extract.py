"""Write the artifacts a judging step consumes.

Two shapes, and neither carries a score. This component's whole contribution is evidence a
judge cannot invent: counts over the complete session, and an excerpt whose omissions
declare themselves. Labels, grades and suggestions belong to a later step that has to cite
these metric ids to say anything at all.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import attrs

from sessionlib.events import Kind, Session
from sessionlib.metrics import compute
from sessionlib.private_files import make_private_dir, write_private_text
from sessionlib.selection import TOOL_TEXT_CAP, Excerpt, select

# Chosen with `sessions measure` on real sessions. Dropping the neighbours (window=0) loses more
# than half of the kept events and saves little text, so that context is close to free.
# threshold=3 is the point where an ordinary two-pass edit stops being flagged as repetition.
DEFAULT_WINDOW = 1
DEFAULT_REPEAT_THRESHOLD = 3

# The judging step reads a session alongside two rubrics and must batch several per pass, so
# the target is set from what a judge can hold rather than from what a session happens to be.
# Without a budget, a long session gives an excerpt that is hard to read alone and impossible to
# batch. Zero disables the ladder.
DEFAULT_BUDGET_BYTES = 40_000


@attrs.frozen
class ExtractConfig:
    window: int = DEFAULT_WINDOW
    repeat_threshold: int = DEFAULT_REPEAT_THRESHOLD
    tool_text_cap: int = TOOL_TEXT_CAP
    budget_bytes: int = DEFAULT_BUDGET_BYTES


def render_excerpt(excerpt: Excerpt) -> list[str]:
    """Interleave kept events and gap markers in stream order.

    A gap is emitted as a line of its own so the reader meets the omission where it happened
    rather than in a footnote, and every line carries its `seq` so a claim about the excerpt
    can be checked against the source file.
    """
    lines: list[str] = []
    gaps = {gap.start_seq: gap for gap in excerpt.gaps}
    pending = sorted(gaps)

    for event in excerpt.events:
        while pending and pending[0] < event.seq:
            lines.append(gaps[pending.pop(0)].render())
        # A Codex skill load is an ordinary `exec` call whose arguments happen to name a
        # SKILL.md, so the tool name alone would hide it. Name the skill instead: whether a
        # skill fired is the question this whole tool exists to answer.
        is_load = event.kind is Kind.SKILL_LOAD
        label = f"skill:{event.skill}" if is_load else event.name or event.kind.value
        prefix = f"[{event.seq}] {label}"
        if event.target:
            prefix += f" {event.target}"
        if event.is_error:
            prefix += " (error)"
        lines.append(f"{prefix}: {event.text}")

    for start in pending:
        lines.append(gaps[start].render())
    return lines


def session_document(session: Session, repo: str, config: ExtractConfig) -> dict[str, object]:
    """Everything a judge is given about one session, and no verdict about it.

    Args:
        session: A fully parsed stream, including its parse accounting.
        repo: The repository the session ran in, resolved by the caller — this module does
            not touch the filesystem to attribute a session.
        config: Selection settings, recorded alongside the excerpt they produced.

    Returns:
        A JSON-serialisable document: identity, completeness, metric values keyed by metric
        id, the selection settings, and the excerpt.
    """
    metrics = compute(session)
    excerpt = select(
        session,
        window=config.window,
        repeat_threshold=config.repeat_threshold,
        tool_text_cap=config.tool_text_cap,
        budget_bytes=config.budget_bytes or None,
    )
    completeness = session.completeness
    return {
        "session_id": session.session_id,
        "harness": session.harness,
        "repo": repo,
        "cwd": session.cwd,
        "error_fidelity": metrics.error_fidelity,
        # What the reader could not use, travelling with what it could. A judge reading a
        # thin session needs to know whether it was quiet or badly parsed, and a consumer
        # that must fail closed needs `clean` rather than a re-read of the source.
        "completeness": {
            "records_total": completeness.records_total,
            "records_inspected": completeness.records_inspected,
            "events_emitted": completeness.events_emitted,
            "unknown_outer_types": completeness.unknown_outer_types,
            "unknown_nested_types": completeness.unknown_nested_types,
            "invalid_shape": completeness.invalid_shape,
            "unparseable": completeness.unparseable,
            "compaction_events": completeness.compaction_events,
            "clean": completeness.clean,
        },
        "metrics": metrics.values,
        "extraction": {
            "window": config.window,
            "repeat_threshold": config.repeat_threshold,
            "tool_text_cap": config.tool_text_cap,
            "events_total": len(session.events),
            "events_kept": len(excerpt.events),
            "gaps": len(excerpt.gaps),
            "anchors": excerpt.anchor_count,
            "truncated_events": excerpt.truncated_events,
            "excerpt_bytes": excerpt.text_bytes(),
            # What the ladder cost, in the same document as what it produced. A judge reading
            # a thin excerpt needs to know whether the session was quiet or whether its text
            # was cut, and `exceeded` marks the session the budget could not serve at all —
            # which is the one worth reading whole.
            "degradation": (attrs.asdict(excerpt.degradation) if excerpt.degradation else None),
        },
        "excerpt": render_excerpt(excerpt),
    }


def write(
    documents: list[dict[str, object]],
    out_dir: Path,
    config: ExtractConfig,
) -> Path:
    """Write per-session documents and an index, owner-readable only.

    Session history is the most sensitive material on the machine and these are derived from
    it, so the permissions are set here rather than left to the process umask.

    Args:
        documents: One `session_document` result per session, written in the order given.
        out_dir: Created if absent. Everything is written under it and nowhere else.
        config: Recorded in the index, so a reader can tell which settings produced these.

    Returns:
        The path of the index, whose parent is the directory everything was written to.
    """
    make_private_dir(out_dir)
    sessions_dir = out_dir / "sessions"
    make_private_dir(sessions_dir)

    by_repo: Counter[str] = Counter()
    by_harness: Counter[str] = Counter()
    for document in documents:
        by_repo[str(document["repo"])] += 1
        by_harness[str(document["harness"])] += 1
        path = sessions_dir / f"{document['session_id']}.json"
        write_private_text(path, json.dumps(document, indent=2))

    index = {
        "sessions": len(documents),
        "by_repo": dict(sorted(by_repo.items(), key=lambda kv: (-kv[1], kv[0]))),
        "by_harness": dict(by_harness),
        "extraction": attrs.asdict(config),
        "entries": [
            {
                "session_id": document["session_id"],
                "harness": document["harness"],
                "repo": document["repo"],
                "error_fidelity": document["error_fidelity"],
            }
            for document in documents
        ],
    }
    index_path = out_dir / "index.json"
    write_private_text(index_path, json.dumps(index, indent=2))
    return index_path
