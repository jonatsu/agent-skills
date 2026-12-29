"""Read case files and say which cases can run."""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import attrs
from jsonschema import Draft202012Validator

from skill_checks.eval_cases import load_schema
from skill_evals.errors import UsageError
from skill_evals.skills import Skill

LOADING = "loading"
RESULT = "result"

# A run contract's `brief` quotes the sentences a run gets after the prompt, behind these words.
BRIEF_MARKER = "these sentences:"

# Project files that configure the agent itself. A fixture holding one would change the skills the run sees or
# widen what Claude Code lets the run do.
# promptfoo renders these in a prompt, or loads a file or package instead of sending the text.
TEMPLATE_MARKS = ("{{", "{%", "{#")
REFERENCE_PREFIXES = ("file://", "package:")

AGENT_CONFIGURATION = (
    ".claude/settings.json",
    ".claude/settings.local.json",
    ".claude/skills",
    ".agents",
    ".codex",
    ".mcp.json",
)


@attrs.frozen
class Case:
    """One case, with what its file says about running it."""

    id: str
    prompt: str
    fixture: Path | None
    should_trigger: bool | None = None
    outcomes: tuple[str, ...] = ()
    planted: str | None = None
    grading: str | None = None
    skill_arm_only: bool = False
    supply_skill_path: bool = False
    unsupported: str | None = None
    note: str | None = None


def case_files(skill: Skill, chosen: Path | None) -> list[Path]:
    if chosen is not None:
        return [chosen]
    return sorted((skill.path / "evals").glob("*.json"))


def load_cases(files: Sequence[Path], test: str, wanted: Sequence[str]) -> list[Case]:
    """Return the cases of one test kind from the given files, limited to `wanted` ids when any are given."""
    if not files:
        raise UsageError("no case file: the skill has no evals/*.json, so pass one with --cases")
    validator = Draft202012Validator(load_schema())
    cases: list[Case] = []
    for file in files:
        try:
            document = json.loads(file.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
            raise UsageError(f"cannot read the case file {file}: {error}") from error
        for problem in validator.iter_errors(document):
            where = "/".join(str(part) for part in problem.absolute_path) or "the top level"
            raise UsageError(f"{file} does not match the case schema at {where}: {problem.message[:200]}")
        for raw in document["cases"]:
            is_loading = "should_trigger" in raw
            if is_loading == (test == LOADING):
                cases.append(_case(raw, document["run_contract"], file))
    identifiers = [case.id for case in cases]
    repeated = sorted({identifier for identifier in identifiers if identifiers.count(identifier) > 1})
    if repeated:
        raise UsageError(f"case ids used in more than one file: {', '.join(repeated)}; pick one file with --cases")
    unknown = sorted(set(wanted) - set(identifiers))
    if unknown:
        known = ", ".join(identifiers) or "none"
        raise UsageError(f"no {test} case named {', '.join(unknown)}; the {test} cases are: {known}")
    selected = [case for case in cases if not wanted or case.id in wanted]
    if not selected:
        raise UsageError(f"the case files hold no {test} case")
    return selected


def _case(raw: dict[str, Any], contract: dict[str, Any], file: Path) -> Case:
    fixture = (file.parent / raw["fixture"]).resolve() if "fixture" in raw else None
    prompt: str = raw["prompt"]
    unsupported = _unsupported_reason(raw, fixture, file)
    note = None
    brief = contract.get("brief")
    if "should_trigger" not in raw and isinstance(brief, str):
        _, marker, sentences = brief.partition(BRIEF_MARKER)
        if marker:
            prompt = f"{prompt}\n\n{sentences.strip()}"
        else:
            unsupported = unsupported or f"its run contract has a brief without {BRIEF_MARKER!r}"
    if "required_inputs" in raw and fixture is not None:
        note = "lists required_inputs; nothing checks that the fixture supplies them"
    outcomes = [*raw.get("outcomes", []), *raw.get("assertions", [])]
    if "expected_verdict" in raw:
        outcomes.append(f"The verdict is: {raw['expected_verdict']}")
    grading = contract.get("grading")
    return Case(
        id=raw["id"],
        prompt=prompt,
        fixture=fixture,
        should_trigger=raw.get("should_trigger"),
        outcomes=tuple(outcomes),
        planted=raw.get("planted"),
        grading=grading if isinstance(grading, str) else None,
        skill_arm_only=raw.get("skill_arm_only", False),
        # Loading asks whether the client finds the skill on its own, so it never names it.
        supply_skill_path="should_trigger" not in raw and contract["supply_candidate_skill_path"],
        unsupported=unsupported,
        note=note,
    )


def _unsupported_reason(raw: dict[str, Any], fixture: Path | None, file: Path) -> str | None:
    prompt: str = raw["prompt"]
    if prompt.startswith(REFERENCE_PREFIXES) or any(mark in prompt for mark in TEMPLATE_MARKS):
        return "its prompt holds template or file-reference syntax, which promptfoo would rewrite"
    if "conversation" in raw:
        return "needs earlier or later turns, and a run has one prompt"
    if "required_inputs" in raw and fixture is None:
        return "lists required_inputs and has no fixture to supply them"
    if fixture is None:
        return None
    root = (file.parent / "fixtures").resolve()
    if not fixture.is_relative_to(root) or fixture == root or not fixture.is_dir():
        return f"its fixture {raw['fixture']!r} is not a folder under evals/fixtures/"
    configured = [name for name in AGENT_CONFIGURATION if (fixture / name).exists()]
    if configured:
        return f"its fixture configures the agent ({', '.join(configured)})"
    return None
