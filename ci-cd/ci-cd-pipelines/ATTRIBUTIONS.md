# Attributions

- Author: Joonas Onatsu
- License: `MIT`

## First-party Sources

### GitHub: GitHub Docs

- Source: <https://docs.github.com/en/actions>, from <https://github.com/github/docs>
- License: `CC-BY-4.0`
- Version: `a5abcc60628c6c32bbfd88b8738131a12ec1a225`, read 2026-12-07

The docs supplied the rules on triggers, token permissions, OIDC subject claims, cache scope and `cache-mode`,
expressions, concurrency queueing, environments and their plan limits, artifacts, and self-hosted runners. Every
rule was written independently; nothing was copied.

### GitHub: GitHub changelog

- Source: <https://github.blog/changelog/2026-06-26-read-only-actions-cache-for-untrusted-triggers/>,
  <https://github.blog/changelog/2026-09-10-control-github-actions-cache-access-with-cache-mode/>, and
  <https://blog.github.com/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2/>
- License: `LicenseRef-No-License`
- Version: read 2026-12-07

The posts supplied the dated changes to cache access for untrusted triggers, `cache-mode`, and the
`pull_request_target` block in public repositories. Nothing was copied.

### GitHub Security Lab

- Source: <https://securitylab.github.com/resources/github-actions-preventing-pwn-requests/> and
  <https://securitylab.github.com/resources/github-actions-new-patterns-and-mitigations/>
- License: `LicenseRef-No-License`
- Version: read 2026-12-07

The articles supplied the split between an unprivileged build and a privileged `workflow_run`, and the cache and
artifact poisoning patterns. Nothing was copied.

### GitLab: GitLab documentation

- Source: <https://docs.gitlab.com/ci/>, from the `doc/` directory of <https://gitlab.com/gitlab-org/gitlab>
- License: `CC-BY-SA-4.0`
- Version: development branch, which named release 19.7, read 2026-12-07

The docs supplied the rules on `rules` and `workflow:rules`, `needs`, manual jobs, includes and components,
caching, ID tokens, CI/CD variables, the `secrets:` keyword and GitLab Secrets Manager, and runner registration and
scope. Every rule was written independently; nothing was copied.

### GitLab: GitLab Runner documentation

- Source: <https://docs.gitlab.com/runner/>, from <https://gitlab.com/gitlab-org/gitlab-runner>
- License: `MIT`
- Version: `main` branch, read 2026-12-07

The docs supplied the registration commands, `config.toml` settings, executor security, and the Docker and
Kubernetes volume rules. Nothing was copied.

## Third-party Sources

### wshobson/agents: cicd-automation plugin

- Source: <https://github.com/wshobson/agents/tree/e66c24f24d475dff3d34cc3042038b4003ced44e/plugins/cicd-automation>
- License: `MIT`
- Version: `e66c24f24d475dff3d34cc3042038b4003ced44e`

The plugin supplied a topic checklist that the skill's scope was checked against. Its examples were not used, and
nothing was copied.
