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

`assets/template.svg` adapts the colour roles, arrow markers, and node markup of the upstream
`references/style-guide.md`, `references/primitives-core.md`, and `assets/template.html`, as a standalone SVG with
system font stacks in place of web fonts. `references/drawing.md` adapts the six connector rules, the label mask and
gap, and the legend strip from the upstream `references/primitives-core.md` and `references/drawing-checklist.md`;
the two-bend elbow path and its sign reversal from `references/type-architecture.md`; the text width budget from
`references/style-guide.md`; the 4px grid from `references/layout-budget.md`; and the accessible-figure contract from
the "Accessible SVG contract" section of the upstream `SKILL.md` and `references/primitives-core.md`. The visual
review list in `SKILL.md` adapts the defect list of the upstream `SKILL.md` render-and-look step.
`references/layer-stack.md` adapts the full-width rows, the row numbering, and the single focal layer of the upstream
`references/type-layers.md`; its attribute columns and the links between layers are written for this skill.
`references/architecture.md` adapts the view choice, the tier layout, the zones and containment, the deployment
nodes, and the codebase evidence rules of the upstream `references/type-architecture.md` and
`references/type-deployment.md`; its air-gap and intermittent-link rules are written for this skill.
`references/axonometric.md` adapts the projection, the exploded view's parts, levels, gap, paint order, trace lines,
and labels, and the plan's plate, walls, paint order, and tags from the upstream `references/type-exploded.md` and
`references/type-axonometric-plan.md`. `scripts/axonometry.py` adapts the projection, the rounded-footprint walk,
and the prism faces of the upstream `scripts/axonometry.py`, with the template's classes in place of its inline
colours, and adds the command-line interface; the template's face classes take their tones from the same file. The
storage map
and `scripts/check-svg.py` are written for this skill.
