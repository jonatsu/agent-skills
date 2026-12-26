# Styling PlantUML Diagrams

Use this file when a diagram needs colours, a legend, or a shared look across several views, or when its layout needs
fixing.

## Contents

- Style blocks and skinparam
- A shared include for a set of views
- Legends
- Layout, dark mode, and fonts

## Style Blocks and Skinparam

Prefer a `<style>` block for new work wherever it covers the diagram type, and use `skinparam` where it does not.
A `<style>` block uses CSS-like selectors, and a class such as `.focal` matches a `<<focal>>` stereotype. Rendering a
background, line, and arrow colour in 1.2026.10 shows this coverage:

| Diagram | Root selector | Styled |
| -- | -- | -- |
| Sequence | `sequenceDiagram` | Participants, arrows |
| State | `stateDiagram` | States, arrows |
| Activity | `activityDiagram` | Activities, arrows |
| Class | `classDiagram` | Classes, arrows |
| Component and deployment | `componentDiagram` | Components, nodes, artifacts, clouds, databases, arrows |
| Timing | `timingDiagram` | `robust` and `binary` line colour, `concise` fill, arrows; not the `robust` fill |
| Entity (IE) | none found | Not styled; use `skinparam` |

A `.focal` class coloured a state, class, component, node, and activity. The `deploymentDiagram` root styled nothing, so
use `componentDiagram` for nodes. Chen, C4, network, and packet diagrams were not tested, so use `skinparam` there.
Keep the choice in the shared include.

```plantuml
@startuml
<style>
sequenceDiagram {
  participant {
    BackGroundColor #F5F5F5
    LineColor #555555
  }
  arrow {
    LineColor #333333
  }
}
.focal {
  BackGroundColor #FFD966
}
</style>
participant "Update client" as UC <<focal>>
participant "Bootloader" as BL
UC -> BL : set next slot
@enduml
```

## A Shared Include for a Set of Views

Views of one system, drawn as small multiples, must share names, order, and colours. Put the style block and the
participant declarations in one include file, and set the focal element in each view before the include. A view then
differs from its siblings only in what it shows. Every participant in the include appears in every view.

```text
' styles/common.iuml
<style>
sequenceDiagram {
  participant {
    BackGroundColor #F5F5F5
    LineColor #555555
  }
  arrow {
    LineColor #333333
  }
}
.focal {
  BackGroundColor #FFD966
  LineColor #B8860B
}
</style>
hide stereotype

!function $role($id)
!if ($id == $focal)
!return "<<focal>>"
!endif
!return ""
!endfunction

participant "Update client" as UC $role("UC")
participant "Bootloader" as BL $role("BL")
participant "TPM" as TPM $role("TPM")
```

```plantuml
@startuml
!$focal = "TPM"
!include styles/common.iuml
BL -> TPM : measure slot B
TPM --> BL : ok
@enduml
```

Declaring a participant again after the include does not apply a new stereotype, so use the variable instead.

## Legends

Give each edge kind a line style and pair meaningful colours with a label, line style, or shape. Skip the legend when
labels or standard notation explain each distinction at viewing size. Otherwise, use `legend right ... endlegend` with
plain text or a table to explain the remaining distinctions.

```plantuml
@startuml
participant "Update client" as UC
participant "Bootloader" as BL
UC -> BL : poll status
BL --> UC : status
legend right
  | Line | Meaning |
  | solid | request |
  | dashed | reply |
endlegend
@enduml
```

## Layout, Dark Mode, and Fonts

Class, component, deployment, state, and use case diagrams use Graphviz for layout. Sequence, activity, timing, and
network diagrams do not. Add `!pragma layout smetana` to lay out a Graphviz diagram without Graphviz. Use
`skinparam linetype ortho` for right-angled lines. `scale max 800 width` shrinks a wider image to 800 pixels.
It shrinks the text too. When the labels come out too small to read, split the diagram, or lay it out top to bottom
where its type allows, instead of scaling it further.

```plantuml
@startuml
!pragma layout smetana
skinparam linetype ortho
scale max 800 width
component "Update client" as UC
component "Bootloader" as BL
UC --> BL
@enduml
```

Render a dark variant with `--dark-mode`, as in `plantuml --dark-mode --svg <name>.puml`. It swaps the background and
default colours; open the result and check that each accent colour still reads.

The SVG names the font family `sans-serif`, so the viewer picks the face. The container image ships only the DejaVu
fonts, and it measures text with them. Leave room in boxes, because a wider face in the viewer can overflow.
