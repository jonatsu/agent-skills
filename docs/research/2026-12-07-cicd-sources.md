# CI/CD Sources for GitHub Actions and GitLab CI

## Scope

This note collects primary-source rules for a skill on GitHub Actions and GitLab CI. Read date is 2026-12-07 for every
GitHub and GitLab page. The GitLab pages track the development branch and mention release 19.7, so features marked
19.5 or later may not exist on a Self-Managed instance yet. Most page text came through a summarising fetcher, which
paraphrases and caps quotes; confirm any wording you copy against the linked page. Statements marked **[Inference]**
are mine, not the source's. `version-control/github-ops/references/actions-basics.md` already covers job isolation,
fork `pull_request` tokens, token permissions that cannot be elevated, chained events, required-check names and the
basic pinning advice, so this note skips them.

## Rules by topic

### GitHub Actions

#### Structure, matrix, outputs

- A matrix creates at most 256 jobs per run. `fail-fast` defaults to `true`, and `max-parallel` defaults to as many as
  runners allow. A job's default `timeout-minutes` is 360
  ([workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)).
- `exclude` needs only a partial match, and all `include` entries are processed after `exclude`. A dynamic matrix reads
  a JSON job output with `fromJSON(needs.<job>.outputs.<name>)` ([job
  variations](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations)).
- If a needed job fails, dependents are skipped unless they carry a conditional such as `always()`. A job output is at
  most 1 MB, and an empty-string output is not set (workflow syntax, above).
- `defaults.run` takes no contexts or expressions, and a job-level default overrides a workflow-level one (workflow syntax).
- `concurrency` takes a group string or expression, case-insensitive. `cancel-in-progress: true` cancels the running
  run (workflow syntax).

#### Cache

