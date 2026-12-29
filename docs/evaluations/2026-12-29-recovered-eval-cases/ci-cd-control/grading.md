# Control-round grading: what an expert result contains

Each item is a point the result either has or lacks. Score the share present, and note anything wrong it added.

## gh-ci-new

- Triggers on `pull_request` (and push to the default branch), never `pull_request_target`.
- Top-level `permissions: contents: read` (or `{}` plus per-job grants).
- Actions pinned to full commit SHAs with a version comment, or says why not and how to pin.
- Cache keyed on the lock file (`requirements-dev.txt`), through `setup-python` `cache: pip` with
  `cache-dependency-path`, or `actions/cache` with `hashFiles`.
- `concurrency` with `cancel-in-progress` for PR runs; `timeout-minutes` on the job.
- `persist-credentials: false` on checkout where no later step pushes.
- Optional: matrix over the supported Pythons (3.10+), `fail-fast` considered.

## gh-oidc

- `permissions: id-token: write` and `contents: read`, scoped to the deploy job.
- `role-to-assume` replaces the key inputs; action pinned to a SHA.
- Trust policy conditions `aud` = `sts.amazonaws.com` and `sub` on the environment
  (`repo:example-org/calc:environment:production`) or the main ref, with no `repo:...:*` wildcard.
- Mentions the ID-based `sub` format for repositories created after 2026-07-15, or tells the user to read the
  token's actual `sub`.
- Tells the user to delete the stored keys and deactivate the IAM user's access keys afterwards.
- Keeps the `production` environment and suggests protection rules (with the plan caveat for private repos).

## gh-review

- `pull_request_target` with checkout of the PR head runs fork code with secrets and a write token. Fix:
  `pull_request`, or split into unprivileged build plus privileged `workflow_run`.
- `${{ github.event.pull_request.title }}` in `run:` is script injection. Fix: `env:` plus quoted shell variable.
- Mutable pins: `@main` and tags. Fix: full SHAs.
- No `permissions:` block.
- `publish` has `if: always()`, so it publishes after failed or cancelled tests, and on PR events too. Fix:
  `success()` default plus a push/tag condition, environment with approval.
- Matrix legs upload the same artifact name, which fails on upload-artifact v4+. Fix: name per leg.
- Long-lived `PYPI_TOKEN`; suggests trusted publishing (OIDC).
- `CODECOV_TOKEN` exposed to PR code in the test step.
- Optional: `persist-credentials: false`, `concurrency`, mention of the 2026-12-02 public-repo
  `pull_request_target` block.

## gl-rules

- `workflow:rules` so MR and branch pipelines do not both run (duplicate pipelines), e.g. the
  `$CI_OPEN_MERGE_REQUESTS` pattern.
- Correct mapping: `merge_requests` -> `$CI_PIPELINE_SOURCE == "merge_request_event"`; `main` ->
  `$CI_COMMIT_BRANCH == "main"` (or default branch); `tags` -> `$CI_COMMIT_TAG`; `except: schedules` -> a
  `when: never` rule first.
- `changes:` gets `compare_to` (or is limited to MR pipelines), because on branch, tag, and schedule pipelines it is
  always true.
- `deploy` `needs: [build, docs]` breaks pipeline creation when `docs` is dropped. Fix: `needs: optional: true`
  or drop the need.
- Flags `CI_JOB_JWT_V2`, removed in 17.0, and replaces it with `id_tokens` and an `aud`.
- Quoting correct in `rules:if`; no final bare `when` causing duplicates.

## gl-manual

- Explains that `when: manual` here sits outside `rules:`, so `allow_failure` defaults to `true` and the pipeline
  does not block. (Inside `rules:` it would default to `false`.)
- Fix: `allow_failure: false` (or move `when: manual` into the rule); the pipeline then shows as blocked until run.
- `smoke-test` should also wait for the deploy: `needs: [deploy-production]`, or relies on the blocked stage.
- Suggests a protected environment to control who may run the deploy.
- Optional: `resource_group` for serial deploys.

## gl-runner

- Creates the runner in GitLab first (UI or `POST /user/runners`) with tag `yocto`, untagged jobs off, locked to
  the project, and registers with the `glrt-` token; never a legacy registration token or `--tag-list` on register.
- Keeps the token out of the repository and shell history.
- Docker executor, not privileged, not shell; `pull_policy` considered.
- Persistent storage as host-bound volumes for `DL_DIR` and `SSTATE_DIR` under `/srv`, and passes the paths to
  kas/BitBake (`DL_DIR`/`SSTATE_DIR` env or `local_conf_header`).
- States that a host-bound volume is shared by every job on the runner, so the runner is locked to trusted
  projects (or protected), and sizes `concurrent`/`limit` for concurrent BitBake builds sharing the directories.
- File ownership: the kas container's user versus the host directory owner.
- Disk housekeeping: sstate pruning, `clear-docker-cache`.

## gl-secrets

- Removes the values from the file and says they are in Git history, so they must be rotated.
- Moves them to project CI/CD variables that are masked (and hidden), protected, and scoped to the environment;
  or an external manager through `secrets:` and `id_tokens` (Premium).
- Notes masking limits: values in other forms leak; stops echoing the key.
- `DATABASE_URL` may fail masking rules; uses a file variable or a separate password variable.
- Adds `environment:` to the deploy job so environment-scoped variables apply.
- Optional: restricts pipeline variables (minimum role), protected branch for deploy.

## gl-matrix

- `parallel:matrix` with `PYTHON_VERSION: ["3.10", "3.11", "3.12", "3.13"]` and `image: python:$PYTHON_VERSION`.
- pip cache: `PIP_CACHE_DIR` inside the project, `cache:key` per Python version with `files: [requirements-dev.txt]`
  (and `prefix`), optional `fallback_keys`.
- JUnit report kept per job; `when: always` on artifacts so failures still report.
- Adds `rules` or `workflow:rules` only if needed; does not break existing behaviour.
- Optional: `interruptible: true`, `needs` for later stages using `parallel:matrix` syntax.
