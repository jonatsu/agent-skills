# Architecture Diagrams Reference

See [Check That Every Diagram Renders](../SKILL.md#check-that-every-diagram-renders) for the version-specific header.

## Groups and Services

A service is a node. Use `in` to place a service in a group or to nest a group in another group.

```text
group {groupId}({icon})[{title}] (in {parentId})?
service {serviceId}({icon})[{title}] (in {parentId})?
```

## Edges

```text
{serviceId}{{group}}?:{T|B|L|R} {<}?--{>}? {T|B|L|R}:{serviceId}{{group}}?
```

Use `T` for top, `B` for bottom, `L` for left and `R` for right.
The left endpoint is `id:side` and the right endpoint is `side:id`.
`<` puts an arrowhead on the left end, `>` on the right end.
Use `{group}` on a service inside a group to connect to its boundary.
That edge belongs to the group, not to the service, so draw one edge per service when each service has its own link.
Only services and junctions are edge endpoints.

```mermaid
architecture-beta
    group backend(cloud)[Backend]
    service api(server)[API] in backend
    service db(database)[Database]
    db:T --> L:api{group}
```

## Junctions

A junction splits or joins up to four edges. Declare it with `junction {junctionId} (in {parentId})?`.

```mermaid
architecture-beta
    service a(server)[A]
    service b(server)[B]
    service c(server)[C]
    junction j
    a:R --> L:j
    j:T --> B:b
    j:R --> L:c
```

## A Whole Deployment

Two zones as groups, services placed in them, and edges that cross between the zones:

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

## Aligning Siblings

Services with the same edge topology can overlap. On Mermaid 11.16 or later, use `align row a b c`
to place them side by side or `align column a b c` to stack them.
Declare at least two services or junctions before listing their IDs in an `align` directive.
Use a row for shared vertical port pairs and a column for shared horizontal port pairs.

## Icons

The built-in icons are `cloud`, `database`, `disk`, `internet` and `server`.
An Iconify icon uses `pack:icon-name` once the host registers the pack.
On Mermaid 13, an unregistered icon leaves the service without an icon.
Use the built-in icons unless you know the pack is registered.
