"""Building skill observations from a parsed session.

A post-pass rather than reader code, because pairing a call to its result is trivial once
the whole stream exists and awkward while streaming it. Both harnesses run the same
function, so a per-harness comparison measures behaviour rather than two detectors.

**What this refuses to do is as important as what it does.** It reports the strongest
*witnessed* signal and stops. It never promotes an unknown outcome to success because no
error marker was found, never lets one operand borrow another's result, and never decides
whether an attempt is acceptable — that belongs to a consumer holding the case and the
manifest.
"""

from __future__ import annotations

import json
import re

import attrs

from sessionlib.events import CommandExecution, Event, Kind, Session, SkillServerLoad
from sessionlib.skillref import (
    Delivery,
    Fidelity,
    Operation,
    Outcome,
    RootKind,
    Roots,
    SkillObservation,
    observe_arguments,
    observe_path,
    skill_from_url,
)


def _results_by_call(events: tuple[Event, ...]) -> dict[str, Event]:
    return {e.call_id: e for e in events if e.kind is Kind.TOOL_RESULT and e.call_id}


def _native_invocation(event: Event, result: Event | None) -> SkillObservation | None:
    """Claude's `Skill` tool call: the harness's own load signal, and it carries no path.

    Takes no `Roots`, unlike every other observer here, because there is no path to classify.
    Provenance comes from the installed-skill set instead, and treating that as DEPLOYED is
    the whole meaning of a native invocation: the client loaded an installed skill.
    """
    if event.name != "Skill":
        return None
    try:
        payload = json.loads(event.text)
    except (json.JSONDecodeError, ValueError):
        return None
    skill = payload.get("skill") if isinstance(payload, dict) else None
    if not isinstance(skill, str) or not skill:
        return None

    if result is None:
        delivery, outcome = Delivery.UNKNOWN, Outcome.UNKNOWN
    elif result.is_error:
        delivery, outcome = Delivery.NONE, Outcome.FAILED
    else:
        delivery, outcome = Delivery.DELIVERED, Outcome.SUCCEEDED
    return SkillObservation(
        skill=skill,
        operation=Operation.INVOCATION,
        delivery=delivery,
        outcome=outcome,
        # Claude records an explicit `is_error` flag, so the outcome is read rather than
        # guessed. This is the one place either harness offers that.
        fidelity=Fidelity.STRUCTURED if result is not None else Fidelity.INFERRED,
        seq=event.seq,
        root_kind=RootKind.DEPLOYED,
    )


def _native_skill_read(event: Event, result: Event | None) -> SkillObservation | None:
    """Oh-My-Pi's `read` of a `skill://<name>` address: its own skill-load signal.

    Like Claude's `Skill` call there is no path to classify, because the harness resolves the
    name against the skills it has installed. Unlike it, the call is an ordinary file read, so
    the operation is READ. Any file under the skill counts, a reference as well as the
    SKILL.md: both reach the model only through the harness's skill resolver.
    """
    if event.name != "read":
        return None
    try:
        payload = json.loads(event.text)
    except (json.JSONDecodeError, ValueError):
        return None
    address = payload.get("path") if isinstance(payload, dict) else None
    skill = skill_from_url(address) if isinstance(address, str) else None
    if skill is None:
        return None

    if result is None:
        delivery, outcome = Delivery.UNKNOWN, Outcome.UNKNOWN
    elif result.is_error:
        delivery, outcome = Delivery.NONE, Outcome.FAILED
    else:
        delivery = Delivery.DELIVERED if result.text else Delivery.NONE
        outcome = Outcome.SUCCEEDED
    return SkillObservation(
        skill=skill,
        operation=Operation.READ,
        delivery=delivery,
        outcome=outcome,
        # Oh-My-Pi records an explicit `isError` flag, so the outcome is read, not guessed.
        fidelity=Fidelity.STRUCTURED if result is not None else Fidelity.INFERRED,
        seq=event.seq,
        root_kind=RootKind.DEPLOYED,
    )


