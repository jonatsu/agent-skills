# Recovered Evaluation Cases

These cases come from earlier evaluation rounds and are not in any `skills/**/evals/` folder. They are a starting
point for drafting better cases, and their quality varies. Nothing was run again: every result below is the one
recorded at the time, most often from one run per case and model. The cases under `skills/` are judged in
[Which of Our Own Cases Are Worth Reusing](../../research/2026-12-29-testing-agent-skills/our-cases.md).

A behaviour case grades what the agent produces. A trigger case grades which skill a request loads. Scores such as
"0/6 -> 5/6" read "before the skill or wording change -> after it".

## The sets

| Set | Tests | Cases | Run without the skill | Verdict |
| -- | -- | -- | -- | -- |
| [CI/CD](ci-cd-control/requests.md) | Behaviour, for `ci-cd-pipelines` | 8 | Yes, all 8. Missed habits the request never mentions: action pins, cache scope, `workflow:rules`, one deploy at a time. 5 reruns with the skill closed the gaps. | Reuse: real gaps, with fixtures and a graded list. |
| [Make](make-control/requests.md) | Behaviour, for `gnu-make-builds` | 3 | Yes. Missed `.DELETE_ON_ERROR` and related points. | Rewrite: these three show gaps. Three other requests of the round scored full marks and are not kept. |
| [Rust defects](rust-defect-crates/requests.md) | Behaviour, for the `rust-*` skills | 4 | Yes. Scripted scores were level (see below), but the code differed. | Rewrite: grade the gaps the control left open. The crates have to be written again. |
| [Landing documents](landing-documents/requests.md) | Behaviour, for `common-repo-documents` | 4 | Yes. Clear gain on `roadmap` and `security`, moderate on `refresh`, small on `contributing`. | Rewrite around the fixture. `security` and `roadmap` also have versions in the skill's own cases, without a repository. |
| [GitHub and history triggers](github-and-history-triggers/requests.json) | Loading, for `github-ops` and `git-history-investigation` | 17 | Loading only. First round, as subagents: `github-ops` 3 of 9, `git-history-investigation` 0 of 6. Answers were correct without either. Held out: 18 of 18 with both wordings. | Rewrite: keep the history requests and near misses. The held-out GitHub requests are at the ceiling. |
| [Goal triggers](define-goal-triggers/queries.json) | Loading, for `defining-goals` | 15 | Old description against new: project goals 0 of 18 -> 17 of 18, run goals 15 of 15 both, near misses 0 of 12 both. | Reuse. |
| [Delegation-brief triggers](writing-prompts-triggers/queries.json) | Loading, for `writing-prompts` | 8 | Old description against new: headless agent requests 6 of 12 -> 12 of 12, subagent 3 of 3 both, near misses 0 of 9 both. A global rule changed between the two. | Reuse, with personal rules off. |
| [Worktree triggers](worktree-triggers/queries.json) | Loading, for `using-git-worktrees` | 9 | 18 of 18 with both descriptions, with a global rule about worktrees loaded. | Rewrite and rerun without personal rules: saturated as run. |
| [Repository skill routing](repository-skill-routing/requests.json) | Loading, for `repo-setup` and two other skills | 6 | `repo-setup` 0 of 6 -> 5 of 6. Two other description changes loaded nothing. | Reuse `prototype` and `experiment`, rewrite the rest. |

In the trigger files, `expected` names the skill the request should load, and `null` means the skill under test
should stay unloaded.

## Results behind the table

The Rust scores are passed outcomes of `grade.py`, without and with the skills:

| Case | Sonnet, without | Sonnet, with | Opus, without | Opus, with |
| -- | -- | -- | -- | -- |
| `svc` | 5/5 | 5/5 | 5/5 | 5/5 |
| `wrap` | 8/8 | 8/8 | 6/8 | 6/8 |
| `relay` | 2/2 | 2/2 | 2/2 | 2/2 |
| `sbx` | 11/11 | 11/11 | 10/11 | 11/11 |

Each failed outcome came from a narrow check rather than a defect. In the code, the runs with the skills bounded
the shutdown with a timeout, escalated to SIGKILL after a grace period, validated values during deserialization,
and added tests. `relay` showed no difference.

The landing document runs used Sonnet, one per arm. Both arms handled a changelog request equally well, so that
request is not kept. Three trigger sets have fuller records:
[GitHub and history](../2026-11-16-github-and-history-triggers.md),
[project goals](../2026-11-17-define-goal-project-goals.md), and
[repository skill routing](../2026-12-05-repository-skill-routing.md).

## What to change first

- `gh-oidc` (CI/CD): word the request casually, and grade only the unrequested habits: pins, the `sub` format, and
  concurrency.
- `parallel` (Make): grade only atomic generation of the header, `.DELETE_ON_ERROR`, and `--shuffle`.
- `wrap` and `svc` (Rust): grade a job that outlives the drain, a child that calls `setsid`, and a command that
  ignores SIGTERM.
- `roadmap` and `security` (landing documents): move the "what an expert result does" column into a list of graded
  outcomes.
- Trigger sets: run each request as a headless main session without personal instructions, as
  [the evaluation guide](../README.md#comparing-routing-between-skill-sets) describes.

## Fixtures

Files ending in `.fixture` lose that suffix in the workspace. It keeps agents from reading a fixture's `AGENTS.md`
as instructions and keeps formatters off its Markdown. Accounts and local paths in requests read `example/project`
and `/home/user/project`, and every credential in a fixture is fake. The `gh-review` workflow writes its `echo`
step as a block so that the file parses as YAML, which the recorded version did not.

- [Make fixtures](make-control/fixtures/) are complete projects.
- The [CI/CD requests](ci-cd-control/requests.md) say how to assemble a fixture from a shared project.
- [`make-repo.sh`](worktree-triggers/make-repo.sh) builds the worktree fixture.
- The history requests in the GitHub set need a clone of this repository. Its GitHub requests need a repository
  with Actions runs and Dependabot pull requests.
- The `writing-prompts` requests ran in a clean worktree of this repository, with stand-in `codex`, `gemini`, and
  `claude` commands on `PATH` that print that a review found nothing.
- Each repository skill routing request names its folder under
  [`fixtures/`](repository-skill-routing/fixtures/), or `null` for an empty folder.
- The goal requests need no fixture.

## Two requests from a retired skill

`searchable-code` is retired, but two of its trigger cases (commit `08b378e`) read like real requests and suit a
skill about naming or code search:

- "I keep grepping for where we send the webhook and finding nothing useful. Help me sort this out."
- "We build our analytics event names by interpolating the entity and the action. Is that a problem?"

## Not recovered

The Rust crates, their manifests, and their READMEs are lost, apart from import lines that are not worth keeping. No
graded assertions were recorded for the landing documents, so the expected results there are taken from the
recorded verdicts. Run transcripts and workspaces are gone.
