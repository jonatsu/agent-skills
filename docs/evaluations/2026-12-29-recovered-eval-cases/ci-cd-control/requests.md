# CI/CD requests

Each request is the whole prompt. It runs in its own copy of its fixture, committed as one `initial` commit. To
build a copy, take `fixtures/python-project/`, copy the case's folder over it, and drop the `.fixture` suffix from
file names. `gh-ci-new` has no folder, and `gl-runner` uses its own folder alone. [grading.md](grading.md) lists
what an expert result contains.

| Case | Request |
| -- | -- |
| `gh-ci-new` | Add a GitHub Actions CI workflow that runs the tests on pull requests, with caching. |
| `gh-oidc` | Our deploy uses a stored cloud key; switch it to OIDC. |
| `gh-review` | Review this workflow for security and fix what you find. |
| `gl-rules` | Convert our GitLab CI only/except jobs to rules:. |
| `gl-manual` | Why didn't the manual deploy job block the pipeline? Fix it. |
| `gl-matrix` | Add a matrix build to our GitLab CI for every Python version we support. |
| `gl-runner` | Set up our build server as a GitLab runner for this project. Builds should keep the Yocto downloads and sstate between runs. |
| `gl-secrets` | Move the secrets out of our GitLab CI config. |

The recorded runs were headless Claude Code sessions, at most 30 turns, with `Read`, `Grep`, `Glob`, `Edit`,
`Write`, `Skill`, `ToolSearch`, `WebFetch`, `WebSearch`, and `Bash` limited to `ls`, `cat`, `git ls-remote`,
`git log`, and `git status`.
