# Attributions

- Author: Joonas Onatsu
- License: `MIT`

The files listed below adapt upstream material, whose MIT license requires its notice to travel with the material;
keep `LICENSE.upstream` with the skill.

## Third-party Sources

### Cathryn Lavery: `diagram-design` skill

- Source: <https://github.com/cathrynlavery/diagram-design>, `skills/diagram-design/`
- License: `MIT`
- Version: `aadb0331b392a43329d6bae45f5976e22a519a24`

The template, the shared drawing rules in `references/drawing.md`, and the visual review list in `SKILL.md` adapt
the upstream style guide, core primitives, drawing checklist, layout budget, and accessible-SVG contract, with system
font stacks in place of web fonts and opaque face tones in place of translucent ones. The type references adapt the
upstream type guides: `layer-stack.md` from `type-layers.md`; `architecture.md` from `type-architecture.md` and
`type-deployment.md`; `axonometric.md` from `type-exploded.md` and `type-axonometric-plan.md`; `process.md` from
`type-steps.md`, `type-procedure-chart.md`, `type-service-blueprint.md`, and `type-story-map.md`; `pyramid.md`
from `type-pyramid.md`; `access-matrix.md` from `type-dp-security-matrix.md`; and `charts.md` from
`type-waterfall.md`, `type-heatmap.md`, `type-polar.md`, and `type-unit-grid.md`. Their
attribute columns, layer links, air-gap rules, and intermittent-link rules are written for this skill.
`scripts/axonometry.py` adapts the projection, footprint walk, and prism faces of the upstream `scripts/axonometry.py`
and adds a command-line interface; the storage map and `scripts/check-svg.py` are written for this skill.
