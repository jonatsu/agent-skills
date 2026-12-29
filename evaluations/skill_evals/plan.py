"""Work out every agent run before any of them starts."""

from __future__ import annotations

from collections.abc import Sequence

import attrs

from skill_evals.cases import RESULT, Case
from skill_evals.errors import UsageError

CANDIDATE = "new"
NO_SKILL = "none"
OLDER = "base"


@attrs.frozen
class Model:
    product: str
    name: str

    @property
    def label(self) -> str:
        return f"{self.product}:{self.name}"


@attrs.frozen
class Run:
    """One case on one model with one version of the skill; `--repeat` runs it that many times."""

    case: Case
    model: Model
    version: str


@attrs.frozen
class Plan:
    test: str
    runs: tuple[Run, ...]
    repeat: int
    skipped: tuple[Case, ...]

    @property
    def task_runs(self) -> int:
        return len(self.runs) * self.repeat

    @property
    def grading_runs(self) -> int:
        return self.task_runs if self.test == RESULT else 0

    @property
    def total(self) -> int:
        return self.task_runs + self.grading_runs


def build_plan(test: str, cases: Sequence[Case], models: Sequence[Model], baseline: str, repeat: int) -> Plan:
    runs: list[Run] = []
    for case in cases:
        if case.unsupported:
            continue
        versions = [CANDIDATE]
        if test == RESULT:
            other = NO_SKILL if baseline == NO_SKILL else OLDER
            if not (case.skill_arm_only and other == NO_SKILL):
                versions.append(other)
        runs.extend(Run(case, model, version) for model in models for version in versions)
    skipped = tuple(case for case in cases if case.unsupported)
    return Plan(test=test, runs=tuple(runs), repeat=repeat, skipped=skipped)


def check_budget(plan: Plan, max_runs: int) -> None:
    """Refuse a plan that starts more agent runs than the caller allowed."""
    if plan.total > max_runs:
        raise UsageError(
            f"the plan needs {plan.total} agent runs ({plan.task_runs} task and {plan.grading_runs} grading), "
            f"and --max-runs allows {max_runs}"
        )


def format_plan(plan: Plan, heading: Sequence[str]) -> str:
    lines = list(heading)
    models = list(dict.fromkeys(run.model.label for run in plan.runs))
    cases = list(dict.fromkeys(run.case.id for run in plan.runs))
    versions = list(dict.fromkeys(run.version for run in plan.runs))
    lines.append(f"test: {plan.test}")
    lines.append(f"models: {', '.join(models) or 'none'}")
    lines.append(f"versions: {', '.join(versions) or 'none'}")
    lines.append(f"cases ({len(cases)}): {', '.join(cases) or 'none'}")
    lines.append(f"repeats: {plan.repeat}")
    only_candidate = sorted({run.case.id for run in plan.runs if run.case.skill_arm_only})
    if only_candidate and plan.test == RESULT:
        lines.append(f"skill_arm_only, never run without the skill: {', '.join(only_candidate)}")
    lines.extend(
        f"note: {case.id} {case.note}" for case in {run.case.id: run.case for run in plan.runs}.values() if case.note
    )
    lines.extend(f"not run: {case.id}: {case.unsupported}" for case in plan.skipped)
    lines.append(f"agent runs: {plan.task_runs} task + {plan.grading_runs} grading = {plan.total}")
    return "\n".join(lines) + "\n"