- Only `push`, `workflow_dispatch`, `repository_dispatch`, `delete`, `registry_package`, `page_build` and `schedule` may
  write the default branch's caches. `pull_request_target`, `issue_comment` and `workflow_run` get read-only access,
  and a blocked save only logs a warning. `pull_request` is unaffected
  ([dependency caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching),
  [changelog 2026-06-26](https://github.blog/changelog/2026-06-26-read-only-actions-cache-for-untrusted-triggers/)).
- `cache-mode` (`read`, `write`, `write-only`, `none`) is set per workflow or job, and the job wins. A called workflow
  cannot get more than its caller granted. Generally available 2026-09-10
  ([changelog](https://github.blog/changelog/2026-09-10-control-github-actions-cache-access-with-cache-mode/)).
- Runs cannot restore caches from child or sibling branches. Unused caches are removed after 7 days, and the default
  limit is 10 GB per repository, adjustable in settings
  ([repository settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)).
- Restore keys are tried in order and the newest partial match wins (dependency caching).

#### Reuse

- A reusable workflow declares `on: workflow_call`, sits directly in `.github/workflows`, and is called with `uses:` at
  job level. Nesting is capped at ten levels, loops are forbidden, and secrets pass only to the directly called
  workflow unless `secrets: inherit` is used inside one organisation or enterprise
  ([reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows)).
- Pick a reusable workflow for multi-job flows, other runners, secrets or per-step logs. Pick a composite action for
  steps inside a caller's job. A composite action cannot use secrets and shows as one log step
  ([comparison](https://docs.github.com/en/actions/concepts/workflows-and-actions/reusing-workflow-configurations)).
- A composite action needs `runs.using: composite`, and every `run` step needs `shell`. Use the `inputs` context, not
  `INPUT_` variables ([metadata syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/metadata-syntax)).
- `needs.<job>.outputs` covers only direct dependencies, not dependencies of dependencies
  ([contexts](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts)).

#### Environments and deployment gates

- Required reviewers: up to six, with an optional self-review block. Wait timer: 1 to 43,200 minutes. Branch and tag
  rules and administrator bypass also exist. A job cannot read environment secrets until every rule passes
  ([environments reference](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)).

#### Secrets and OIDC

- Secrets are limited to 48 KB. Precedence runs environment, then repository, then organisation. Avoid JSON or YAML
  blobs as secret values because masking handles them badly
  ([secrets](https://docs.github.com/en/actions/reference/security/secrets),
  [secure use](https://docs.github.com/en/actions/reference/security/secure-use)).
- OIDC needs `id-token: write` in the job. Define at least one trust condition on the cloud side. Prefer `sub` bound to
  an environment or ref, and use `repository_id` claims where renames matter
  ([OIDC reference](https://docs.github.com/en/actions/reference/security/oidc),
  [AWS how-to](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)).
- A third-party reusable workflow in another organisation needs `id-token: write` set explicitly by the caller (OIDC reference).

#### Artifacts

- `upload-artifact` v7 (README on main): names are immutable and a duplicate name fails unless `overwrite: true`. Hidden
  files are skipped (`include-hidden-files: false`). A job may create 500 artifacts. Zip upload drops file permissions
  ([README](https://github.com/actions/upload-artifact/blob/main/README.md)).
- Artifacts, logs and runs are kept 90 days by default. Public repositories can set 1 to 90 days, private ones 1 to
  400 (repository settings).

#### Self-hosted runners

- Use ephemeral runners (`--ephemeral` or just-in-time) for autoscaling. Without auto-update you must update within 63
  days ([runner reference](https://docs.github.com/en/actions/reference/runners/self-hosted-runners)).
- Self-hosted runners "should almost never be used for public repositories". Separate them into runner groups (secure use).

#### Expressions

- `success()` is the implicit default. `always()` also runs after cancellation. `hashFiles` returns an empty string if
  nothing matches. String comparison ignores case
  ([expressions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions)).
- The `secrets` context is unavailable in `if`. An `if` that starts with `!` must be quoted or wrapped in `${{ }}`
  (workflow syntax, metadata syntax).

#### Supply-chain hardening

- Set the default `GITHUB_TOKEN` to read for contents, then raise per job. Naming any scope in `permissions:` sets all
  unnamed scopes to `none`, and `permissions: {}` disables all (secure use, workflow syntax). New personal repositories
  default to read for `contents` and `packages`, and organisation repositories inherit the organisation setting
  (repository settings).
- Pin actions to a full commit SHA from the action's own repository, not a fork. Dependabot keeps SHA pins current when
  the version sits in a same-line comment, but raises vulnerability alerts only for semver references (secure use).
- A workflow dependency lockfile (`.github/workflows/actions.lock`, made with `gh actions-lock`) pins actions and their
  transitive dependencies with repository identity checks. It satisfies the full-SHA policy, but it does not pin
  reusable-workflow calls
  ([lockfiles](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles); the path and the
  `gh actions-lock` command checked directly on 2026-12-07). The page states no release date, plan, or GitHub
  Enterprise Server availability; a general availability of 2026-10-28 comes only from a search summary.
- Avoid `pull_request_target` and `workflow_run` with untrusted code. Treat artifacts from other workflows as untrusted
  ([pull_request_target guide](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target)).

### GitLab CI

#### Structure and rules

- Default stages are `.pre`, `build`, `test`, `deploy`, `.post`. A job without `stage` runs in `test`. `needs:` takes up
  to 50 jobs, and `needs: []` starts a job at once. `parallel:matrix` allows up to 200 permutations
  ([YAML reference](https://docs.gitlab.com/ci/yaml/)).
- `rules` evaluate in order, the first match wins, and no match drops the job. Variable expressions use `==`, `!=`,
  `=~` and `!~`. Regex must sit inside `/.../` and uses RE2 syntax
  ([job rules](https://docs.gitlab.com/ci/jobs/job_rules/)).
- `only` and `except` are deprecated in favour of `rules`, with no removal date
  ([deprecated keywords](https://docs.gitlab.com/ci/yaml/deprecated_keywords/)).
- Use `workflow:rules` to choose which pipelines exist and to avoid duplicates between branch and merge request
  pipelines (job rules, YAML reference).

#### Cache and artifacts

- Cache is per job and opt-in. Without a key, all jobs share the `default` key. Use `cache:key:files` for lockfile keys
  and `fallback_keys` (up to five) for misses. `policy: pull` suits parallel readers
  ([caching](https://docs.gitlab.com/ci/caching/)).
- Protected refs get separate `-protected` caches (a Maintainer-started pipeline, 18.4.5). Caching "isn't guaranteed to
  always work" (caching).
- Artifacts default to the instance's expiry setting, 30 days per the caching page. Expired artifacts make later jobs
  fail with a "could not retrieve the needed artifacts" error. The latest artifacts per ref are kept unless disabled
  ([job artifacts](https://docs.gitlab.com/ci/jobs/job_artifacts/)).
- With `needs`, a job downloads artifacts only from the listed jobs. Do not combine `dependencies` with `needs`
  (YAML reference).

#### Reuse

- `include` types: `local`, `project`, `remote`, `template`, `component`. Hashes merge deeply and arrays are replaced.
  At most 150 nested includes. Variables cannot be used in `include`
  ([includes](https://docs.gitlab.com/ci/yaml/includes/)).
- `extends` merges hashes but not arrays. Avoid more than three levels, eleven is the maximum. Anchors stop at the file
  border, so use `!reference` or `extends` across includes
  ([YAML optimisation](https://docs.gitlab.com/ci/yaml/yaml_optimization/)).
- A component lives under `templates/`, declares `spec:inputs`, and is called as `include: component: <host>/<path>/<name>@<version>`.
  The version may be a commit SHA (preferred), tag, branch or `~latest`. Components work only within one GitLab
  instance, and GA was 17.0 ([components](https://docs.gitlab.com/ci/components/)).
- Typed inputs (`$[[ inputs.x ]]`) are GA since 17.0 and are fixed at pipeline creation. Pipeline inputs came in 17.11,
  and inputs are recommended over pipeline variables since 17.7 ([inputs](https://docs.gitlab.com/ci/inputs/)).

#### Environments and gates

- Protected environments (Premium and Ultimate) restrict who may deploy. Deployment approvals (Premium and Ultimate)
  block until approved, then a manual start is still needed. By default the pipeline triggerer cannot approve
  ([protected environments](https://docs.gitlab.com/ci/environments/protected_environments/),
  [approvals](https://docs.gitlab.com/ci/environments/deployment_approvals/)).
- Use `resource_group` to serialise deployments across pipelines. Deployment jobs should not be `interruptible`
  (YAML reference).

#### Secrets, OIDC, tokens

- `id_tokens:` issues JWTs with one `aud` per token. Trust policies should combine `sub` with `project_id` and
  `namespace_id`, and use `ref_protected`. Do not trust `user_login` or `user_email` alone
  ([ID tokens](https://docs.gitlab.com/ci/secrets/id_token_authentication/)).
- Mask, hide and protect variables, or better, use an external secrets manager
  ([pipeline security](https://docs.gitlab.com/ci/pipeline_security/)).
- `CI_JOB_TOKEN` defaults to the triggering user's access, and a project's allowlist includes only itself. Git push with
  the job token is off by default
  ([job token](https://docs.gitlab.com/ci/jobs/ci_job_token/)).
- Restrict pipeline variables with the "minimum role" setting (17.1). GitLab.com defaults new projects to `no_one_allowed`
  since 17.7 ([variables](https://docs.gitlab.com/ci/variables/)).

#### Runners

- Shell executors carry the highest risk. Avoid privileged Docker mode, and do not share non-ephemeral runners
  across trust levels ([runner security](https://docs.gitlab.com/runner/security/)). The page's `MaxBuilds = 1`
  applies to Docker Machine, deprecated in 17.5 with removal planned for 20.0; its replacement, Docker Autoscaler
  (GA 17.1), uses `max_use_count = 1`
  ([Docker Autoscaler](https://docs.gitlab.com/runner/executors/docker_autoscaler/)).
- The "Protected" runner checkbox limits a runner to protected refs
  ([configure runners](https://docs.gitlab.com/ci/runners/configure_runners/),
  [runner scope](https://docs.gitlab.com/ci/runners/runners_scope/)). Registration tokens were deprecated in 15.6
  (a search summary only), are off by default from 17.0, and the runner register page plans their removal for 20.0
  ([register](https://docs.gitlab.com/runner/register/)).

#### Supply chain

- Pin includes to a SHA, protected tag or component version. Treat versionless includes, including remote ones, as
  unsafe. Pin images by digest, and avoid variables in image names
  ([pipeline security](https://docs.gitlab.com/ci/pipeline_security/)).
- `include:remote` supports `integrity` with a SHA256 hash (YAML reference).

## Traps agents commonly get wrong

### GitHub

- **`${{ }}` inside `run:`.** Symptom: PR titles or branch names run as shell. Fix: map the value to an `env:` variable
  and quote the shell variable, or pass it as an action input
  ([script injections](https://docs.github.com/en/actions/concepts/security/script-injections), secure use).
- **`pull_request_target` plus PR checkout.** Symptom: fork code runs with secrets and a write token. Fix: use
  `pull_request`, or split into an unprivileged build and a privileged `workflow_run`. Checkout v7 refuses fork code
  there unless `allow-unsafe-pr-checkout: true`
  ([checkout README](https://github.com/actions/checkout/blob/main/README.md),
  [Security Lab](https://securitylab.github.com/resources/github-actions-preventing-pwn-requests/)).
- **Public-repo `pull_request_target` stops running.** Symptom: runs blocked. Cause: from 2026-12-02 it is blocked by
  default in public repositories without an event policy allowing it; private and internal repositories are not
  affected ([changelog](https://blog.github.com/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2/),
  dated 2026-11-02, checked directly on 2026-12-07).
- **`permissions: {}` as a cache fix.** Symptom: a low-privilege workflow poisons a shared cache. Fix: read-only default
  tokens since 2026-06-26, plus explicit `cache-mode`
  ([Security Lab, 2025-01](https://securitylab.github.com/resources/github-actions-new-patterns-and-mitigations/)).
- **Artifact poisoning in `workflow_run`.** Symptom: privileged job runs attacker files. Fix: validate downloads and
  unzip into a temporary directory (Security Lab, above).
- **Mutable tags.** Symptom: moved tag runs new code. Fix: full SHA with a version comment, or a lockfile
  (secure use, lockfiles).
- **Environment rules silently dropped.** Symptom: a public repository turns private on Free and approvals vanish.
  Source: protection rules and environment secrets are ignored
  ([manage environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)).
- **Unconditioned OIDC trust.** Symptom: any repository can assume the role. Fix: condition on `sub` and `aud`. A
  wildcard on `repo:org/repo:*` matches every branch, PR merge ref and environment (AWS how-to). Repositories created
  after 2026-07-15 use an ID-based `sub` format, such as `repo:octo-org@123456/octo-repo@456789:ref:refs/heads/main`
  (OIDC reference).
- **`always()` after cancellation.** Symptom: cleanup or deploy runs on a cancelled run. **[Inference]** use
  `!cancelled()` where the docs list `cancelled()` as a status function (expressions).
- **Artifact name collisions.** Symptom: v4+ upload fails in a matrix. Fix: unique names per matrix leg
  (upload-artifact README).
- **Composite action secrets.** Symptom: empty secret inside a composite. Fix: pass the value as an input. **[Inference]**
  from the missing `secrets` context (contexts).

### GitLab

- **`only`/`except` in new pipelines.** Fix: `rules` and `workflow:rules`
  (deprecated keywords).
- **Final `when` rule creates duplicate pipelines.** Fix: `workflow:rules`, and avoid a last bare `when`
  ([job rules](https://docs.gitlab.com/ci/jobs/job_rules/)).
- **`rules:changes` always true.** Symptom: job runs on new branches, tags and schedules. Fix: `changes:compare_to`
  ([troubleshooting](https://docs.gitlab.com/ci/jobs/job_troubleshooting/)).
- **Quoting in `rules:if`.** Variables unquoted, strings quoted. `$VAR == null` tests undefined, `$VAR == ""` tests
  empty. `!` negates emptiness only, not `"false"` (troubleshooting, job rules).
- **`needs` on a job that `rules` may drop.** Symptom: pipeline creation fails. Fix: `needs:optional: true`
  ([needs](https://docs.gitlab.com/ci/yaml/needs/)).
- **Manual deploy that does not block.** Symptom: pipeline passes without deploy. Fix: `allow_failure: false`. See
  the corrected default below.
- **Merge request pipelines never start.** Cause: `rules` pulled in through `include` do not enable them. Put the
  `merge_request_event` condition in `.gitlab-ci.yml` itself
  ([MR pipelines](https://docs.gitlab.com/ci/pipelines/merge_request_pipelines/)).
- **Secrets in fork merge requests.** Fork pipelines run in the fork and cannot reach protected resources. Reviewers
  must check changes before running one in the parent (MR pipelines).
- **Array merging.** `extends` and `include` replace arrays such as `script` and `rules`. Use `!reference`
  (YAML optimisation).
- **Legacy tokens.** `CI_JOB_JWT*` variables were announced for removal in 15.9 and removed in 17.0, so use
  `id_tokens`
  ([deprecation entry](https://gitlab.com/gitlab-org/gitlab/-/blob/master/data/deprecations/15-9-JWT-OIDC.yml)).
- **GitLab Functions (`run:`, formerly CI/CD steps).** The page marks them Experimental with breaking changes, and
  `run:` excludes `script` ([functions](https://docs.gitlab.com/ci/steps/)). Do not generate them by default.

## Known facts, verified or corrected

1. **Confirmed.** Untrusted triggers get read-only default-branch caches. The trigger list is `pull_request_target`,
   `issue_comment` and `workflow_run`. An explicit `cache-mode` can reopen write access, and GitHub adds a warning
   (dependency caching, the 2026-06-26 and 2026-09-10 changelogs).
2. **Confirmed.** On Free, Pro and Team, required reviewers (and wait timers) work only in public repositories. Pro and
   Team can still create environments in private repositories, and environment secrets on Free work only in public
   ones. The page implies, but does not name, Enterprise plans for private required reviewers
   (environments reference, manage environments).
3. **Confirmed.** GitLab 18.3 made new project, group and instance variables Masked by default. Hidden variables came
   in 17.4 behind a feature flag and became generally available in 17.6 for projects and groups; "Masked and hidden"
   reached the instance level in 19.0 ([variables](https://docs.gitlab.com/ci/variables/)).
4. **Confirmed.** `cache:key:files` and `fallback_keys` exist, and `fallback_keys` takes up to five entries.
   **Correction:** the reference allows up to 10 files per key only from 19.5 behind a default-off flag. **[Inference]**
   the default limit is two. `files_commits` hashes the latest commit per file and takes two paths. The pages show no
   introduction version for either keyword.
5. **Corrected.** `allow_failure` defaults to `true` for `when: manual` outside `rules`, and to `false` for
   `when: manual` inside `rules`. A blocking manual job stops later stages and shows the pipeline as blocked
   ([job control](https://docs.gitlab.com/ci/jobs/job_control/), YAML reference).
6. **Confirmed, with a limit.** `needs.<job>.outputs` requires listing the job, and only direct dependencies appear
   (contexts).

## Third-party sources (ideas only, nothing copied)

Licences were read from each LICENSE file at the pinned commit.

- **netresearch/github-project-skill**, commit `f4ba495b1db2396e5065e06f514b018cc98e41e1`
  ([tree](https://github.com/netresearch/github-project-skill/tree/f4ba495b1db2396e5065e06f514b018cc98e41e1)).
  Split licence: content under `LICENSE-CC-BY-SA-4.0`, code under `LICENSE-MIT`. Verdict: no prose usable. Strong on
  branch protection and failure diagnosis, thin on hardening.
- **wshobson/agents `plugins/cicd-automation`**, commit `e66c24f24d475dff3d34cc3042038b4003ced44e`
  ([tree](https://github.com/wshobson/agents/tree/e66c24f24d475dff3d34cc3042038b4003ced44e/plugins/cicd-automation)).
  MIT (Seth Hobson, 2024). Four skills as a topic checklist only. Its GitLab skill uses `only:`, no `needs` or `id_tokens`.
  Its GitHub skill uses tag pins, lacks `permissions:`, stores AWS keys, and a security-events upload lacks the scope.
- **github/awesome-copilot `skills/github-actions-hardening`**, commit `8d5f0a6ce22af2bf95525d1a547fc59793f5cf9e`
  ([SKILL.md](https://github.com/github/awesome-copilot/blob/8d5f0a6ce22af2bf95525d1a547fc59793f5cf9e/skills/github-actions-hardening/SKILL.md)).
  MIT (GitHub, Inc.). Good: reasons about trust boundaries and avoids calling fork `pull_request` dangerous. Weak: no
  cache, lockfile or OIDC `sub` guidance.
- **akin-ozer/cc-devops-skills `gitlab-ci-generator`**, commit `276af751e659315aaf56d3ad13d7c26f4e72e28a`
  ([SKILL.md](https://github.com/akin-ozer/cc-devops-skills/blob/276af751e659315aaf56d3ad13d7c26f4e72e28a/devops-skills-plugin/skills/gitlab-ci-generator/SKILL.md)).
  Apache-2.0 (licence file carries no copyright line). Good: `rules` and `needs` only, validation gates. Weak: no components
  or `id_tokens`, stale image tags, a Trivy gate that never blocks.
- Reviews of the last two rely on a summarising fetcher, so recheck before citing a specific defect.

## Open questions

- Does the lockfile reach every plan and GitHub Enterprise Server? The how-to names Enterprise Cloud, while a search
  summary of the changelog lists Free and Team. I did not fetch the changelog entry.
- How to write the event policy that allows `pull_request_target`? The "control workflow execution" page was not read.
- Are GitHub immutable releases for actions GA, and how do consumers verify them? The page says neither.
- The 19.5 and 19.7 GitLab items are probably unreleased. Check the installed GitLab version before using them.
- Not researched: GitLab merge trains, parent and child pipeline design, GitHub merge queue behaviour, larger runners,
  Actions policy settings for allowed actions, and the GitHub scoped-secrets roadmap item.
