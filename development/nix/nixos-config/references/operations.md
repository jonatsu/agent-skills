# Operations: Deploy, Recover, Troubleshoot

Load when deploying, rolling back, diagnosing a failed build or an option that has no effect, recovering an
unbootable system, or running a downloaded binary.

## Activation Boundary

`nixos-rebuild build` evaluates and builds a configuration without changing the running host. `dry-activate`
shows the activation plan without activating it. `switch`, `test`, `boot`, rollback, installation, and garbage
collection change host state or recovery material. Before running one, name the target host and action, explain
its effect, and obtain the user's explicit approval.

## Rebuild modes

| Command | Activates now | Boot default | Use when |
| -- | -- | -- | -- |
| `nixos-rebuild switch` | yes | yes | Local machine, low-risk change |
| `nixos-rebuild test` | yes | **no** | Remote or headless host; networking, display, or kernel changes |
| `nixos-rebuild boot` | no | yes | Kernel/firmware change to take effect on the next planned reboot |
| `nixos-rebuild dry-activate` | no | no | See what activation would restart before committing |

`dry-activate` is the one worth remembering: it prints which services would restart, which is how you find out
that a small change bounces the database or the display manager.

## Remote deployment

```bash
nixos-rebuild switch --flake .#host1 \
  --target-host root@host1 --build-host localhost
```

`--target-host` applies remotely; `--build-host` decides where the build happens. Building locally and pushing
closures suits a slow remote; building on the target suits a slow uplink. Both need the flake to evaluate
locally, so untracked files still bite here.

## First install

```bash
nixos-install --flake /mnt/etc/nixos#host1
```

Run from the installer with the target mounted at `/mnt`. The flake path must be reachable from the installer
environment. Installation changes the target disk and boot configuration; confirm the target before running it.

## Generations and rollback

```bash
nixos-rebuild switch --rollback                                   # previous generation
nixos-rebuild list-generations                                    # inspect (NixOS 23.11+)
nix-env --list-generations --profile /nix/var/nix/profiles/system # inspect (older releases)
nix-collect-garbage --delete-older-than 30d                        # prune
```

Rollback swaps the system profile and re-activates; it does NOT revert stateful changes a service already made
to its data directory. A database that migrated its schema on the last switch stays migrated.

When the machine will not boot, pick an older generation from the boot menu: every generation kept by
`configurationLimit` is bootable. That is the real recovery path; rollback requires a booted system.

## Settings that do not take effect

A host that takes Determinate Nix only through `determinate.nixosModules.default` can boot without
`/etc/nix/nix.conf`. The module writes the generated settings to `/etc/nix/nix.custom.conf`, which `nix.conf` includes,
but it never runs `determinate-nixd init`, the step that writes `nix.conf` during upstream's installer. Nix ignores a
missing `nix.conf`, so every `nix.settings` value silently stops applying. Check with `nix config show trusted-users`.
Fix it once with `sudo determinate-nixd init --stop-after nix-configuration`, the form the installer runs.

A packaged systemd unit's `[Install] WantedBy=` never applies, because NixOS skips a package's `.wants` links and
presets every unit to `ignore`. Start it from NixOS instead. List the package in `systemd.packages` and set
`systemd.services.<name>.wantedBy`, or `systemd.user.services` for a user unit. The default `overrideStrategy`,
`asDropinIfExists`, then writes only a drop-in and keeps the package's unit. For a package that is only in
`environment.systemPackages`, set `overrideStrategy = "asDropin"`. Otherwise NixOS writes a full unit of its own,
without the package's `ExecStart`, that shadows the package's. To verify a user unit, build
`config.environment.etc."systemd/user".source` and read the `<target>.wants` link and the `.d/overrides.conf`.

## Reading build failures

| Error | Usual cause | Next step |
| -- | -- | -- |
| `infinite recursion encountered` | A module reads `config.x` while defining `x`, or two modules import each other | Find the cycle with `--show-trace`; break it with `lib.mkIf` or a `let` binding |
| `attribute 'foo' missing` | Option path does not exist (renamed or misspelled) | Verify the path before assuming a syntax error |
| `The option 'x' is defined multiple times` | Two modules set the same option without priority | `lib.mkForce`, `lib.mkDefault`, or merge the definitions deliberately |
| `hash mismatch in fixed-output derivation` | Upstream source changed under a pinned hash | Update the hash, or pin the source properly |
| `error: path ... does not exist` after adding a file | File is untracked in a git flake | `git add` it |
| `` trace: Obsolete option `X' is used. It was renamed to `Y'. `` | Something reads the old path, often another module's option default | Find the reader; defining the option it feeds keeps that default from evaluating |
| `` The option `X' defined in <file> has been renamed to `Y'. `` | Your configuration sets the old path | Rename it in `<file>` |

A `config.<old> or <fallback>` read does not guard against removal: once a rename becomes a removed-option shim,
reading the old path throws, and `or` catches only a missing attribute.

`--show-trace` is nearly mandatory for module-system errors; without it the message names a leaf option and
not the module that set it.

## Running non-Nix binaries

NixOS is not FHS-compliant, so a downloaded dynamically-linked binary fails with an interpreter or
shared-library error. Cheapest first:

1. **`nix-ld`**: a stub loader at the standard FHS path, so unpatched binaries find libraries. Best for dev
   machines where IDEs and language servers download their own tooling:

```nix
{
  programs.nix-ld.enable = true;
  programs.nix-ld.libraries = with pkgs; [ stdenv.cc.cc zlib openssl ];
}
```

2. **`steam-run`**: a one-off FHS sandbox: `nix-shell -p steam-run --run "steam-run ./binary"`. The
   package is unfree-gated: without unfree allowed it fails with a licensing error, so use
   `NIXPKGS_ALLOW_UNFREE=1 nix-shell --impure -p steam-run …` for a one-off, or set
   `nixpkgs.config.allowUnfree = true`.
3. **`nix-alien`**: resolves a specific binary's missing libraries automatically
   (<https://github.com/thiagokokada/nix-alien>).

These are runtime escape hatches. To package a binary reproducibly into the store, use the `nix-packaging`
skill's `autoPatchelfHook` flow instead.

## Post-deploy verification

```bash
systemctl --failed          # anything that did not come up
journalctl -b -p err        # errors from this boot only
nixos-version               # confirm the generation actually switched
```
