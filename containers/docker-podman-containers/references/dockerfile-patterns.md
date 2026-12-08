# Dockerfiles and Builds

Design the image around the target workload and build context. Use `official-docs.md` to locate the Dockerfile
reference and Docker's build best practices.

## Inspect Before Building

Read the Dockerfile, referenced scripts, ignore file, and relevant lock files. A build executes project-controlled
commands and can access the build context, network, caches, and explicitly mounted secrets. Do not build untrusted input
as a substitute for reviewing it.

Keep sensitive files outside the context where practical. Start the ignore file from `../assets/.dockerignore`, which
keeps environment files, private keys, and certificates out of every context. Add what the build doesn't need:
repository metadata, editor state, test artifacts, and dependency directories. When the Dockerfile needs only a few
files, such as a prebuilt binary and a script, ignore everything with `*` and re-include each needed path with
`!path`, so a new file never enters the context by accident.

## Choose the Syntax Version

Use `# syntax=docker/dockerfile:1` by default; BuildKit keeps it on the newest stable 1.x release. Pin
`docker/dockerfile:1.N.P@sha256:<digest>` instead when the deployment workflow can maintain digest updates, the same
condition as for base images, and let the update tooling bump it. Use `docker/dockerfile:1-labs`, pinned to a version,
only for an instruction the Dockerfile reference marks "Not yet available in stable syntax", such as `FROM --reset` or
`ENV --unset`, because labs features may change incompatibly. Leave `docker/dockerfile:labs` and
`docker/dockerfile-upstream:master` to experiments. A builder that cannot pull the frontend can fall back with
`--build-arg BUILDKIT_SYNTAX=dockerfile.v0`, which uses the engine's built-in frontend and may lack newer features.

## Order for Cache Reuse

Read `build-cache.md` for step ordering, cache mounts, and external cache. Without a cache mount, keep a package-index
refresh, package installation, and cache cleanup in the same `RUN` instruction, because a later deletion leaves the
removed bytes in an earlier layer. Clean the package manager's index and cache in that same `RUN`:
`rm -rf /var/lib/apt/lists/*` for apt, whose lists live outside `/var/cache/apt`; `dnf clean all` or
`microdnf clean all` for dnf; and `apk add --no-cache` for apk, which then stores no index at all. With a cache mount,
leave the cleanup out, because it discards the cache and saves no image space. Keep unrelated commands separate when
combining them would obscure failures or waste cache reuse; layer count alone is not an optimization target.

## Separate Build and Runtime Concerns

Use multiple stages when compilers, package managers, source, or development dependencies are unnecessary at runtime.
Copy only the runtime artifacts and required libraries into the final stage. Multi-stage builds are optional for images
that already contain only the required runtime material.

When a release pipeline already builds the binaries, give the image a runtime-only Dockerfile: declare
`ARG TARGETPLATFORM` and `COPY ${TARGETPLATFORM}/<binary> /usr/local/bin/<binary>`, with the pipeline staging one
directory per platform in the context. The image then holds exactly the binary that was tested and released. Keep a
separate multi-stage Dockerfile for building from source, so development and tests don't need the pipeline.

When the deliverable is a file rather than an image, such as a release archive or a binary, end with a
`FROM scratch` stage that copies in only those files, and build it with `--output type=local,dest=<dir>`. The
files land in that directory on the host, and no image is created.

Choose the base image using `base-image-comparison.md`. Pin production bases to a resolved digest and retain enough
version metadata for maintainers to understand and update the image.

## Slim an Image

Find where the size comes from before changing anything; `image-probing.md` has a probe for each source:

- **A heavy base image**, such as a full development image, carries tooling before the Dockerfile adds anything.
  Start from a slim distribution base, and add development tooling only in a development stage or as dev container
  features (`dev-containers.md`).
- **Build tools in the final stage**, such as compilers, headers, CMake, and Git. Build native libraries and every
  Python wheel in a builder stage. `COPY` the installed tree, such as a `DESTDIR` staging of `/usr/local`, into the
  runtime stage, and install the wheels from a `RUN --mount=type=bind,from=builder` so they never form a layer.
- **Hard dependencies on a GUI or toolkit** that the workload never loads, which `--no-install-recommends` cannot
  drop. Where the distribution splits the compiled libraries into their own packages, install only the libraries the
  workload uses. Take pure-Python modules from the full package with `apt-get download` and `dpkg-deb -x`; dpkg then
  records no owner for the copied files. A library's own hard dependency can still pull a few toolkit libraries.
- **Recommended packages**, which can also carry required plugins; check them before dropping them.

To ship a slim and a debuggable variant from one Dockerfile, put `ARG VARIANT=slim` before the first `FROM`, name one
stage per variant, and end with `FROM final-${VARIANT}`. BuildKit builds only the chosen branch.

Pick the base release by the binary interface its packages share with pip. A distribution Python extension built
against an older major version of a library that pip pins, such as numpy 1.x under numpy 2.x, risks a binary
mismatch. Compare versions on `packages.debian.org` or `packages.ubuntu.com` with
`search?keywords=<pkg>&searchon=names&exact=1&suite=all&section=all`. Prefer the release whose Python version has
prebuilt wheels for the target architecture, because a missing wheel means a source build, which is slow under
emulation.

