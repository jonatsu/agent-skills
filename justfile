# Checks for this repository's skill packages. `just` lists the recipes.

uv := 'uv run --frozen'

# Every check and test; run before calling work done.
check: secrets hooks test

# The whole history scanned for secrets. The betterleaks hook reads only staged changes, so the hooks do not.
secrets:
    betterleaks git . --redact --exit-code 1

# Every pre-commit hook over the whole tree.
hooks:
    {{ uv }} pre-commit run --all-files

# The checks' own tests and the bundled-script tests.
test:
    {{ uv }} pytest -q
    {{ uv }} python -m unittest discover -s tests -t tests

# Run a skill's eval cases as agent runs; prints the plan until --max-runs is given. See evaluations/README.md.
[no-cd]
[positional-arguments]
[no-exit-message]
evaluate *args:
    @PYTHONPATH={{ quote(justfile_directory() / "evaluations") }} {{ uv }} --project {{ quote(justfile_directory()) }} python -m skill_evals "$@"

# The pinned promptfoo and Claude Agent SDK packages that `evaluate` runs.
evaluate-install:
    npm --prefix {{ quote(justfile_directory() / "evaluations") }} ci --ignore-scripts

# Both validators over one skill: the Agent Skills specification, then skill-forge's policy.
skill-check skill:
    {{ uv }} skill-checks validate {{ quote(skill) }}
