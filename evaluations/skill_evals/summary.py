"""Turn promptfoo's raw results into the few numbers a person decides on."""

from __future__ import annotations

import json
import re
import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from skill_evals.cases import LOADING
from skill_evals.plan import NO_SKILL

# promptfoo's `failureReason` for a run that ended in an error instead of an assertion result.
ERRORED = 2
# A turn or budget limit, as promptfoo reports the SDK's result subtype, or as the SDK throws it.
LIMITS = {
    "turn limit": re.compile(r"error_max_turns|Reached maximum number of turns \("),
    "budget limit": re.compile(r"error_max_budget_usd|Reached maximum budget \(\$"),
}


def _raw(response: Mapping[str, Any]) -> dict[str, Any]:
    raw = response.get("raw")
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except json.JSONDecodeError:
            return {}
    return raw if isinstance(raw, dict) else {}


def limit_reached(result: Mapping[str, Any]) -> str | None:
    """Name the limit a run hit. That run failed; nothing outside the agent stopped it."""
    response = result.get("response") or {}
    metadata = response.get("metadata") or {}
    if metadata.get("apiErrorStatus") or metadata.get("assistantErrors"):
        return None
    error = str(response.get("error") or result.get("error") or "")
    return next((name for name, pattern in LIMITS.items() if pattern.search(error)), None)


def invalid_reason(result: Mapping[str, Any]) -> str | None:
    """Say why a run tells nothing about the skill: a login, a limit, a refusal, or a broken grader."""
    response = result.get("response") or {}
    components = (result.get("gradingResult") or {}).get("componentResults") or []
    metadata = response.get("metadata") or {}
    if limit_reached(result):
        return None
    if response.get("error") or result.get("failureReason") == ERRORED:
        return str(response.get("error") or result.get("error") or "the run ended in an error")
    if response.get("isRefusal"):
        return "the model refused"
    # Claude Code can report a failed call as a successful result that carries the error text.
    if _raw(response).get("is_error") or metadata.get("apiErrorStatus") or metadata.get("assistantErrors"):
        return f"the product reported an error: {str(response.get('output'))[:200]}"
    for component in components:
        if (component.get("metadata") or {}).get("graderError"):
            return f"grading failed: {component.get('reason')}"
    if not components:
        return "no check ran"
    return None


def tokens_used(result: Mapping[str, Any]) -> int | None:
    """Return the tokens of the whole task run, without grading."""
    response = result.get("response") or {}
    if result["testCase"]["metadata"]["product"] == "codex":
        # promptfoo records the last model call only; the thread's total is in the raw response.
        total = ((_raw(response).get("tokenUsage") or {}).get("total") or {}).get("totalTokens")
    else:
        total = (response.get("tokenUsage") or {}).get("total")
    return total if isinstance(total, int) else None


def _median(values: Sequence[int | float]) -> float | None:
    return statistics.median(values) if values else None


def _skills_loaded(result: Mapping[str, Any]) -> list[str]:
    calls = ((result.get("response") or {}).get("metadata") or {}).get("skillCalls") or []
    return [call["name"] for call in calls if not call.get("is_error")]


def _read_skill(result: Mapping[str, Any], skill: str) -> bool:
    """Say whether a run took in the skill: through the product's record of it, or by reading its `SKILL.md`.

    A result run's prompt can name the skill's path, and Claude Code then records no skill call for reading it.
    """
    if skill in _skills_loaded(result):
        return True
    manifest = f".claude/skills/{skill}/SKILL.md"
    calls = ((result.get("response") or {}).get("metadata") or {}).get("toolCalls") or []
    return any(
        not call.get("is_error")
        and call.get("name") in ("Read", "Bash")
        and manifest in json.dumps(call.get("input") or {})
        for call in calls
    )


