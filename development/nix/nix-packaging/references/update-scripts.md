# Update Scripts

Use this when bumping a package's version, or when adding or filtering update scripts.

## Finding the Latest Version

`nix-update` resolves the latest version itself only from a host it recognizes; the "Please specify the version" error
lists them, such as GitHub, GitLab, Gitea, Codeberg, PyPI, crates.io, and npm. It probes any host for a Gitea or Forgejo
API, so a self-hosted Gitea or Forgejo works even through plain `fetchgit`. Self-hosted GitLab is recognized only
through its `/api/v4/.../repository/archive.tar.gz` URL, and cgit or a bare git server not at all. For those, give the
version: `nix-update --version=<tag> <pkg>`.

## Default Update Scripts

`buildPythonApplication` and `buildPythonPackage` set `passthru.updateScript = nix-update-script { }` by default, so a
local tool with `src = ./.` passes any `updateScript != null` filter. Opt it out with `passthru.updateScript = null;`.
`buildGoModule`, `rustPlatform.buildRustPackage`, and `stdenv.mkDerivation` set no default.
