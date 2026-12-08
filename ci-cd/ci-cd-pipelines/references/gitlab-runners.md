# GitLab Runners

Rules for adding a self-managed runner and giving its jobs persistent volumes, current as of 2026-12-07 against
docs.gitlab.com and the GitLab Runner docs. Check the GitLab and GitLab Runner versions before using a dated
feature.

## Register a Runner

1. Create the runner in GitLab first: Settings > CI/CD > Runners > New project runner (Maintainer), the group's
   page (Owner), or the Admin area (administrator). Through the API, call `POST /user/runners` with a token that has
   the `create_runner` scope. Set the tags, untagged jobs, project lock, protected flag, and maximum timeout there,
   because `gitlab-runner register --token` cannot set them. The API defaults `run_untagged` to `true` even with
   `tag_list`, so send `run_untagged: false`.

2. Register on the host with the `glrt-` token GitLab shows once. Read it without echo, and keep it out of the
   repository, shell history, and chat:

   ```bash
   read -rs RUNNER_TOKEN
   sudo gitlab-runner register --non-interactive --url https://gitlab.example.com \
     --token "$RUNNER_TOKEN" --executor docker --docker-image "$RUNNER_IMAGE"
   unset RUNNER_TOKEN
   ```

   For a runner that itself runs in a container, register into its mounted config volume, then restart the
   container. `RUNNER_IMAGE` is the default job image, pinned by digest.

3. Check it with `sudo gitlab-runner verify`, then run one job with the runner's tag to confirm it takes work.

Legacy registration tokens fail with `410 Gone` from 17.0 unless an administrator re-enables them, and are
scheduled for removal in 20.0; use the flow above instead. Deleting a runner in GitLab leaves its `config.toml`
entry polling, so also run `gitlab-runner unregister` on the host.

## Restrict Who Runs Jobs on It

Any user who can run a pipeline on a runner can run code on its host and write to its volumes. So match the
runner's reach to the host's trust level:

- Lock a project runner to its project, give it specific tags, and turn off untagged jobs.
- Mark it protected when it holds deploy credentials or writes a shared build cache; it then takes jobs only from
  protected branches and tags.
- Keep one runner per trust level. A runner shared by several projects shares its host and volumes with all of
  them.
- A mounted Docker socket shares one layer cache across every pipeline on the host. A branch pipeline's build can
  leave layers that a later protected build reuses, so build every image a protected ref publishes with
  `docker build --pull --no-cache`. That closes only the cache path. A job with the socket has root on the host and
  can change any image or container there, so run protected builds on a runner that unprotected jobs cannot reach.

## Choose the Executor

- **Docker**, unprivileged, suits one build host. Set `pull_policy = "always"` where several projects share the
  runner, and limit images with `allowed_images`.
- **Docker Autoscaler** (GA 17.1) with `capacity_per_instance = 1` and `max_use_count = 1` gives each job a fresh
  VM. It replaces Docker Machine, deprecated in 17.5 and due for removal in 20.0, so `MaxBuilds` advice is
  obsolete.
- **Kubernetes** suits a cluster; each job is a pod.
- **Shell** gives jobs the runner user's access to the host. Use it only for builds you fully trust.

Privileged mode, which Docker-in-Docker needs, removes the container's isolation. Allow it only on ephemeral VMs
for protected refs, and limit it with `allowed_privileged_images`.

In `config.toml`, `concurrent` caps jobs across all runners on the host and must be above 0. `limit` caps one
runner. Size both to what the host can run at once.

## Persistent Volumes on the Docker Executor

`[runners.docker] volumes` takes `docker -v` entries, and both kinds persist between jobs:

- **Host-bound**, `"/srv/cache/yocto:/cache/yocto:rw"`, is a plain bind mount. Every job the runner takes, from
  every project and every concurrent slot, reads and writes the same directory, and GitLab neither locks nor
  cleans it.
- **Dynamic**, a bare container path such as `"/cache/tool"`, is separate per project and per concurrent slot, with
  its own copy for protected refs. Runner 18.4 renamed these volumes, so the first jobs after upgrading start cold.

For a host-bound build cache:

- Create the host directory owned by the user the job image runs as. Read the UID from the image, because many
  build images run as a non-root user.
- Run concurrent writers only when the tool supports them; otherwise set `limit = 1` on that runner.
- Mount the cache `:ro` on runners for unprotected work, and `:rw` only on a protected runner, so that only
  reviewed code writes what later builds reuse.
- Point the tool at the mounted path through its own setting, such as an environment variable in the job.
- Schedule pruning, because nothing expires the directory. Clean unused Docker volumes with the runner's
  `clear-docker-cache` script from cron.

On Runner 18.3 and earlier, runners on one host with similar tokens could share build volumes. Upgrade, or give
each runner its own `builds_dir`.

## Persistent Volumes on the Kubernetes Executor

Mount volumes with `[[runners.kubernetes.volumes.pvc]]`, or `host_path`, `empty_dir`, `config_map`, `secret`, or
`csi`. Concurrent jobs need a `ReadWriteMany` claim, or one claim per concurrent job, named with the job slot:
`name = "build-cache-$CI_CONCURRENT_ID"` (Runner 16.3 and later). Create those claims beforehand, one per slot up to
`concurrent`. A `host_path` volume exposes the node to the job.

## Network Routes From a Job

A job container resolves names through its own network, which can differ from the host's. Where the runner shares a
Docker network with a self-managed GitLab, the instance's host name can resolve to a container that serves plain HTTP
only. `$CI_SERVER_URL` and `$CI_API_V4_URL` then refuse connections, while the helper's source and artifact fetches
still work. So the failure first shows in a job that calls the API itself, such as a package publish or the
`release:` keyword. Before designing publish or release jobs, run curl without credentials against `$CI_SERVER_URL`
and its plain-HTTP equivalent from a throwaway job on each runner they will use. When only plain HTTP answers, ask the
runner administrator to fix the route, for example with `extra_hosts` in `config.toml`. Send a job token only over
HTTPS, or over a route that stays inside a network you trust, such as the runner's own Docker network. Until the route
is fixed, put that internal URL in a commented variable, and call the Releases API with a `JOB-TOKEN` header instead of
`release:`.

With a mounted Docker socket or Docker-in-Docker, the docker CLI runs in the job but the daemon does the registry
work. `docker login`, `pull`, `build` and `push` reach the registry from the daemon's side. `docker manifest inspect`
and `docker buildx imagetools inspect` connect from the job container. To test whether a tag exists, run
`docker pull --quiet` and read "manifest unknown" or "not found" as absent. Treat any other error, such as
unauthorized, as a failure, not as absent. Once the image is local, the pull only
compares the manifest.

## Volumes Versus the `cache:` Keyword

`cache:` is per project, keyed, expired, and separate for protected refs. Without `[runners.cache]`, the Docker
executor keeps it in a local volume per concurrent slot. A job that lands in another slot starts cold, and its log says
"No URL provided, cache will not be downloaded from shared cache server". A distributed cache in S3, GCS, or Azure,
with `Shared = true`, shares it across slots and runners. Where nobody can set that up, put slow tool installs into an
image tagged by a hash of its inputs. A persistent volume has none of `cache:`'s management, so use it only where
`cache:`'s upload and download time defeats the purpose, as with multi-gigabyte build caches.