def _case_numbers(test: str, skill: str, results: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    invalid = [reason for result in results if (reason := invalid_reason(result))]
    valid = [result for result in results if not invalid_reason(result)]
    limited = [limit for result in valid if (limit := limit_reached(result))]
    # A run that hit a limit has no check result: it met nothing.
    checked = [result for result in valid if not limit_reached(result)]
    numbers: dict[str, Any] = {"runs": len(results), "valid": len(valid), "invalid": invalid, "limited": limited}
    if test == LOADING:
        should = results[0]["testCase"]["metadata"]["should_trigger"]
        # The check passes when loading went as expected, for both kinds of case.
        loaded = sum(result["gradingResult"]["componentResults"][0]["pass"] == should for result in checked)
        # The thrown form of a limit error carries no skill calls; then the run counts as not having loaded it.
        loaded += sum(skill in _skills_loaded(result) for result in valid if limit_reached(result))
        numbers |= {"should_trigger": should, "loaded": loaded}
        others = [name for result in valid for name in _skills_loaded(result)]
        numbers["skills_loaded"] = {name: others.count(name) for name in sorted(set(others))}
    else:
        grades = [result["gradingResult"]["componentResults"][0] for result in checked]
        scores = [grade["score"] for grade in grades] + [0] * len(limited)
        numbers |= {
            "outcomes_met": statistics.mean(scores) if scores else None,
            "all_met": sum(grade["pass"] for grade in grades),
        }
    numbers["median_seconds"] = _median([result["latencyMs"] / 1000 for result in valid if result.get("latencyMs")])
    numbers["median_tokens"] = _median([tokens for result in valid if (tokens := tokens_used(result)) is not None])
    return numbers


def summarize(test: str, skill: str, raw_results: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Group the results by product, model, and version, then by case."""
    groups: dict[tuple[str, str, str], dict[str, list[Mapping[str, Any]]]] = {}
    for result in raw_results["results"]["results"]:
        metadata = result["testCase"]["metadata"]
        key = (metadata["product"], metadata["model"], metadata["version"])
        groups.setdefault(key, {}).setdefault(metadata["case"], []).append(result)
    summaries = []
    for (product, model, version), cases in sorted(groups.items()):
        group: dict[str, Any] = {
            "product": product,
            "model": model,
            "version": version,
            "cases": {case: _case_numbers(test, skill, results) for case, results in sorted(cases.items())},
        }
        if test != LOADING and version != NO_SKILL:
            valid = [result for results in cases.values() for result in results if not invalid_reason(result)]
            group["skill_loaded"] = {"loaded": sum(_read_skill(run, skill) for run in valid), "runs": len(valid)}
        summaries.append(group)
    return summaries


def count_runs(groups: Sequence[Mapping[str, Any]]) -> tuple[int, int]:
    """Return how many runs have a result, and how many of those are invalid."""
    cases = [case for group in groups for case in group["cases"].values()]
    return sum(case["runs"] for case in cases), sum(len(case["invalid"]) for case in cases)


def _case_line(test: str, case_id: str, case: Mapping[str, Any]) -> str:
    valid = case["valid"]
    if not valid:
        verdict = "no valid run"
    elif test == LOADING:
        expected = "should load" if case["should_trigger"] else "should stay out"
        verdict = f"loaded {case['loaded']}/{valid} ({expected})"
        if case["skills_loaded"]:
            verdict += " [" + ", ".join(f"{name} x{count}" for name, count in case["skills_loaded"].items()) + "]"
    else:
        verdict = f"outcomes met {case['outcomes_met']:.0%}, all met in {case['all_met']}/{valid}"
    parts = [f"  {case_id}: {verdict}"]
    if case["median_seconds"] is not None:
        parts.append(f"{case['median_seconds']:.0f} s")
    if case["median_tokens"] is not None:
        parts.append(f"{case['median_tokens']:,.0f} tokens")
    if case["limited"]:
        names = ", ".join(sorted(set(case["limited"])))
        parts.append(f"FAILED {len(case['limited'])} at the {names}")
    if case["invalid"]:
        parts.append(f"INVALID {len(case['invalid'])}: {' '.join(case['invalid'][0].split())[:200]}")
    return ", ".join(parts)


def format_summary(summary: Mapping[str, Any]) -> str:
    lines = [
        f"{summary['test']} test of {summary['skill']} ({summary['revision']})",
        f"beside it: {', '.join(summary['beside']) or 'no other skill'}",
        f"versions: {', '.join(f'{name} {version}' for name, version in summary['products'].items())}",
    ]
    if summary["baseline"] is not None:
        lines.append(f"baseline: {summary['baseline']}")
    if "codex_descriptions" in summary:
        shown = "names and descriptions" if summary["codex_descriptions"] else "names only"
        lines.append(f"Codex listed skills by: {shown}")
    for group in summary["groups"]:
        lines.append(f"\n{group['product']} {group['model']}, version {group['version']}")
        if loading := group.get("skill_loaded"):
            line = f"  skill loaded in {loading['loaded']} of {loading['runs']} runs"
            if loading["loaded"] < loading["runs"]:
                line += "; the others say nothing about its text"
            lines.append(line)
        lines.extend(_case_line(summary["test"], case_id, case) for case_id, case in group["cases"].items())
    lines.append("")
    lines.extend(f"not run: {case_id}: {reason}" for case_id, reason in summary["not_run"].items())
    lines.extend(
        f"WARNING: a run added {name} to the Codex home, where later runs would load it; remove it"
        for name in summary["added_to_codex_home"]
    )
    lines.append(
        f"runs: {summary['planned']} planned, {summary['finished']} with a result, {summary['invalid']} invalid"
    )
    return "\n".join(lines) + "\n"
