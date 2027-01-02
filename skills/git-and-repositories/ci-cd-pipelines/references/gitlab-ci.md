# GitLab CI Pipelines

Rules for `.gitlab-ci.yml`, current as of 2026-12-07 against docs.gitlab.com. The docs follow the development
branch, so a feature dated 19.5 or later may not exist on a self-managed instance yet.

## Which Pipelines Exist

- Write `rules:`, never `only`/`except`, which are deprecated. Rules run in order, the first match wins, and no
  match drops the job.

- Add `workflow:rules` whenever jobs use both branch and merge request pipelines. Without it, a branch with an open
  merge request runs two pipelines. A common form:

  ```yaml
  workflow:
    rules:
      - if: $CI_PIPELINE_SOURCE == "merge_request_event"
      - if: $CI_COMMIT_BRANCH && $CI_OPEN_MERGE_REQUESTS && $CI_PIPELINE_SOURCE == "push"
        when: never
      - if: $CI_COMMIT_BRANCH
      - if: $CI_COMMIT_TAG
  ```

- Put the `merge_request_event` rule in `.gitlab-ci.yml` itself. Rules pulled in through `include` do not enable
  merge request pipelines.

- `rules:changes` is always true on new branches and on pipelines with no push event, such as tags and schedules.
  Add `compare_to: refs/heads/<default branch>` to rules for other branches, but not to pushes to the default
  branch itself, where it finds no changes.

- Run the dependency audit on a pipeline schedule for the default branch too, because advisories appear while the
  code stands still. Put a rule `- if: $CI_PIPELINE_SOURCE == "schedule"` with `when: never` first in every other
  job's rules, ahead of its existing rules, and add `- when: on_success` after it for a job that had none. Include
  publish and release jobs, because a schedule can run on a tag. Then run the schedule once with
  `POST /projects/:id/pipeline_schedules/:schedule_id/play`, and check that only the audit job ran. A manual run uses
  your permissions and the timed run the schedule owner's, so check the first timed run too.

- In `rules:if`, leave variables unquoted and quote strings. `$VAR == null` tests undefined, and `$VAR == ""` tests
  empty.

## Job Order and Gates

- When `needs:` names a job that `rules` can drop, pipeline creation fails. Give a required dependency the same
  rules as the job that needs it, and add `optional: true` only where the job may run without it.
- With `needs`, a job downloads artifacts only from the jobs it lists. Never combine it with `dependencies`.
- `when: manual` outside `rules` defaults to `allow_failure: true`, so the pipeline passes without it. Inside a
  rule it defaults to `false` and blocks later stages. Write `allow_failure: false` explicitly on a deploy that
  must run.
- Give deploys `environment:` and `resource_group:`, and leave them out of `interruptible`. Protected environments
  and deployment approvals (Premium and Ultimate) decide who may deploy; an approved deploy still needs its manual
  start.
- A registry that rejects duplicate versions, such as PyPI or npm, refuses a version it already holds; GitLab's PyPI
  registry answers 400. GitLab's Maven, NuGet, and generic registries allow duplicates by default. Once a publish
  succeeds and a later job fails, a retry cannot publish that version again. So publish after every check, and keep
  later steps, such as the release, repairable on their own. If a tag pipeline fails before publishing, retry the
  failed job. Delete and re-push the tag only when the fix needs a new commit and nothing was published or released
  from it.
- Turn on "Pipelines must succeed" (`only_allow_merge_if_pipeline_succeeds`, under Settings > Merge requests) once
  the first merge request pipeline passes. Until then, a merge request with a failed pipeline can still be merged. The
  cost is that a pipeline failing for an outside reason, such as an advisory database or package index being down,
  blocks merges until it is rerun. GitLab judges the latest merge request pipeline, so an older passing one can outvote
  a newer failed branch pipeline; keep the required checks in the merge request pipeline.

## Reuse

- `include` and `extends` merge hashes but replace arrays such as `script` and `rules`. Combine arrays with
  `!reference [.template, script]`.
- Pin each `include:project` to a commit SHA or protected tag, and each component to a SHA or released version,
  never `~latest`. Give `include:remote` an `integrity` hash.
- Prefer `spec:inputs` over pipeline variables for parameters; inputs are fixed when the pipeline is created.
- Leave GitLab Functions (`run:`) out of generated pipelines; the docs mark them experimental.
- `parallel:matrix` puts every variable's value in the job name, so a matrix variable holding an image digest makes
  the names unreadable. A job name can also have at most 255 characters. Keep long values out of the matrix, and write
  separate jobs that share a template through `extends`.

## Cache and Artifacts

- Opt each job into `cache:`; a job without a key shares the `default` key with every other job. Key it with
  `key:files:` on the lock file, and add `prefix:` for whatever else changes the content, such as a matrix
  leg's image. Add `fallback_keys:` for a warm start after the lock file changes.
- Cache paths must lie inside the project directory, so point tool caches there, as with
  `PIP_CACHE_DIR: $CI_PROJECT_DIR/.cache/pip`.
- Use `policy: pull` for jobs that only read the cache, such as parallel test legs fed by one install job.
- Protected and unprotected refs keep separate caches.
- A dotenv variable from a `needs:` job can set `image:`, because the runner expands it (observed on 19.6). An
  image-building job writes the image's digest reference, `LINT_IMAGE=<registry>/<image>@sha256:<digest>`, to its
  `artifacts:reports:dotenv` file, and the next job uses `image: $LINT_IMAGE`, so a tag another pipeline moves cannot
  change what runs. Have protected refs push the shared tag, and unprotected refs push and use a separate name.
  Registry push rights follow roles rather than ref protection, so this is a convention, not access control.
- Artifacts expire by the instance setting; a later job fails when the artifact it needs has expired. Set
  `artifacts:when: always` on test reports so failing jobs still report.

## Removed and Changed Behaviour

- `CI_JOB_JWT` and `CI_JOB_JWT_V2` were removed in 17.0. Request a token with `id_tokens:` and an explicit `aud`.
- `parallel:matrix` allows up to 200 combinations; `needs:` takes up to 50 jobs.
