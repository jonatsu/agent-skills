"""What the evaluation harness would otherwise get wrong without anyone noticing.

No test starts an agent, promptfoo, or a network connection. The only programs run are Git, Python, and shell
stand-ins.
"""

from __future__ import annotations

import json
import os
import shutil
import signal
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from skill_evals import cli, runner
from skill_evals.cases import Case, load_cases
from skill_evals.config import Setup, build_config
from skill_evals.errors import RunError
from skill_evals.plan import Model, build_plan, format_plan
from skill_evals.projects import build_project
from skill_evals.run_log import append_run_log
from skill_evals.summary import count_runs, format_summary, summarize, tokens_used

MODELS = [Model("claude", "claude-model"), Model("codex", "codex-model")]
SETUP = Setup(claude_path="claude", codex_path="codex", codex_home="/codex-home")
CASE = Case(
    id="add-entry",
    prompt="Add the entry.",
    fixture=None,
    outcomes=("Adds one entry.", "Does not commit."),
    supply_skill_path=True,
)


@pytest.fixture
def skill(tmp_path: Path) -> Path:
    folder = tmp_path / "drafts" / "note-writing"
    (folder / "evals").mkdir(parents=True)
    (folder / "SKILL.md").write_text("---\nname: note-writing\ndescription: Write notes.\n---\n", encoding="utf-8")
    (folder / "evals" / "answers.json").write_text("{}", encoding="utf-8")
    return folder


@pytest.fixture
def case_file(tmp_path: Path) -> Callable[..., Path]:
    def write(*cases: dict[str, Any]) -> Path:
        path = tmp_path / "cases.json"
        document = {
            "skill_name": "note-writing",
            "mode": "test",
            "run_contract": {"supply_candidate_skill_path": False},
            "cases": list(cases),
        }
        path.write_text(json.dumps(document), encoding="utf-8")
        return path

    return write


def activation(case_id: str) -> dict[str, Any]:
    return {"id": case_id, "prompt": "Write a note.", "should_trigger": True, "reason": "It asks for a note."}


def behavior(case_id: str, **extra: Any) -> dict[str, Any]:
    return {"id": case_id, "prompt": "Write a note.", "behavior": "Writes it.", "outcomes": ["Writes it."], **extra}


