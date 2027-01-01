"""Graded skill observations: what was witnessed, and nothing stronger.

The tests that matter here are the ones asserting a *refusal* — that an unknown outcome does
not become success, that one operand does not borrow another's result, that a clean exit
does not imply delivery. Those are the properties a later optimisation will quietly break.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from sessionlib.detect import observe
from sessionlib.events import CommandExecution, Event, Kind, Session
from sessionlib.skillref import Delivery, Operation, Outcome, Roots, deployed_prefixes

ROOTS = Roots(deployed=deployed_prefixes([Path("/d/skills")]))
NAMES = frozenset({"grilling", "handoff"})


def session(
    events: tuple[Event, ...] = (),
    executions: tuple[CommandExecution, ...] = (),
) -> Session:
    return Session(
        session_id="s",
        harness="codex",
        cwd=None,
        raw_bytes=0,
        events=events,
        command_executions=executions,
    )


def execution(
    cmd: str,
    *,
    exit_code: int | None,
    output_bytes: int,
    parsed: tuple[dict[str, str], ...] = (),
) -> CommandExecution:
    """One Codex command, with the outcome fields keyword-only.

    Positionally they read as `0, 0, []`, and which zero is the exit code and which the byte
    count is exactly the distinction half of these tests turn on. The call site has to say.
    """
    return CommandExecution(
        seq=0,
        argv=("/bin/bash", "-lc", cmd),
        exit_code=exit_code,
        status="completed",
        parsed=parsed,
        output_bytes=output_bytes,
    )


def test_a_clean_exit_with_no_output_did_not_deliver() -> None:
    """`head -n 0 SKILL.md` exits 0 and delivers nothing. Verified against a real file.

    This is why delivery and outcome are separate fields: a rule keyed on exit status would
    call this a successful load.
    """
    ex = execution(
        "head -n 0 /d/skills/grilling/SKILL.md",
        exit_code=0,
        output_bytes=0,
        parsed=({"type": "read", "path": "/d/skills/grilling/SKILL.md"},),
    )
    found = observe(session(executions=(ex,)), NAMES, ROOTS)
    assert found[0].outcome is Outcome.SUCCEEDED
    assert found[0].delivery is Delivery.NONE
    assert not found[0].credits_coverage


def test_a_failing_command_can_still_have_delivered() -> None:
    """`sed -n '1p;2q1' SKILL.md` exits 1 having printed a line. Verified against a real file.

    Partial delivery is exposure even when execution failed, so a non-zero exit must not be
    read as "nothing got out".
    """
    ex = execution(
        "sed -n '1p;2q1' /d/skills/grilling/SKILL.md",
        exit_code=1,
        output_bytes=120,
        parsed=({"type": "read", "path": "/d/skills/grilling/SKILL.md"},),
    )
    found = observe(session(executions=(ex,)), NAMES, ROOTS)
    assert found[0].outcome is Outcome.FAILED
    assert found[0].delivery is Delivery.DELIVERED


def test_an_unattributed_read_is_an_attempt_even_though_it_is_not_witnessed_delivery() -> None:
    """The two thresholds must disagree exactly here, or coverage measures the wrong thing.

    A command reading several files cannot attribute its one output stream, so no operand
    reaches `credits_coverage`. Codex reaches skills through `cat` and batches operands, Claude
    through a typed single-operand read that always resolves, so grading coverage strictly
    compared the harnesses' shells rather than their skill use.
    """
    ex = execution(
        "cat /d/skills/grilling/SKILL.md /d/skills/handoff/SKILL.md",
        exit_code=0,
        output_bytes=5000,
        parsed=(
            {"type": "read", "path": "/d/skills/grilling/SKILL.md"},
            {"type": "read", "path": "/d/skills/handoff/SKILL.md"},
        ),
    )
    found = observe(session(executions=(ex,)), NAMES, ROOTS)
    assert not any(o.credits_coverage for o in found)
    assert all(o.attempted_use for o in found)


def test_a_clean_exit_with_no_output_is_not_even_an_attempt() -> None:
    """`Delivery.NONE` is evidence that nothing arrived, not an absence of evidence.

    The optimistic threshold must not swallow this case, or `head -n 0 SKILL.md` would count
    as using the skill.
    """
    ex = execution(
        "head -n 0 /d/skills/grilling/SKILL.md",
        exit_code=0,
        output_bytes=0,
        parsed=({"type": "read", "path": "/d/skills/grilling/SKILL.md"},),
    )
    found = observe(session(executions=(ex,)), NAMES, ROOTS)
    assert not found[0].credits_coverage
    assert not found[0].attempted_use


def test_a_bare_reference_is_not_an_attempt_under_either_threshold() -> None:
    """Naming a path is not reading it. Relaxing delivery must not relax the operation."""
    ex = execution("grep -r /d/skills/grilling/SKILL.md .", exit_code=0, output_bytes=900)
    found = observe(session(executions=(ex,)), NAMES, ROOTS)
    assert found[0].operation is Operation.REFERENCE
    assert not found[0].credits_coverage
    assert not found[0].attempted_use


def test_one_operand_never_borrows_another_s_result() -> None:
    """A command reading two files reports one output stream.

    Attributing that stream to either read would invent evidence, so both stay unknown.
    """
    ex = execution(
        "cat /d/skills/grilling/SKILL.md /d/skills/handoff/SKILL.md",
        exit_code=0,
        output_bytes=5000,
        parsed=(
            {"type": "read", "path": "/d/skills/grilling/SKILL.md"},
            {"type": "read", "path": "/d/skills/handoff/SKILL.md"},
        ),
    )
    found = observe(session(executions=(ex,)), NAMES, ROOTS)
    assert len(found) == 2
    assert {o.delivery for o in found} == {Delivery.UNKNOWN}
    assert not any(o.credits_coverage for o in found)


def test_a_missing_exit_code_stays_unknown_rather_than_succeeding() -> None:
    """Absence of an error is not evidence of success.

    Promoting unknown to succeeded is how the Codex side would manufacture evidence it does
    not have, since it has no error flag to read.
    """
    ex = execution(
        "cat /d/skills/grilling/SKILL.md",
        exit_code=None,
        output_bytes=900,
        parsed=({"type": "read", "path": "/d/skills/grilling/SKILL.md"},),
    )
    found = observe(session(executions=(ex,)), NAMES, ROOTS)
    assert found[0].outcome is Outcome.UNKNOWN


def test_an_unclassified_read_is_an_attempt_but_never_witnessed_delivery() -> None:
    """No `parsed_cmd` means Codex did not classify the command, not that nothing was read.

    The command itself shows the attempt. It cannot show what arrived, so the strict property
    that a contamination check uses must still refuse it.
    """
    ex = execution("cat /d/skills/grilling/SKILL.md | head", exit_code=0, output_bytes=900)
    found = observe(session(executions=(ex,)), NAMES, ROOTS)
    assert found[0].operation is Operation.READ
    assert found[0].delivery is Delivery.UNKNOWN
    assert found[0].attempted_use
    assert not found[0].credits_coverage


def test_a_native_invocation_with_a_successful_result_credits_coverage() -> None:
    """Claude's `Skill` call is the client's own load signal and carries no path."""
    call = Event(
        seq=0,
        kind=Kind.SKILL_LOAD,
        text=json.dumps({"skill": "grilling"}),
        name="Skill",
        skill="grilling",
        call_id="tu_1",
    )
    result = Event(seq=1, kind=Kind.TOOL_RESULT, text="ok", call_id="tu_1", is_error=False)
    found = observe(session(events=(call, result)), NAMES, ROOTS)
    assert found[0].operation is Operation.INVOCATION
    assert found[0].delivery is Delivery.DELIVERED
    assert found[0].credits_coverage


def test_a_native_invocation_that_errored_delivered_nothing() -> None:
    call = Event(
        seq=0,
        kind=Kind.SKILL_LOAD,
        text=json.dumps({"skill": "grilling"}),
        name="Skill",
        skill="grilling",
        call_id="tu_1",
    )
    result = Event(seq=1, kind=Kind.TOOL_RESULT, text="no such skill", call_id="tu_1", is_error=True)
    found = observe(session(events=(call, result)), NAMES, ROOTS)
    assert found[0].delivery is Delivery.NONE
    assert not found[0].credits_coverage


def test_an_unpaired_invocation_is_unknown_not_delivered() -> None:
    """A truncated or interrupted session is ordinary input, not an error.

    The invocation was still requested, so the operation stands; only its result is missing.
    """
    call = Event(
        seq=0,
        kind=Kind.SKILL_LOAD,
        text=json.dumps({"skill": "grilling"}),
        name="Skill",
        skill="grilling",
        call_id="tu_missing",
    )
    found = observe(session(events=(call,)), NAMES, ROOTS)
    assert found[0].operation is Operation.INVOCATION
    assert found[0].delivery is Delivery.UNKNOWN
    assert not found[0].credits_coverage


def test_a_claude_typed_read_of_a_deployed_skill_credits_coverage() -> None:
    """Claude's tools are typed, so `file_path` is structured evidence like `parsed_cmd`.

    Without this a Claude read of a deployed SKILL.md degrades to a bare reference and stops
    counting, leaving Claude detected only by the `Skill` tool and Codex only by the path —
    the per-harness asymmetry the shared detector exists to prevent.
    """
    call = Event(
        seq=0,
        kind=Kind.SKILL_LOAD,
        text=json.dumps({"file_path": "/d/skills/grilling/SKILL.md"}),
        name="Read",
        target="/d/skills/grilling/SKILL.md",
        call_id="tu_1",
    )
    result = Event(seq=1, kind=Kind.TOOL_RESULT, text="# Grilling", call_id="tu_1")
    found = observe(session(events=(call, result)), NAMES, ROOTS)
    assert found[0].operation is Operation.READ
    assert found[0].delivery is Delivery.DELIVERED
    assert found[0].credits_coverage


def test_a_typed_read_that_returned_nothing_did_not_deliver() -> None:
    call = Event(
        seq=0,
        kind=Kind.TOOL_CALL,
        text=json.dumps({"file_path": "/d/skills/grilling/SKILL.md"}),
        name="Read",
        target="/d/skills/grilling/SKILL.md",
        call_id="tu_1",
    )
    result = Event(seq=1, kind=Kind.TOOL_RESULT, text="", call_id="tu_1")
    found = observe(session(events=(call, result)), NAMES, ROOTS)
    assert found[0].delivery is Delivery.NONE
    assert not found[0].credits_coverage


def test_a_typed_read_outside_a_known_root_yields_nothing() -> None:
    """Repository source is not a deployed root, so reading it is working on the skill."""
    call = Event(
        seq=0,
        kind=Kind.TOOL_CALL,
        text=json.dumps({"file_path": "/repo/skills/shared/grilling/SKILL.md"}),
        name="Read",
        target="/repo/skills/shared/grilling/SKILL.md",
        call_id="tu_1",
    )
    result = Event(seq=1, kind=Kind.TOOL_RESULT, text="# Grilling", call_id="tu_1")
    assert observe(session(events=(call, result)), NAMES, ROOTS) == ()


@pytest.mark.parametrize(
    ("command", "parsed"),
    [
        ("cat /d/skills/grilling/SKILL.md", ()),
        ("sed -n '1,40p' /d/skills/grilling/SKILL.md", ()),
        ("cd /w && ls; cat /d/skills/grilling/SKILL.md", ()),
        ("cat /d/skills/grilling/SKILL.md 2>/dev/null", ()),
        (
            "cat /w/README.md && cat /d/skills/grilling/SKILL.md",
            ({"type": "read", "path": "/w/README.md"},),
        ),
    ],
)
def test_a_read_codex_left_unclassified_is_an_attempt_only(command: str, parsed: tuple[dict[str, str], ...]) -> None:
    ex = execution(command, exit_code=0, output_bytes=900, parsed=parsed)
    found = observe(session(executions=(ex,)), NAMES, ROOTS)
    assert [(o.skill, o.attempted_use, o.credits_coverage) for o in found] == [("grilling", True, False)]


@pytest.mark.parametrize(
    ("command", "output_bytes"),
    [
        ("sed -i 's/a/b/' /d/skills/grilling/SKILL.md", 900),
        ("sed -Ei 's/a/b/' /d/skills/grilling/SKILL.md", 900),
        ("awk -i inplace '1' /d/skills/grilling/SKILL.md", 900),
        ("cat /w/draft.md > /d/skills/grilling/SKILL.md", 900),
        ("cat /w/draft.md 1> /d/skills/grilling/SKILL.md", 900),
        ("rg -n topic /d/skills/grilling/SKILL.md", 900),
        ("cat /d/skills/grilling/SKILL.md", 0),
    ],
)
def test_editing_searching_or_printing_nothing_is_not_an_inferred_use(command: str, output_bytes: int) -> None:
    ex = execution(command, exit_code=0, output_bytes=output_bytes)
    found = observe(session(executions=(ex,)), NAMES, ROOTS)
    assert not any(o.attempted_use for o in found)


@pytest.mark.parametrize(
    "parsed",
    [(), ({"type": "read", "path": "/d/skills/retired/SKILL.md"},)],
    ids=["unclassified", "classified"],
)
def test_a_skill_no_longer_installed_still_counts_when_its_skill_file_is_read(
    parsed: tuple[dict[str, str], ...],
) -> None:
    ex = execution("cat /d/skills/retired/SKILL.md", exit_code=0, output_bytes=900, parsed=parsed)
    found = observe(session(executions=(ex,)), NAMES, ROOTS)
    assert [(o.skill, o.attempted_use) for o in found] == [("retired", True)]


def test_a_path_spelled_from_the_home_directory_is_the_same_skill() -> None:
    """A shell command may write `~` where the configured root holds the full path."""
    roots = Roots(deployed=deployed_prefixes([Path.home() / "agent" / "skills"]))
    ex = execution("cat ~/agent/skills/grilling/SKILL.md", exit_code=0, output_bytes=900)
    found = observe(session(executions=(ex,)), NAMES, roots)
    assert [(o.skill, o.attempted_use) for o in found] == [("grilling", True)]


def test_another_file_in_an_unknown_folder_is_not_a_skill() -> None:
    ex = execution("cat /d/skills/retired/notes.md", exit_code=0, output_bytes=900)
    assert observe(session(executions=(ex,)), NAMES, ROOTS) == ()
