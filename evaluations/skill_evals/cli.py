"""The `just evaluate` command."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import sys
import tempfile
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from types import FrameType
from typing import Any

from skill_evals import boxed, runner
from skill_evals.cases import LOADING, RESULT, case_files, load_cases
from skill_evals.config import Setup, build_config
from skill_evals.errors import RunError, UsageError
from skill_evals.plan import CANDIDATE, NO_SKILL, OLDER, Model, Plan, build_plan, check_budget, format_plan
from skill_evals.projects import build_project
from skill_evals.skills import Skill, git, neighbours, read_skill, resolve_skill, revision_label, skill_at_revision
from skill_evals.summary import count_runs, format_summary, summarize

PROG = "just evaluate"
REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MODELS = {"claude": "claude-sonnet-5-5", "codex": "gpt-6.2-sol"}


def _positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(
        prog=PROG,
        description="Run a skill's eval cases as agent runs in Claude Code and Codex. Without --max-runs, print "
        "the plan and start nothing.",
        epilog=f"example: {PROG} writing-changelogs --case removed-in-minor-release --repeat 1 --max-runs 2",
        allow_abbrev=False,
    )
    result.add_argument("skill", metavar="SKILL", help="a skill's name under skills/, or a path to a skill folder")
    result.add_argument("--test", choices=(LOADING, RESULT), default=LOADING, help="default: %(default)s")
    result.add_argument("--cases", type=Path, metavar="FILE", help="a case file from elsewhere")
    result.add_argument("--case", action="append", default=[], metavar="ID", help="run this case; repeatable")
    result.add_argument("--product", action="append", choices=tuple(DEFAULT_MODELS), help="repeatable; default: both")
    for product, model in DEFAULT_MODELS.items():
        result.add_argument(
            f"--{product}-model", action="append", metavar="MODEL", help=f"repeatable; default: {model}"
        )
    result.add_argument(
        "--baseline",
        metavar="none|GIT_REF|PATH",
        help="result tests: what to compare with, no skill or an older version; default: none",
    )
    result.add_argument(
        "--with",
        action="append",
        default=[],
        dest="beside",
        metavar="SKILL",
        help="another skill to install; repeatable; default: the group folder and skills the description names",
    )
    result.add_argument("--codex-descriptions", action="store_true", help="let Codex list descriptions, not only names")
    result.add_argument("--repeat", type=_positive, default=3, metavar="N", help="default: %(default)s")
    result.add_argument("--jobs", type=_positive, default=6, metavar="N", help="runs in parallel; default: %(default)s")
    result.add_argument(
        "--max-runs", type=_positive, metavar="N", help="start the runs, at most N agent runs, grading included"
    )
    return result


def _models(arguments: argparse.Namespace) -> list[Model]:
    products = list(dict.fromkeys(arguments.product or DEFAULT_MODELS))
    models: list[Model] = []
    for product, default in DEFAULT_MODELS.items():
        chosen = getattr(arguments, f"{product}_model")
        if chosen and product not in products:
            raise UsageError(f"--{product}-model was given, but --product leaves {product} out")
        if product in products:
            models.extend(Model(product, name) for name in dict.fromkeys(chosen or [default]))
    return models


def _baseline_skill(baseline: str, skill: Skill, root: Path) -> Path:
    path = Path(baseline).expanduser()
    if (path / "SKILL.md").is_file():
        older = read_skill(path)
        if older.name != skill.name:
            raise UsageError(f"--baseline {baseline} is the skill {older.name!r}, not {skill.name!r}")
        return older.path
    return skill_at_revision(skill.name, baseline, REPO_ROOT, root / "baseline")


def _check_baseline(baseline: str) -> None:
    """Refuse a mistyped baseline while the plan is made, before anything starts."""
    if baseline != NO_SKILL and not (Path(baseline).expanduser() / "SKILL.md").is_file():
        git(REPO_ROOT, "rev-parse", "--verify", "--quiet", "--end-of-options", f"{baseline}^{{commit}}")


def _results_folder(skill_name: str) -> Path:
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    parent = REPO_ROOT / ".scratch" / "evaluations"
    parent.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=f"{stamp}-{skill_name}-", dir=parent))


def execute(
    arguments: argparse.Namespace,
    plan: Plan,
    skill: Skill,
    beside: Sequence[Skill],
    environment: Mapping[str, str],
) -> int:
    """Build the projects, run promptfoo, and summarize; the temporary folder goes away however this ends."""
    products = sorted({run.model.product for run in plan.runs})
    if not runner.PROMPTFOO.is_file():
        raise RunError("promptfoo is not installed; run `just evaluate-install`")
    home = runner.codex_home(environment) if "codex" in products else ""
    node = runner.program("node")
    codex = str(Path(runner.program("codex")).resolve()) if "codex" in products else ""
    # The grader is Claude Code, so a result test of Codex alone needs it too.
    needs_claude = "claude" in products or plan.test == RESULT
    claude = str(Path(runner.program("claude")).resolve()) if needs_claude else ""
    boxed.require(environment, needs_claude)
    versions = {"promptfoo": runner.version_of(str(runner.PROMPTFOO))}
    if claude:
        versions["claude"] = runner.version_of(claude)
    if codex:
        versions["codex"] = runner.version_of(codex)

    with runner.work_folder() as root:
        for name in ("tmp", "state", "runs", "box"):
            (root / name).mkdir()
        older = None
        if any(run.version == OLDER for run in plan.runs):
            older = _baseline_skill(arguments.baseline, skill, root)
        projects: list[Path] = []
        for run in (run for run in plan.runs for _ in range(plan.repeat)):
            installed = [(other.name, other.path) for other in beside]
            if run.version == CANDIDATE:
                installed.append((skill.name, skill.path))
            elif run.version == OLDER and older is not None:
                installed.append((skill.name, older))
            # Numbered, so that no path tells a run or its grader which version it is.
            projects.append(root / "runs" / f"r{len(projects):03d}")
            build_project(projects[-1], run.model.product, installed, run.case.fixture)

        time_limit = (10 if plan.test == LOADING else 30) * 60 + 60
        claude_box, codex_box = (
            boxed.write_wrapper(root / "box", product, program, time_limit) if program else ""
            for product, program in (("claude", claude), ("codex", codex))
        )
        setup = Setup(
            claude_path=claude_box,
            codex_path=codex_box,
            codex_home=home,
            codex_descriptions=arguments.codex_descriptions,
            podman_environment=tuple(
                (name, environment[name]) for name in boxed.PODMAN_VARIABLES if name in environment
            ),
        )
        results = _results_folder(skill.name)
        config = results / "promptfooconfig.json"
        config.write_text(json.dumps(build_config(plan, skill.name, projects, setup), indent=2), encoding="utf-8")
        output = results / "results.json"
        log = results / "promptfoo.log"
        print(f"{PROG}: starting {plan.total} agent runs; log: {log}", file=sys.stderr)
        tools = (node, codex, claude, shutil.which("podman"))
        path_entries = [str(Path(tool).parent) for tool in tools if tool]
        passed_on = (*boxed.PODMAN_VARIABLES, boxed.TOKEN_VARIABLE)
        instructions = runner.codex_instructions(home) if home else set()
        status = runner.run_promptfoo(
            config,
            output,
            log,
            root,
            runner.promptfoo_environment(environment, root, path_entries, passed_on),
            arguments.jobs,
        )
        added = sorted(runner.codex_instructions(home) - instructions) if home else []

    try:
        raw = json.loads(output.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise RunError(f"promptfoo exited with {status} and left no results; see {log}") from error
    groups = summarize(plan.test, skill.name, raw)
    finished, invalid = count_runs(groups)
    summary: dict[str, Any] = {
        "skill": skill.name,
        "revision": revision_label(skill, REPO_ROOT),
        "test": plan.test,
        "baseline": arguments.baseline if plan.test == RESULT else None,
        "beside": [other.name for other in beside],
        "products": versions,
        **({"codex_descriptions": arguments.codex_descriptions} if "codex" in products else {}),
        "groups": groups,
        "not_run": {case.id: case.unsupported for case in plan.skipped},
        "added_to_codex_home": added,
        "planned": plan.task_runs,
        "finished": finished,
        "invalid": invalid,
    }
    text = format_summary(summary)
    (results / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    (results / "summary.txt").write_text(text, encoding="utf-8")
    print(text, end="")
    print(f"{PROG}: results in {results}", file=sys.stderr)
    return 1 if invalid or finished != plan.task_runs or added else 0


def evaluate(argv: Sequence[str] | None, environment: Mapping[str, str]) -> int:
    arguments = parser().parse_args(argv)
    if arguments.test == LOADING and arguments.baseline is not None:
        raise UsageError("--baseline compares results, so it needs --test result")
    arguments.baseline = arguments.baseline or NO_SKILL
    _check_baseline(arguments.baseline)
    skill = resolve_skill(arguments.skill, REPO_ROOT)
    beside = neighbours(skill, arguments.beside, REPO_ROOT)
    cases = load_cases(case_files(skill, arguments.cases), arguments.test, arguments.case)
    plan = build_plan(arguments.test, cases, _models(arguments), arguments.baseline, arguments.repeat)
    heading = [f"skill: {skill.name}", f"beside it: {', '.join(other.name for other in beside) or 'no other skill'}"]
    if arguments.test == RESULT:
        heading.append(f"baseline: {arguments.baseline}")
    print(format_plan(plan, heading), end="", flush=True)
    if not plan.runs:
        raise UsageError("none of the selected cases can run")
    if arguments.max_runs is None:
        print(f"Nothing started. To start these runs, add --max-runs {plan.total}.")
        return 0
    check_budget(plan, arguments.max_runs)
    return execute(arguments, plan, skill, beside, environment)


def _interrupt(_number: int, _frame: FrameType | None) -> None:
    raise KeyboardInterrupt


def main(argv: Sequence[str] | None = None) -> int:
    # SIGINT too: a shell that starts this in the background leaves it ignored.
    for number in runner.STOP_SIGNALS:
        # `nohup` ignores SIGHUP to keep a command running after the terminal closes.
        if number != signal.SIGHUP or signal.getsignal(number) != signal.SIG_IGN:
            signal.signal(number, _interrupt)
    try:
        return evaluate(argv, os.environ)
    except UsageError as error:
        print(f"{PROG}: error: {error}", file=sys.stderr)
        return 2
    except (RunError, OSError, shutil.Error) as error:
        print(f"{PROG}: error: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print(f"{PROG}: interrupted", file=sys.stderr)
        return 130
