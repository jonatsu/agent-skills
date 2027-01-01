# Checks for this repository's skill packages. `just` lists the recipes.

uv := 'uv run --frozen'

# Keeps Python's __pycache__ folders out of the skills, whose scripts the tests import.
export PYTHONPYCACHEPREFIX := justfile_directory() / ".cache/pycache"

# Every check and test, side by side; run before calling work done.
[parallel]
check: secrets hooks test

# The whole history scanned for secrets. The betterleaks hook reads only staged changes, so the hooks do not.
secrets:
    betterleaks git . --redact --exit-code 1

# Every pre-commit hook over the whole tree.
hooks:
    {{ uv }} pre-commit run --all-files

# The checks' own tests and the bundled-script tests, side by side.
[parallel]
test: test-checks test-scripts

# The tests of the repository's own programs.
test-checks:
    {{ uv }} pytest -q

# The tests of the scripts bundled inside skills.
test-scripts:
    {{ uv }} python -m unittest discover -s tests -t tests

# Run a skill's eval cases as agent runs; prints the plan until --max-runs is given. See evaluations/README.md.
[no-cd]
[positional-arguments]
[no-exit-message]
evaluate *args:
    @PYTHONPATH={{ quote(justfile_directory() / "evaluations") }} {{ uv }} --project {{ quote(justfile_directory()) }} python -m skill_evals "$@"

# The container image that `evaluate` and `agent_box` run in; replaces the one built before.
evaluate-image:
    python3 -I {{ quote(justfile_directory() / "evaluations/agent_box/agent_box.py") }} build

# Removes the containers and networks that a killed boxed run left behind; running ones stay.
evaluate-cleanup:
    python3 -I {{ quote(justfile_directory() / "evaluations/agent_box/agent_box.py") }} cleanup

# The tests that start containers, with a local stand-in for the model.
evaluate-box-test:
    {{ uv }} --project {{ quote(justfile_directory()) }} pytest -q -rs -m box evaluations/tests

# The pinned promptfoo and Claude Agent SDK packages that `evaluate` runs.
evaluate-install:
    npm --prefix {{ quote(justfile_directory() / "evaluations") }} ci --ignore-scripts

# How many recorded agent sessions on this computer used each skill. See sessions/README.md.
[positional-arguments]
sessions-coverage *args:
    @PYTHONPATH=sessions {{ uv }} python -m sessionlib.cli coverage "$@"

# Counts and excerpts of recorded sessions, for a review; holds private text. Pass --out DIR under .scratch/.
[positional-arguments]
sessions-extract *args:
    @PYTHONPATH=sessions {{ uv }} python -m sessionlib.cli extract "$@"

# Where agents could have seen each document's path before they read it. Pass --out DIR under .scratch/.
[positional-arguments]
sessions-first-reads *args:
    @PYTHONPATH=sessions {{ uv }} python -m sessionlib.cli first-reads "$@"

# Both validators over one skill: the Agent Skills specification, then this repository's policy.
skill-check skill:
    {{ uv }} skill-checks validate {{ quote(skill) }}