def _typed_read(
    event: Event,
    skill_names: frozenset[str],
    roots: Roots,
    result: Event | None,
) -> SkillObservation | None:
    """A Claude file tool whose operand is a skill path.

    Claude needs no command parser: its tools are typed, so `Read` carries `file_path` as a
    structured parameter. That makes this the same quality of evidence as Codex's
    `parsed_cmd`, and without it a Claude read of a deployed SKILL.md would degrade to a
    bare reference and stop crediting coverage — detecting Claude by the `Skill` tool alone
    and Codex by the path, which is the per-harness asymmetry this tool exists to avoid.
    """
    if not event.target:
        return None
    if result is None:
        delivery, outcome = Delivery.UNKNOWN, Outcome.UNKNOWN
    elif result.is_error:
        delivery, outcome = Delivery.NONE, Outcome.FAILED
    else:
        # Claude's tool result carries the file's content, so an empty body after a clean
        # result is the `head -n 0` case: the read succeeded and delivered nothing.
        delivery = Delivery.DELIVERED if result.text else Delivery.NONE
        outcome = Outcome.SUCCEEDED
    return observe_path(
        event.target,
        skill_names,
        roots,
        seq=event.seq,
        operation=Operation.READ,
        delivery=delivery,
        outcome=outcome,
        fidelity=Fidelity.STRUCTURED if result is not None else Fidelity.INFERRED,
    )


def _from_server_load(load: SkillServerLoad) -> SkillObservation:
    """A skill fetched by name from a skill server: as explicit as Claude's `Skill` call."""
    delivery, outcome = {
        True: (Delivery.DELIVERED, Outcome.SUCCEEDED),
        False: (Delivery.NONE, Outcome.FAILED),
        None: (Delivery.UNKNOWN, Outcome.UNKNOWN),
    }[load.succeeded]
    return SkillObservation(
        skill=load.skill,
        operation=Operation.INVOCATION,
        delivery=delivery,
        outcome=outcome,
        fidelity=Fidelity.STRUCTURED,
        seq=load.seq,
        root_kind=RootKind.DEPLOYED,
    )


# Commands that print a file they are given. Short on purpose: it covers how Codex really opens
# skills, and a command outside it stays a reference.
_PRINTING_COMMANDS = {"awk", "bat", "cat", "head", "less", "nl", "sed", "tail"}
_COMMAND_SEPARATOR = re.compile(r"&&|\|\||[;|&\n]")
# Standard output only: `2>/dev/null` says nothing about where the printed text goes.
_OUTPUT_REDIRECT = re.compile(r"(?<![2-9])>")
# `sed -i`, `sed -Ei`, `sed --in-place`, and `awk -i inplace` change the file instead.
_EDITING_COMMANDS = {"awk", "sed"}
_IN_PLACE_OPTION = re.compile(r"-[nErsuz]*i|--in-place")


def _command_text(argv: tuple[str, ...]) -> str:
    """The shell text of a command, without the `bash -lc` around it."""
    if len(argv) == 3 and argv[1] in ("-c", "-lc"):
        return argv[2]
    return " ".join(argv)


def _printed_operands(command: str) -> str:
    """The parts of a command that name a file to print, one per line.

    Separators inside quotes split too. That can only lose a read, because the fragment after
    one would have to start with a printing command to gain it.
    """
    parts: list[str] = []
    for segment in _COMMAND_SEPARATOR.split(command):
        words = segment.split()
        if not words or words[0] not in _PRINTING_COMMANDS:
            continue
        if words[0] in _EDITING_COMMANDS and any(map(_IN_PLACE_OPTION.match, words)):
            continue
        parts.append(_OUTPUT_REDIRECT.split(segment)[0])
    return "\n".join(parts)


