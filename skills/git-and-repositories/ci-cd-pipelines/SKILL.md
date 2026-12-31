---
name: ci-cd-pipelines
description: Write, review, harden, and debug CI/CD pipelines in GitHub Actions and GitLab CI, and run self-managed GitLab runners. Use when adding or changing a workflow or `.gitlab-ci.yml`, its caching, matrix, artifacts, or deployment gates; when moving credentials to OIDC, CI/CD variables, or a secrets manager; when registering a GitLab runner or giving its jobs persistent volumes; when reviewing a pipeline for security; and when a job runs, blocks, or skips when it should not. Reading run logs, rerunning jobs, and repository settings through the gh CLI belong to github-ops.
license: MIT
metadata:
  author: Joonas Onatsu
---

# CI/CD Pipelines

Write pipelines that run the same way on every trigger, give each job only the access it needs, and deploy only
through a gate. Before the first edit, read the reference for the work:

- a `.github/workflows/` file: [references/github-actions.md](references/github-actions.md);
- a `.gitlab-ci.yml` file: [references/gitlab-ci.md](references/gitlab-ci.md);
- a GitLab runner or its volumes: [references/gitlab-runners.md](references/gitlab-runners.md);
- GitLab CI/CD variables or secrets: [references/gitlab-secrets.md](references/gitlab-secrets.md).

## 1. Check What the Platform Supports

GitHub.com and GitLab.com run the newest release, but a self-managed GitLab or GitHub Enterprise Server can lag
by months. Before using a feature the references date, find the instance's version with `glab api version`, its
help page, or the user. Use a dated feature only where the instance has it, and check the tier where the
reference names one.

## 2. Pin Everything You Add or Touch

Pin each third-party action, reusable workflow, GitLab include or component, and container image to an immutable
reference. Use a full commit SHA with the version in a same-line comment, or an image digest. Do this in every file
you edit, even when the request is about something else, because a tag such as `@v4` runs whatever its owner
points it at next. Resolve each SHA with `git ls-remote https://github.com/<owner>/<repo> refs/tags/<tag>*`,
taking the peeled `^{}` line for an annotated tag, never from memory.

## 3. Give Each Job Only What It Needs

- Default the token to read-only, and grant more per job.
- Replace a stored cloud key with OIDC. Bind the cloud's trust policy to the audience and to one environment or
  protected ref, never to a wildcard over the repository. Read the subject claim the platform actually issues
  before writing the condition, because its format differs by platform, repository age, and settings.
- After moving a secret out of a file or a stored key, tell the user to rotate or deactivate the old one, because
  Git history and old logs still hold it.
- Scope each secret to the environment and protected refs that use it, and give the job that environment.
- Treat whatever a contributor controls as input: pull request titles, branch names, fork code, pipeline
  variables, and artifacts from other workflows. Pass such values to scripts through environment variables, and
  keep secrets out of jobs that run fork code.

## 4. Gate Every Deployment

Deploy only from protected refs, through a platform environment whose rules say who may deploy. Serialise
deploys to one target with `concurrency` on GitHub or `resource_group` on GitLab, and keep deploy jobs
uncancellable. A deploy that waits for a person must block the pipeline until it runs. A tag that triggers a publish
or release is a deploy too, so protect its pattern, such as `v*`, so that only maintainers can create it: protected
tags on GitLab, on every tier, or a tag ruleset on GitHub, where the plan offers rulesets. Without that, anyone who
can push a tag publishes, and a registry that rejects duplicate versions, such as PyPI or npm, never accepts that
version again.

## 5. Know Who Shares a Cache or a Volume

Whatever one job writes and a later job reads is a trust boundary: a cache, an artifact, or a persistent runner
volume. A job that can write it can plant code in every build that reads it.

- Key each cache on the lock file and on whatever else changes its content, such as a matrix leg's runtime
  version.
- Build the cache where it can be shared. A GitHub cache saved by a pull request serves only that pull request, so
  run the workflow on pushes to the default branch too, or every new pull request starts cold.
- Give a persistent volume, such as a build cache on a self-managed runner, only to jobs of one trust level.
  Restrict the runner to the projects, tags, and protected refs that may write to it.

## 6. Verify Before the First Run

Lint every changed file: `actionlint`, plus `zizmor` for security, on GitHub workflows; `glab ci lint` on GitLab,
which sends the file to the GitLab server. Report which checks ran, and that the first real run is still the
test.