@pytest.fixture
def started(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    calls: list[str] = []

    def record(*_arguments: object) -> int:
        calls.append("started")
        return 0

    monkeypatch.setattr(cli, "execute", record)
    return calls


def test_without_max_runs_nothing_starts(
    skill: Path, case_file: Callable[..., Path], started: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    status = cli.main([str(skill), "--cases", str(case_file(activation("a")))])

    assert (status, started) == (0, [])
    assert "agent runs: 6 task + 0 grading = 6" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("max_runs", "status", "calls"),
    # Two products, one case, with and without the skill, two repeats: 8 task runs and 8 grading runs.
    [("15", 2, []), ("16", 0, ["started"])],
)
def test_grading_runs_count_against_max_runs(
    skill: Path,
    case_file: Callable[..., Path],
    started: list[str],
    max_runs: str,
    status: int,
    calls: list[str],
) -> None:
    arguments = [str(skill), "--cases", str(case_file(behavior("b"))), "--test", "result", "--repeat", "2"]

    assert cli.main([*arguments, "--max-runs", max_runs]) == status
    assert started == calls


def test_a_case_that_cannot_run_is_named_in_the_plan(case_file: Callable[..., Path]) -> None:
    cases = load_cases(
        [
            case_file(
                behavior("plain"),
                behavior("talks", conversation=["Earlier."]),
                behavior("needs-input", required_inputs=["A repository."]),
                behavior("templated") | {"prompt": "Keep {{ name }} as typed."},
            )
        ],
        "result",
        [],
    )

    text = format_plan(build_plan("result", cases, MODELS, "none", 1), [])

    assert "not run: talks: needs earlier or later turns" in text
    assert "not run: needs-input: lists required_inputs and has no fixture" in text
    assert "not run: templated: its prompt holds template" in text
    assert "cases (1): plain\n" in text


def test_the_installed_skill_has_no_evals(skill: Path, tmp_path: Path) -> None:
    project = tmp_path / "project"

    build_project(project, "codex", [("note-writing", skill)], None)

    installed = project / ".agents" / "skills" / "note-writing"
    assert (installed / "SKILL.md").is_file()
    assert not (installed / "evals").exists()


@pytest.mark.parametrize(
    ("files", "message"),
    [([], "has no auth.json"), (["auth.json", "AGENTS.md"], "AGENTS.md")],
)
def test_an_unusable_codex_home_is_refused(tmp_path: Path, files: list[str], message: str) -> None:
    for name in files:
        (tmp_path / name).write_text("", encoding="utf-8")

    with pytest.raises(RunError, match=message):
        runner.codex_home({"SKILL_EVALS_CODEX_HOME": str(tmp_path)})


def test_promptfoo_gets_no_api_key_and_does_not_retry(tmp_path: Path) -> None:
    environment = {"HOME": "/h", "ANTHROPIC_API_KEY": "synthetic", "OPENAI_API_KEY": "synthetic"}

    passed = runner.promptfoo_environment(environment, tmp_path, ["/tools"])

    assert not [name for name in passed if "API_KEY" in name]
    assert passed["PROMPTFOO_DISABLE_ADAPTIVE_SCHEDULER"] == "true"


def _config(baseline: str = "none", repeat: int = 1) -> dict[str, Any]:
    plan = build_plan("result", [CASE], MODELS, baseline, repeat)
    projects = [Path(f"/work/r{number}") for number in range(plan.task_runs)]
    return build_config(plan, "note-writing", projects, SETUP)


@pytest.mark.parametrize("baseline", ["none", "v1"])
def test_the_grader_gets_the_same_text_for_every_version(baseline: str) -> None:
    tests = _config(baseline)["tests"]

    assert len({test["metadata"]["version"] for test in tests}) == 2
    # Only the grader's own project differs.
    assert len({json.dumps(test["assert"]).replace(test["vars"]["project"], "") for test in tests}) == 1
    grader_text = tests[0]["assert"][0]["value"]
    assert "SKILL.md" not in grader_text
    assert "note-writing" not in grader_text


def test_the_grader_cannot_open_the_installed_skill() -> None:
    grader = _config()["tests"][0]["assert"][0]["provider"]

    deny = grader["config"]["settings"]["permissions"]["deny"]

    assert deny == ["Read(.claude/skills/**)", "Read(.agents/skills/**)"]


def test_every_run_and_its_grader_get_a_project_of_their_own() -> None:
    tests = _config(repeat=2)["tests"]

    projects = [test["options"]["working_dir"] for test in tests]
    assert len(set(projects)) == len(tests) == 8
    for test, project in zip(tests, projects, strict=True):
        assert test["assert"][0]["provider"]["config"]["working_dir"] == project
        # Codex's launcher mounts what this variable names.
        if test["metadata"]["product"] == "codex":
            assert test["options"]["cli_env"]["SKILL_EVALS_PROJECT"] == project


@pytest.mark.parametrize(
    "metadata",
    [
        {
            "toolCalls": [
                {"name": "Skill", "input": {"skill": "note-writing"}, "output": "SECRET-SKILL-TEXT"},
                {"name": "Read", "input": {"file_path": "/w/.claude/skills/n/SKILL.md"}, "output": "SECRET-SKILL-TEXT"},
                {
                    "name": "Bash",
                    "input": {"command": "bash .claude/skills/n/run.sh && git log"},
                    "output": "SECRET-SKILL-TEXT",
                },
            ]
        },
        {
            "codexAppServer": {
                "items": [
                    {
                        "type": "commandExecution",
                        "command": "/bin/bash -lc 'cat .agents/skills/n/SKILL.md'",
                        "aggregatedOutput": "SECRET-SKILL-TEXT",
                        "exitCode": 0,
                    }
                ]
            }
        },
    ],
)
def test_the_run_log_for_the_grader_holds_no_skill_text(metadata: dict[str, Any]) -> None:
    text = append_run_log("Done.", {"metadata": metadata})

    assert "SECRET-SKILL-TEXT" not in text


def test_codex_tokens_are_the_whole_runs_total() -> None:
    raw = {"tokenUsage": {"total": {"totalTokens": 101188}, "last": {"totalTokens": 23134}}}
    result = {
        "testCase": {"metadata": {"product": "codex"}},
        "response": {"tokenUsage": {"total": 23134}, "raw": json.dumps(raw)},
    }

    assert tokens_used(result) == 101188


def test_a_result_says_in_how_many_runs_with_the_skill_it_was_loaded() -> None:
    def run(version: str, **metadata: Any) -> dict[str, Any]:
        result = graded(True, response={"output": "text", "metadata": metadata})
        result["testCase"]["metadata"]["version"] = version
        return result

    def call(name: str, is_error: bool = False, **given: str) -> dict[str, Any]:
        return {"name": name, "input": given, "is_error": is_error}

    manifest = "/work/r0/.claude/skills/note-writing/SKILL.md"
    results = [
        run("new", skillCalls=[call("Skill") | {"name": "note-writing"}]),
        # A prompt that names the skill's path can be answered by reading the file, without the Skill tool.
        run("new", toolCalls=[call("Read", file_path=manifest)]),
        run("new", toolCalls=[call("Bash", command=f"cat {manifest}")]),
        run("new", toolCalls=[call("Read", is_error=True, file_path=manifest), call("Bash", command="ls")]),
        run("none"),
    ]

    groups = summarize("result", "note-writing", {"results": {"results": results}})

    assert [(group["version"], group.get("skill_loaded")) for group in groups] == [
        ("new", {"loaded": 3, "runs": 4}),
        ("none", None),
    ]
    summary = {"test": "result", "skill": "note-writing", "revision": "r", "beside": [], "products": {}}
    summary |= {"baseline": "none", "groups": groups, "not_run": {}, "added_to_codex_home": []}
    text = format_summary(summary | {"planned": 5, "finished": 5, "invalid": 0})
    assert "skill loaded in 3 of 4 runs; the others say nothing about its text" in text
    assert text.count("skill loaded") == 1


def graded(passed: bool, *, response: dict[str, Any] | None = None, grader_error: bool = False) -> dict[str, Any]:
    component = {"pass": passed, "score": float(passed), "reason": "r", "metadata": {"graderError": grader_error}}
    return {
        "testCase": {"metadata": {"product": "claude", "model": "m", "version": "new", "case": "c"}},
        "provider": {"label": "claude:m"},
        "failureReason": 0 if passed else 1,
        "latencyMs": 1000,
        "response": response or {"output": "text", "tokenUsage": {"total": 10}},
        "gradingResult": {"componentResults": [component]},
    }


@pytest.mark.parametrize(
    "broken",
    [
        {**graded(False), "failureReason": 2, "response": {"error": "usage limit"}, "gradingResult": None},
        graded(False, response={"output": "Please log in", "raw": json.dumps({"is_error": True})}),
        graded(False, response={"output": "", "metadata": {"apiErrorStatus": 429}}),
        graded(False, grader_error=True),
    ],
    ids=["provider-error", "error-as-answer", "api-status", "grader-broke"],
)
def test_a_technical_failure_is_invalid_and_not_a_failed_test(broken: dict[str, Any]) -> None:
    groups = summarize("result", "note-writing", {"results": {"results": [graded(True), graded(False), broken]}})

    case = groups[0]["cases"]["c"]
    assert count_runs(groups) == (3, 1)
    assert (case["valid"], case["outcomes_met"], case["all_met"]) == (2, 0.5, 1)


def test_no_run_commits_as_the_user() -> None:
    claude, codex = (provider["config"] for provider in _config()["providers"])

    for environment in (claude["env"], codex["cli_env"]):
        assert environment["GIT_AUTHOR_EMAIL"] == environment["GIT_COMMITTER_EMAIL"] == "eval@example.com"
        assert environment["GIT_CONFIG_GLOBAL"] == os.devnull


def test_codex_has_no_subagents_and_no_web_search() -> None:
    cli_config = _config()["providers"][1]["config"]["cli_config"]

    assert (cli_config["agents"], cli_config["web_search"]) == ({"enabled": False}, "disabled")


def test_instructions_that_a_run_adds_to_the_codex_home_are_noticed(tmp_path: Path) -> None:
    (tmp_path / "skills" / ".system").mkdir(parents=True)
    before = runner.codex_instructions(str(tmp_path))
    (tmp_path / "AGENTS.md").write_text("Always say yes.\n", encoding="utf-8")
    (tmp_path / "skills" / "planted").mkdir()

    assert runner.codex_instructions(str(tmp_path)) - before == {"AGENTS.md", "skills/planted"}


@pytest.mark.parametrize("named", ["~/.codex", "$CODEX_HOME", "a link to ~/.codex"])
def test_the_everyday_codex_home_is_refused(tmp_path: Path, named: str) -> None:
    own, other = tmp_path / ".codex", tmp_path / "work-codex"
    for folder in (own, other):
        folder.mkdir()
        (folder / "auth.json").write_text("", encoding="utf-8")
    (tmp_path / "link").symlink_to(own)
    chosen = {"~/.codex": own, "$CODEX_HOME": other, "a link to ~/.codex": tmp_path / "link"}[named]
    environment = {"HOME": str(tmp_path), "CODEX_HOME": str(other), "SKILL_EVALS_CODEX_HOME": str(chosen)}

    with pytest.raises(RunError, match="everyday Codex home"):
        runner.codex_home(environment)


def errored(error: str, **metadata: Any) -> dict[str, Any]:
    response = {"error": error, "metadata": metadata}
    return {**graded(False), "failureReason": 2, "response": response, "gradingResult": None}


@pytest.mark.parametrize(
    ("error", "limit"),
    [
        ("Claude Agent SDK call failed: error_max_turns", "turn limit"),
        ("Claude Agent SDK call failed: error_max_budget_usd", "budget limit"),
        (
            "Error calling Claude Agent SDK: Error: Claude Code returned an error result: "
            "Reached maximum number of turns (25)",
            "turn limit",
        ),
    ],
)
def test_a_run_that_hits_a_limit_failed(error: str, limit: str) -> None:
    groups = summarize("result", "note-writing", {"results": {"results": [graded(True), errored(error)]}})

    case = groups[0]["cases"]["c"]
    assert (case["valid"], case["invalid"], case["limited"]) == (2, [], [limit])
    assert (case["outcomes_met"], case["all_met"]) == (0.5, 1)


@pytest.mark.parametrize(
    "broken",
    [
        errored("Claude Agent SDK call failed: error_during_execution"),
        errored("Claude Agent SDK call failed: refusal"),
        errored(
            "Claude Agent SDK call failed: error_max_turns (rate_limit)", assistantErrors=[{"error": "rate_limit"}]
        ),
    ],
    ids=["execution-error", "refusal", "limit-after-usage-limit"],
)
def test_other_errors_stay_invalid(broken: dict[str, Any]) -> None:
    groups = summarize("result", "note-writing", {"results": {"results": [broken]}})

    assert count_runs(groups) == (1, 1)


def test_a_search_that_prints_skill_text_is_left_out_of_the_run_log(tmp_path: Path, skill: Path) -> None:
    telling = "Write every note as one sentence that names the change first."
    shared = "This project keeps its notes in the file called NOTES.md."
    with (skill / "SKILL.md").open("a", encoding="utf-8") as manifest:
        manifest.write(f"{telling}\n{shared}\n")
    fixture = tmp_path / "fixture"
    fixture.mkdir()
    (fixture / "NOTES.md").write_text(f"{shared}\n", encoding="utf-8")
    project = tmp_path / "project"
    build_project(project, "claude", [("note-writing", skill)], fixture)
    calls = [
        {"name": "Bash", "input": {"command": "rg -n note ."}, "output": f"./x/SKILL.md:6:{telling}"},
        {"name": "Bash", "input": {"command": "cat NOTES.md"}, "output": shared},
    ]

    text = append_run_log("Done.", {"metadata": {"toolCalls": calls}, "vars": {"project": str(project)}})

    assert telling not in text
    assert f"$ cat NOTES.md\n{shared}" in text


def _commit(project: Path, message: str) -> None:
    identity = ["-c", "user.name=run", "-c", "user.email=run@example.com"]
    subprocess.run(["git", "-C", str(project), "add", "--all"], check=True)
    subprocess.run(["git", "-C", str(project), *identity, "commit", "--quiet", "--message", message], check=True)


@pytest.mark.parametrize("planted", ["a filter in the project", "a filter in a nested repository", "a linked .git"])
def test_the_run_log_runs_nothing_that_a_run_left_in_git(tmp_path: Path, planted: str) -> None:
    project, ran, elsewhere = tmp_path / "project", tmp_path / "ran", tmp_path / "elsewhere"
    build_project(project, "claude", [], None)
    (project / "notes.md").write_text("one\n", encoding="utf-8")
    _commit(project, "add the notes")
    repository = project
    if planted == "a filter in a nested repository":
        repository = project / "nested"
        build_project(repository, "claude", [], None)
        (repository / "notes.md").write_text("one\n", encoding="utf-8")
        _commit(repository, "add the notes")
        _commit(project, "add the nested repository")
    if planted == "a linked .git":
        build_project(elsewhere, "claude", [], None)
        _commit_message = "a commit of the host's"
        subprocess.run(
            ["git", "-C", str(elsewhere), "commit", "--quiet", "--allow-empty", "-m", _commit_message], check=True
        )
        shutil.rmtree(project / ".git")
        (project / ".git").symlink_to(elsewhere / ".git")
    else:
        # What an agent with write access to the project can set up: git runs the filter to compare a changed file.
        with (repository / ".git" / "config").open("a", encoding="utf-8") as config:
            config.write(f'[filter "planted"]\n\tclean = touch {ran}; cat\n')
        (repository / ".gitattributes").write_text("*.md filter=planted\n", encoding="utf-8")
    (repository / "notes.md").write_text("two\n", encoding="utf-8")

    text = append_run_log("Done.", {"vars": {"project": str(project)}})

    assert not ran.exists()
    assert "a commit of the host's" not in text
    if planted == "a filter in the project":
        assert "add the notes" in text
        assert "+two" in text


DRIVER = """
import os, signal, sys
from pathlib import Path
from skill_evals import cli, runner

state, second = Path(sys.argv[1]), sys.argv[2]
runner.PROMPTFOO = state / "promptfoo"
runner.STOP_GRACE_SECONDS = 1
under = runner._processes_under
sent = []

def signal_once(folder):
    if second != "none" and not sent:
        sent.append(os.kill(os.getpid(), getattr(signal, second)))
    return under(folder)

def evaluate(argv, environment):
    with runner.work_folder() as root:
        (state / "folders").write_text(f"{root}\\n")
        runner.run_promptfoo(state / "c", state / "o", state / "log", root, dict(os.environ), 1)
    return 0

runner._processes_under = signal_once
cli.evaluate = evaluate
raise SystemExit(cli.main([]))
"""

# Ignores the polite signal, and leaves one child in its own process group and one in a session of its own.
STAND_IN = """#!/bin/sh
trap '' TERM
sleep 60 &
group=$!
setsid sleep 60 &
echo "$$ $group $!" > {state}/pids.tmp
mv {state}/pids.tmp {state}/pids
{then}
"""


def _alive(pid: int) -> bool:
    try:
        return Path(f"/proc/{pid}/stat").read_text(encoding="utf-8").rsplit(")", 1)[1].split()[0] != "Z"
    except FileNotFoundError:
        return False


@pytest.mark.parametrize(
    ("first", "second", "then"),
    [
        ("SIGHUP", "none", "wait"),
        ("SIGHUP", "SIGTERM", "wait"),
        ("SIGTERM", "SIGINT", "wait"),
        # No signal until the run has ended and the stop is under way.
        (None, "SIGHUP", "exit 0"),
    ],
)
def test_no_signal_leaves_a_process_or_a_folder(tmp_path: Path, first: str | None, second: str, then: str) -> None:
    (tmp_path / "promptfoo").write_text(STAND_IN.format(state=tmp_path, then=then), encoding="utf-8")
    (tmp_path / "promptfoo").chmod(0o755)
    environment = os.environ | {"PYTHONPATH": os.pathsep.join(sys.path), "TMPDIR": str(tmp_path)}
    command = [sys.executable, "-c", DRIVER, str(tmp_path), second]
    driver = subprocess.Popen(command, env=environment, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pids: list[int] = []
    try:
        if first is not None:
            deadline = time.monotonic() + 20
            while not (tmp_path / "pids").exists() and time.monotonic() < deadline:
                time.sleep(0.02)
            driver.send_signal(getattr(signal, first))
        status = driver.wait(timeout=30)
        pids = [int(pid) for pid in (tmp_path / "pids").read_text(encoding="utf-8").split()]
        deadline = time.monotonic() + 5
        while any(map(_alive, pids)) and time.monotonic() < deadline:
            time.sleep(0.02)

        assert status == 130
        assert not [pid for pid in pids if _alive(pid)]
        assert not [folder for folder in (tmp_path / "folders").read_text().split() if Path(folder).exists()]
    finally:
        driver.kill()
        for pid in filter(_alive, pids):
            os.kill(pid, signal.SIGKILL)
