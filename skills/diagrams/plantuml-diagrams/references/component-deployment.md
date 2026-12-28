# Component, Deployment, C4, Network, and Packet Diagrams

Use these diagrams to show a system's parts and connections, where they run, or how a network or a byte layout is
built.

## Contents

- Component diagrams
- Deployment diagrams
- C4 diagrams
- Network diagrams
- Packet diagrams

## Component Diagrams

Put each boundary in a `package` or `node`, and declare components in reading order. Give each edge kind its own line
style and name it in a `legend`. Use `hide stereotype` so an accent colour set through a stereotype shows no label.

```plantuml
@startuml
skinparam componentStyle rectangle
hide stereotype
skinparam component BackgroundColor #F5F5F5
skinparam component BackgroundColor<<focal>> #FFD966
package "Device" {
  component "Bootloader" as BL
  component "Update client" as UC <<focal>>
  component "Health check" as HC
}
package "Backend" {
  component "Package registry" as REG
}
UC -down-> REG : fetches images
UC -right-> BL : sets next slot
HC .up.> UC : reports status
legend right
  Solid arrow: request. Dotted arrow: report.
endlegend
@enduml
```

## Deployment Diagrams

Use `node` for a host, `artifact` for a file on it, `database` for a store such as an HSM, and `cloud` for a remote
service. A `==>` arrow draws thicker than `->`. Use it for the one flow that matters most, such as a signed release.

```plantuml
@startuml
node "Build host" {
  artifact "rootfs.img" as IMG
}
node "Signing host" as SH {
  database "HSM"
  artifact "manifest.sig"
}
cloud "Package registry" as REG
node "Device" as DEV {
  artifact "slot A"
  artifact "slot B"
}
IMG -> SH : unsigned image
SH ==> REG : signed release
REG -down-> DEV : download
legend right
  Thin arrow: unsigned data. Thick arrow: signed release.
endlegend
@enduml
```

## C4 Diagrams

The container image bundles the C4 library, so `!include <C4/C4_Container>` works offline. Use `C4_Deployment` for
deployment views. `System_Boundary` and `Deployment_Node` draw boundaries. Style each kind of relation with
`AddRelTag` and apply it with `$tags=`. Call `SHOW_LEGEND()` last, so the legend names each kind.

```plantuml
@startuml
!include <C4/C4_Container>
AddRelTag("signed", $lineStyle = DashedLine(), $lineColor="#B8860B", $legendText="signed transfer")
AddRelTag("plain", $lineStyle = DottedLine(), $legendText="status report")

Person(op, "Operator")
System_Boundary(dev, "Device") {
  Container(uc, "Update client", "Rust", "Stages and installs images")
  Container(hc, "Health check", "systemd service", "Confirms the new slot")
}
Container_Ext(reg, "Package registry", "HTTPS", "Serves signed images")

Rel(op, uc, "Starts update")
Rel(uc, reg, "Fetches image", "HTTPS", $tags="signed")
Rel(hc, uc, "Reports status", $tags="plain")
SHOW_LEGEND()
@enduml
```

```plantuml
@startuml
!include <C4/C4_Deployment>
Deployment_Node(dev, "Device", "Embedded Linux") {
  Deployment_Node(slota, "Slot A", "Active") {
    Container(uc, "Update client", "Rust", "Stages images")
  }
  Deployment_Node(slotb, "Slot B", "Inactive") {
    Container(hc, "Health check", "systemd service", "Confirms boot")
  }
}
Rel(uc, hc, "Starts trial boot")
SHOW_LEGEND()
@enduml
```

## Network Diagrams

Wrap the diagram in `@startnwdiag` and `nwdiag { ... }`. Declare one `network` block per segment, and list a host in
every network it joins, as `signer` does below.

```plantuml
@startnwdiag
nwdiag {
  network backend {
    address = "10.0.1.0/24"
    registry [address = "10.0.1.10"];
    signer [address = "10.0.1.20", description = "signing host"];
  }
  network factory {
    address = "10.0.2.0/24"
    signer [address = "10.0.2.20"];
    builder [address = "10.0.2.30"];
  }
}
@endnwdiag
```

## Packet Diagrams

Wrap the diagram in `@startpacketdiag` and `packetdiag { ... }`. Set `colwidth` to the bits per row, and give each field
a `first-last: label` bit range.

```plantuml
@startpacketdiag
packetdiag {
  colwidth = 32
  0-7: Magic
  8-15: Version
  16-31: Length
  32-63: Slot digest (first 4 bytes)
}
@endpacketdiag
```
