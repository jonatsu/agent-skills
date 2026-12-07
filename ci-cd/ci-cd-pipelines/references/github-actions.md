# GitHub Actions

Rules for `.github/workflows/` files, current as of 2026-12-07 against docs.github.com and the GitHub changelog.
GitHub Enterprise Server may lack the dated features; check its version first.

## Triggers and Untrusted Input

- Run pull request checks on `pull_request`. It runs fork code with a read-only token and no secrets.
- Avoid `pull_request_target` and `workflow_run` around untrusted code: both run with secrets and a write token.
  When a privileged step must follow a fork build, build unprivileged on `pull_request`, then let a `workflow_run`
  job read the artifact as untrusted data: validate it, and unpack it into a temporary directory.
- From 2026-12-02, public repositories block `pull_request_target` unless an event policy allows it. A workflow
  that relied on it stops running there.
- Map a contributor-controlled value, such as `github.event.pull_request.title` or `github.head_ref`, to `env:` and
  quote the shell variable. Never interpolate `${{ }}` into `run:`.

## Token and Pins

- Set `permissions: contents: read` at the top, then grant more per job. Naming any scope sets every unnamed scope
  to `none`, and `permissions: {}` removes them all.
- Set `persist-credentials: false` on `actions/checkout` unless a later step pushes.
- Dependabot updates a SHA pin when the version sits in a same-line comment, but raises vulnerability alerts only
  for version references. Where the instance supports it, a workflow lockfile (`gh actions-lock`, written to
  `.github/workflows/actions.lock`) also pins what each action pulls in. It does not pin reusable-workflow calls.

## OIDC

- Grant `id-token: write` only to the job that needs a token.
- The `sub` claim depends on the job. A job with `environment:` gets `repo:<owner>/<repo>:environment:<name>`, a
  `pull_request` job gets `...:pull_request`, and other jobs get `...:ref:<ref>`. Repositories created after
  2026-07-15 get an ID-based form, such as `repo:octo-org@123456/octo-repo@456789:ref:refs/heads/main`, and an
  organisation can customise the claim. Check the repository's format before writing the trust condition.
- Condition the cloud role on `aud` and an exact `sub`. A `repo:<owner>/<repo>:*` wildcard admits every branch,
  pull request, and environment. An `environment` subject carries no ref, so also restrict the environment's
  deployment branches and tags.

## Cache

- A run restores caches from its own branch, the pull request's base branch, or the default branch. A cache saved
  by a pull request run belongs to its merge ref and serves only reruns of that pull request. So trigger on `push`
  to the default branch as well as `pull_request`, so pull requests find a warm cache.
- Runs from `pull_request_target`, `issue_comment`, and `workflow_run` read default-branch caches but cannot write
  them. Leave `cache-mode` unset in those workflows, because a `write` mode reopens cache poisoning.
- Use the `setup-*` action's `cache:` input with `cache-dependency-path` set to the lock file, or `actions/cache`
  keyed on `hashFiles(<lock file>)`. `hashFiles` returns an empty string when nothing matches, so check the path.
- Unused caches expire after 7 days; a repository holds 10 GB by default.

## Jobs, Matrix, and Artifacts

- Give each job `timeout-minutes`, because the default is 360.
- `always()` also runs after cancellation and after failure. Gate a publish or deploy on success and on the ref,
  as in `if: github.event_name == 'push' && github.ref == 'refs/heads/main'`. Use `!cancelled()` for cleanup.
- Quote an `if:` that starts with `!`, or wrap it in `${{ }}`. The `secrets` context is unavailable in `if:`.
- `needs.<job>.outputs` reaches only jobs listed in `needs`.
- Give each matrix leg's artifact a unique name, such as `report-${{ matrix.python }}`. upload-artifact v4 and later
  fail on a duplicate name.
- A composite action has no `secrets` context. Pass a secret in as an input, or use a reusable workflow.

## Environments and Deploys

- Required reviewers and wait timers work in private repositories only on Enterprise plans. On Free, Pro, and Team
  they work only in public repositories, and a repository that turns private on Free silently drops them. Tell the
  user which gate their plan actually enforces.
- Serialise deploys with `concurrency: { group: deploy-<env>, cancel-in-progress: false }`. By default a newer run
  replaces a pending one, which suits deploying the latest commit. Where every run must deploy, add `queue: max`,
  which keeps up to 100 pending runs where the platform supports it.
- Publish packages with OIDC trusted publishing where the registry supports it, such as PyPI, and npm from
  GitHub-hosted runners, instead of a stored token.

## Self-Hosted Runners

Keep self-hosted runners off public repositories. Run them ephemeral (`--ephemeral` or just-in-time), one job per
runner, and group them by trust level.