def _inferred_reads(
    execution: CommandExecution,
    outcome: Outcome,
    skill_names: frozenset[str],
    roots: Roots,
) -> tuple[SkillObservation, ...]:
    """Skills a printing command names, for the reads Codex's own classification misses.

    Codex gives up on a whole command when one part of it is unfamiliar, so a `cat` of a skill
    followed by anything else often arrives unclassified. The command alone shows the attempt,
    never the delivery: that stays unknown, or none when the command printed nothing. So an
    inferred read can count as attempted use, and can never satisfy `credits_coverage`.
    """
    delivery = Delivery.UNKNOWN if execution.output_bytes else Delivery.NONE
    mentioned = observe_arguments(
        _printed_operands(_command_text(execution.argv)), skill_names, roots, seq=execution.seq
    )
    return tuple(attrs.evolve(o, operation=Operation.READ, delivery=delivery, outcome=outcome) for o in mentioned)


def _from_execution(
    execution: CommandExecution,
    skill_names: frozenset[str],
    roots: Roots,
) -> tuple[SkillObservation, ...]:
    """Observations from one Codex command, using Codex's own classification where it has one.

    `parsed_cmd` resolves the operand path directly, which beats parsing the argv here: it
    names every operand of a compound command. Its absence means *unknown*, never *not a read*, so the
    skills it leaves out are looked for by `_inferred_reads`, at a weaker grade.

    **Exit status does not establish delivery.** `head -n 0 f` exits 0 having delivered
    nothing; `sed -n '1p;2q1' f` exits 1 having delivered a line. Delivery is read from
    whether output was produced, and the outcome is kept separately.
    """
    if execution.exit_code is None:
        outcome = Outcome.UNKNOWN
    elif execution.exit_code == 0:
        outcome = Outcome.SUCCEEDED
    else:
        outcome = Outcome.FAILED

    found: list[SkillObservation] = []
    reads = [entry for entry in execution.parsed if entry.get("type") == "read"]
    if reads:
        for index, entry in enumerate(reads):
            # Output is per-command, not per-operand: a command reading two files reports one
            # stream, so a delivered read among several cannot be attributed to one of them.
            delivery = Delivery.UNKNOWN
            if len(reads) == 1:
                delivery = Delivery.DELIVERED if execution.output_bytes > 0 else Delivery.NONE
            observation = observe_path(
                entry["path"],
                skill_names,
                roots,
                seq=execution.seq,
                operand_index=index,
                operation=Operation.READ,
                delivery=delivery,
                outcome=outcome,
                fidelity=Fidelity.STRUCTURED,
            )
            if observation is not None:
                found.append(observation)

    classified = {o.skill for o in found}
    for inferred in _inferred_reads(execution, outcome, skill_names, roots):
        if inferred.skill not in classified:
            found.append(attrs.evolve(inferred, operand_index=len(reads) + inferred.operand_index))
    if found:
        return tuple(found)

    # No usable classification: the path may still name a skill, but nothing establishes that
    # a read was attempted, so it stays a reference with an unknown delivery.
    return observe_arguments(" ".join(execution.argv), skill_names, roots, seq=execution.seq)


def observe(session: Session, skill_names: frozenset[str], roots: Roots) -> tuple[SkillObservation, ...]:
    """Every skill observation in one session.

    Args:
        session: A fully parsed stream. Runs as a post-pass, so both readers share it.
        skill_names: Names detection may match; an empty set yields no observations, which is
            not the same answer as "nothing matched".
        roots: Where a matched path may legitimately resolve.

    Returns:
        Observations ordered by stream position, then operand, then skill — a total order, so
        two runs over the same history agree.
    """
    if not skill_names:
        return ()
    results = _results_by_call(session.events)
    found: list[SkillObservation] = []

    for event in session.events:
        if event.kind not in (Kind.TOOL_CALL, Kind.SKILL_LOAD):
            continue
        result = results.get(event.call_id) if event.call_id else None
        native = _native_invocation(event, result) or _native_skill_read(event, result)
        if native is not None:
            found.append(native)
            continue
        typed = _typed_read(event, skill_names, roots, result)
        if typed is not None:
            found.append(typed)
            continue
        found.extend(observe_arguments(event.text, skill_names, roots, seq=event.seq))

    for execution in session.command_executions:
        found.extend(_from_execution(execution, skill_names, roots))

    found.extend(_from_server_load(load) for load in session.skill_server_loads)

    return tuple(sorted(found, key=lambda o: (o.seq, o.operand_index, o.skill)))