Run one Python. Mixing a base image's own Python with the distribution's packages through `PYTHONPATH` makes every
distribution package shadow its pip copy, because `PYTHONPATH` precedes `site-packages`. It also breaks tools that
install user packages, such as the dev container `python` feature. Use the distribution's interpreter with
`python3 -m venv --system-site-packages /opt/venv`: the distribution's bindings stay importable, the virtual
environment's pins win, and PEP 668 stays intact. Check which copy wins with
`python -c 'import <mod>; print(<mod>.__version__, <mod>.__file__)'`.

When a library built into `/usr/local/lib` shares a soname with a distribution package, pin the search order and fail
the build on the wrong copy, as `image-probing.md` shows.

## Control Privilege and Files

Create or select a non-root runtime user when the workload permits it. Keep application code and its directory owned
by root and readable by that user, so a compromised process cannot rewrite its own code, and give the user ownership
only of the paths it writes. `WORKDIR` creates a missing directory owned by the current `USER`, so set `WORKDIR`
before `USER` to keep the application directory root-owned.

Make `USER` numeric. Kubernetes refuses to start a container under `runAsNonRoot: true` when the image's `USER` is a
name and the pod sets no `runAsUser`, because it cannot prove the name is not root. When the platform may start the
container under a user ID the image never defined, as OpenShift does, use `USER <uid>:0`: that ID always belongs to
group 0. Give group 0 the paths the process writes (`chown <uid>:0` and `chmod 0770` on that directory), keep code
root-owned and read-only, and set `HOME` to a writable path, because a user with no passwd entry gets `HOME=/`.

How a writable data path is mounted decides its owner. A new named volume copies the image directory's contents,
owner, and mode on first use. A bind mount keeps the host directory's owner and mode, so `chown` it, or use Podman's
`:U` only on a directory dedicated to this container, because `:U` changes ownership on the host recursively. On
Kubernetes, `fsGroup` sets group ownership for volume types that support it. Check the effective owner and a test write
on the mounted path.

Give a non-root image a default listening port of 1024 or above. Inside its container, Docker lets a non-root process
bind a low port; rootless Podman doesn't, and neither does OpenShift's default policy unless the pod is granted
`NET_BIND_SERVICE`. Publishing on a low host port is a separate setting of the host's runtime.

Give a copied file to the runtime user with `COPY --chown=<user>:<group>` only when the process writes to it. A later
`RUN chown -R` copies every affected file into a new layer, so the image carries them twice.

`COPY` keeps the permission bits that files have in the build context. A checkout made under a restrictive umask, such
as `0027`, leaves files unreadable to other users. A non-root runtime user that does not own them then cannot read the
application, although the build, which runs as root, passes. Set the modes in the `COPY`, or normalize the context
first with `chmod -R u=rwX,go=rX`. Use an octal mode, such as `--chmod=0644`, for files only, because it applies the
same mode to directories. BuildKit accepts symbolic modes such as `u=rwX,go=rX` from Dockerfile syntax 1.14, but
buildah 1.42 rejects them.

Keep credentials out of `ARG`, `ENV`, copied files, and command text. Use BuildKit secret mounts for commands that need
a credential during the build:

```dockerfile
# syntax=docker/dockerfile:1
RUN --mount=type=secret,id=registry_token,required=true \
    command-reading /run/secrets/registry_token
```

Pass the secret through the build tool's supported secret source. Inspect CI logs and cache behavior before treating the
flow as safe.

Fetch dependencies from a private Git host with `RUN --mount=type=ssh`, forwarding the caller's agent with
`--ssh default`, so no key enters the context or a layer. Copy a committed `known_hosts` entry for that host into the
build rather than running `ssh-keyscan` during it, because a scan trusts whatever key the network returns.

## Define Process Behavior

Use exec-form `ENTRYPOINT` or `CMD` when the workload should receive signals directly. Add a small init only when the
process tree needs signal forwarding or child reaping. Set the working directory explicitly.

Set `STOPSIGNAL` to the signal the program handles for a graceful shutdown; `docker stop` and `podman stop` send
`SIGTERM` by default, then `SIGKILL` after the timeout. A Go server that handles only `SIGINT` dies at once on
`SIGTERM`, with no shutdown. A wrapper script that starts one program ends with `exec "$@"`, so the program receives
signals. A script that keeps a background service and then runs a foreground command can't `exec`: start the service and
the command in the background, record both process IDs, trap `TERM` and `INT`, forward the signal to them, and `wait`.
Poll the service's own status command in a bounded loop rather than sleeping. Copy a script with `COPY --chmod=0755`,
because the build context may not keep the executable bit.

Add a Dockerfile health check only when the image can perform a meaningful check across its intended deployments.
Otherwise define the health or readiness check at the deployment layer. Do not add `curl` or a shell solely to satisfy
a generic health-check rule.

## Validate

Use the project's configured Dockerfile linter when present. Build the required platforms and exercise the resulting
image with representative configuration. Inspect the final image configuration, layers, user, entrypoint, environment,
and labels. Confirm that build-only files and secrets are absent from both the filesystem and build history.

Set the OCI labels `org.opencontainers.image.version`, `.revision`, `.source`, and `.created` with `LABEL` from build
arguments, or with the build tool's `--label` option, never as fixed values. Use `--annotation` only for a consumer that
reads the manifest or index. Put a `LABEL` that takes a changing `ARG`
late in the file, because the changed `ARG` misses the cache from its first use onwards.
