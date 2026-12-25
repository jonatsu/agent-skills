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
