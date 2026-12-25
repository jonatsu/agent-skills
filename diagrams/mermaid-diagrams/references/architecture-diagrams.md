# Architecture Diagrams Reference

Architecture diagrams visualize cloud services, CI/CD deployments, and infrastructure relationships. Introduced in
Mermaid 11.1.0 with the `architecture-beta` header. Use the unqualified `architecture` header only on Mermaid 13 or
later. Check the header and any custom icon pack on the destination renderer before delivery.

## Basic Syntax

```mermaid
architecture-beta
    group public_api(cloud)[Public API]
    service api1(server)[API Server] in public_api
    service db(database)[Database]

    api1:R --> L:db
```

## Building Blocks

### Groups

Group related services together:

```
group {groupId}({icon})[{title}] (in {parentId})?
```

```mermaid
architecture-beta
    group public_api(cloud)[Public API]
    group private_api(cloud)[Private API] in public_api
```

### Services

Declare services (nodes):

```
service {serviceId}({icon})[{title}] (in {parentId})?
```

```mermaid
architecture-beta
    group backend(cloud)[Backend]
    service api(server)[API Server] in backend
    service db(database)[Database]
    service cache(database)[Cache] in backend
```

### Edges

Connect services with edges:

```
{serviceId}{{group}}?:{T|B|L|R} {<}?--{>}? {T|B|L|R}:{serviceId}{{group}}?
```

**Directions:** `T` (top), `B` (bottom), `L` (left), `R` (right)

`<` puts an arrowhead on the left end, `>` on the right end.

```mermaid
architecture-beta
    service client(internet)[Client]
    service api(server)[API]
    service db(database)[Database]

    client:B --> T:api
    api:R --> L:db
```

### Junctions

Create 4-way splits:

```
junction {junctionId} (in {parentId})?
```

```mermaid
architecture-beta
    service input(server)[Input]
    service output1(server)[Output 1]
    service output2(server)[Output 2]

    junction j1

    input:R --> L:j1
    j1:T --> B:output1
    j1:B --> T:output2
```

## Icons

**Default icons:** `cloud`, `database`, `disk`, `internet`, `server`

Any Iconify icon works as `pack:icon-name` once the host registers the pack.
On Mermaid 13, unregistered icons are skipped and the service shows no icon.
Use the five built-in icons unless you know the pack is registered.

### Using @iconify-json Icon Packs

Use `--iconPacks @iconify-json/logos` with the Mermaid CLI when the pack is already installed:

```bash
mmdc --iconPacks @iconify-json/logos -i ./diagram.mmd -o ./output.svg
```

Use icons with the `logos:` prefix:

```mermaid
architecture-beta
    service web(logos:docker)[Docker Container]
    service k8s(logos:kubernetes)[Kubernetes Cluster]
    service aws(logos:aws)[AWS Services]
    service github(logos:github)[GitHub Actions]

    web:R --> L:k8s
    k8s:R --> L:aws
    web:R --> L:github
```

**Popular icon packs:**

| Icon Pack | Description | Install |
| -- | -- | -- |
| `@iconify-json/logos` | Technology brands (Docker, AWS, GitHub, etc.) | `npm i @iconify-json/logos` |
| `@iconify-json/bi` | Bootstrap icons | `npm i @iconify-json/bi` |
| `@iconify-json/mdi` | Material Design icons | `npm i @iconify-json/mdi` |
| `@iconify-json/simple-icons` | Simple icons | `npm i @iconify-json/simple-icons` |

Usage: `pack:icon-name` (e.g., `logos:docker`, `mdi:database`)

## Complex Example

```mermaid
architecture-beta
    group internet(cloud)[Internet]
    group private_vpc(cloud)[Private VPC]

    service lb(server)[Load Balancer] in internet
    service api1(server)[API Server 1] in private_vpc
    service api2(server)[API Server 2] in private_vpc
    service db(database)[Primary Database] in private_vpc
    service replica(database)[Read Replica] in private_vpc

    lb:R --> L:api1
    lb:R --> L:api2
    api1:R --> L:db
    api2:R --> L:db
    db:R --> L:replica
```

## Edge Patterns

| Pattern | Description |
| -- | -- |
| `A:R -- L:B` | Horizontal edge |
| `A:T -- L:B` | Right-angle edge |
| `A:R --> L:B` | Edge with arrow |
| `A:R <--> L:B` | Bidirectional edge |
| `A{group}:R --> L:B` | Edge from group boundary |

## Group Edges

Use `{group}` on a service inside a group to connect to its boundary.
Only services and junctions are edge endpoints.

```mermaid
architecture-beta
    group frontend(cloud)[Frontend]
    group backend(cloud)[Backend]

    service client(internet)[Client] in frontend
    service api(server)[API] in backend

    client{group}:B --> T:api{group}
```

## Reference

- [Official Documentation](https://mermaid.js.org/syntax/architecture.html)
- [Iconify Icons](https://iconify.design)
