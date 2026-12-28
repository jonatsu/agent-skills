# Attributions

- Author: Joonas Onatsu
- License: `MIT`

## First-party Sources

### PlantUML: documentation

- Source: <https://plantuml.com/>
- License: `LicenseRef-No-License`
- Version: `v1.2026.10`

The website states no license for its documentation, so all rights remain with its authors. The syntax in
`references/` follows the documentation for this release. Nothing was copied.

### PlantUML: container image

- Source: `ghcr.io/plantuml/plantuml`
- License: `GPL-3.0-or-later`
- Version: `1.2026.10`

Every example in `references/` was rendered with this image. The options and exit statuses that
`scripts/check-plantuml.py` relies on come from its `--help` output and from running it. The image is not
redistributed here.

### PlantUML: jar downloaded by the container build

- Source: <https://github.com/plantuml/plantuml/releases/tag/v1.2026.10>
- License: `GPL-3.0-or-later`
- Version: `1.2026.10`

`container/Dockerfile` downloads the jar when a user builds the image and checks it against a SHA-256 value. The jar is
not redistributed here. PlantUML's `LICENSES.md` states that the images it renders are not covered by the GPL.

### Graphviz: source built by the container build

- Source: <https://gitlab.com/graphviz/graphviz/-/packages>
- License: `EPL-1.0`
- Version: `14.0.1`

`container/Dockerfile` downloads the source tarball, checks it against a SHA-256 value, and builds it into the image. The
tarball is not redistributed here.
