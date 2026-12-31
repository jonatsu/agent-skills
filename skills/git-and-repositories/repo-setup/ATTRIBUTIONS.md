# Attributions

- Author: Joonas Onatsu
- License: `MIT`

The `commit-msg` hook is adapted from BSD-3-Clause material, whose license requires its copyright and permission notice
to travel with it: keep `LICENSE.upstream-netbird` with the skill.

## Third-party Sources

### Leonardo Flores: crafting-effective-readmes skill

- Source: <https://github.com/softaworks/agent-toolkit>, `skills/crafting-effective-readmes`
- License: `MIT`
- Version: `011baf4acea99174acb5486a9b662a7e084be63b`

Formerly adapted: the README project-type taxonomy, its section-by-audience matrix, and the audience templates. The
upstream "Reviewing" task also prompted a README staleness check. The current skill carries none of it; the
`common-repo-documents` skill carries the adapted material.

### azu and contributors: Secretlint

- Source: <https://github.com/secretlint/secretlint>, `README.md`, `docs/rules`, and `docs/migrations/v13-to-v14.md`
- License: `MIT`
- Version: `1ef7689b9fbe1c2e4a13081ef7345332b9eae21a`

The documentation supplied the facts behind the Secretlint guidance: the built-in and separate rule packages, what the
Docker image and binaries bundle, the CLI options, ignore handling, and output masking. Nothing was copied.

### NetBird GmbH and authors: NetBird commit-msg hook

- Source: <https://github.com/netbirdio/netbird>, `.githooks/commit-msg`
- License: `BSD-3-Clause`
- Version: `9e77c1e457d19f066f2552c761d80c769ab958d4`

Adapted as `assets/.githooks/commit-msg`: the trailer and footer patterns. Changes: POSIX `sh` instead of Bash, an
editable list of refused trailer keys, comment lines and the `git commit -v` diff left out of the match, optional space
before a trailer's colon, and a six-word limit on footer lines in place of the capital-letter test.
