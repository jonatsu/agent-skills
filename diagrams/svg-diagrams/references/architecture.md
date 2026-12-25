# Architecture and Deployment

An architecture view shows which components call, read, or feed which, grouped by the boundaries they sit in. A
deployment view shows where each component runs: on which host, in which environment or network zone, at how many
replicas, and at which version. Draw both with the rules in [drawing.md](drawing.md), plus the ones below. When the
components form one order, such as the stages of a chain of trust, draw a [layer stack](layer-stack.md) instead.

## Pick the View

- Draw an architecture view when the reader asks what talks to what.
- Draw a deployment view when the reader asks where something runs: a host, a zone, a replica count, or a version.
  Without one of those placement facts to show, a deployment view is the architecture view with hostnames added, so
  draw the architecture view.
- Draw one environment per deployment view. Staging and production side by side read as one system.

## Layout

- Let the main flow set the direction, left to right or top to bottom, with its callers before what they call, and
  hold that direction for the whole diagram. A response, a callback, or a call against the main flow, such as a
  private service calling a public API, keeps its arrow pointing at its callee wherever that sits.
- Within that direction, order the columns or rows by tier or trust boundary: the outside world, the public edge,
  the private services, then the stores.
- Draw stores, such as databases, queues, buckets, and disks, as `box-store`. Give `box-accent` to the one or two
  elements the document is about: the component it changes, the single point of failure, or the newly added piece.
- Keep to nine boxes, twelve connectors, and three zones side by side. Past that, draw an overview with one box per
  zone and a detail diagram for each zone.

## Zones

A zone is a real boundary: a network, a trust zone, an environment, or a custody area. Never draw one only to
group boxes, because the reader takes every zone as a boundary something must cross.

- Draw each zone as a `boundary` rectangle, as [drawing.md](drawing.md#boundaries) says. Leave 32px between its top
  edge and the first box inside it, so its `label` fits above the boxes.
- Nest a zone that sits inside another, 24px inside its parent, with a label for each level. Never flatten two
  levels into one label such as "VPC / app subnet", because the nesting is the claim.
- Draw a scope that holds no traffic, such as a cloud account or project, as a full-width band with its name in a
  header row, drawn with the `band` class, so it differs in shape from a network boundary even in greyscale.
- Place a service the provider runs, such as a hosted database or object storage, in the account or project band
  that owns it, outside every network zone. When the source shows a private endpoint for it, draw that endpoint
  inside the network zone that reaches it and connect the two; otherwise draw the access path the source shows. A
  hosted database drawn inside a subnet claims the subnet's firewall rules protect it.

## Connectors

- Label each connector with what crosses it: the data or the call in an architecture view, such as "Orders" or
  "Reads", and the protocol and port in a deployment view, such as "HTTPS 443".
- Draw a call as one arrow from the caller to the callee, labelled with the call, such as "Fetch bundle"; the
  arrow stands for the request and its response together. Draw the response as its own dashed arrow back only
  when it carries something the reader needs that the call's label does not say, such as a callback, a webhook,
  or a result that another path then uses, and keep the two runs at least 12px apart. Draw a plain data flow,
  such as a write to a store, in the direction the data goes. Use a two-headed arrow only when both ends start
  exchanges.
- When the order of requests and responses is the point, such as a handshake or a retry, draw a sequence
  diagram instead, and choose its notation with diagram-design.
- Use `edge-link` for a call to a system outside the diagram's scope, and add `edge-dashed` for an asynchronous,
  replication, or optional path.
- Cross a zone boundary at a right angle, away from its label.

## Deployment Nodes

- Draw one box per host, virtual machine, container, or hosted service. Put its kind in the first sublabel line,
  such as "VM", "Container", or "Hosted", and its host name in the box name.
- List what is installed on it as further sublabel lines, each with its version, such as `update-server 2.4.1`.
  Add 20px of box height per line. The versions are why the diagram exists. When the source names an item without
  its version, ask, or write "version unknown" beside it; a box the source names nothing installed on gets no
  version line.
- Draw a replicated set as one box with its count in the name, such as "API × 3", never as one box per copy. When
  the copies run on one host, list them inside that host's box as one installed item with the count, such as
  `hawkBit 0.5.0 × 2`; draw them as their own box only when they run on different hosts.
- Keep to six nodes, nine installed items, and eight network paths. Past that, split the diagram by zone.

## Air Gaps and Intermittent Links

These two states are usually why a security diagram exists, so show each by shape and text, never by colour alone.

- **Air gap.** Draw the offline side as its own boundary, named for what it is, such as "Offline signing room, no
  network". Leave at least 48px between it and any other zone. Draw each transfer across the gap as a dashed
  `edge` labelled with the medium and who carries it, such as "USB, by hand", one per direction. Draw no other
  connector across the gap: a solid one claims a network link, and a dashed one that is not a carried transfer
  reads as one.
- **Attached only during an operation.** A device connected only for one task, such as a hardware security key
  plugged in to sign, or a machine powered on for a key ceremony, gets the `box-transient` class and a sublabel that
  states the condition, such as "Attached only while signing". Dash its connectors too. A solid box claims it is
  always there.
- Name both states in the `<desc>`, such as "the signing laptop is air-gapped and the signing key is attached only
  while signing", so a reader without the image gets them.

## Diagrams of a Codebase

When the diagram describes code you can read, draw a box from a directory or a service, but draw a connector only
from evidence: an import, a spawned process, a network call, or a write that another component reads. A folder name
or the order of stages in a README is a lead to check, never a connector.

1. Start at the entry point production runs, found in the deploy, CI, or process configuration.
2. Find the orchestrator before drawing a chain. `A → B → C` claims that A hands off to B; when one caller runs
   each step in turn, draw that caller instead.
3. For a queue, table, file, or cache, find the code that writes it and the code that reads it. When one side is
   outside the code you read, draw the side you proved and label the other end external.
4. Draw every top-level source folder, merge it into a box that names it, or list it as left out.
5. Check that every path printed in a label exists at that exact path, and put the short commit hash in the title's
   sublabel, such as "at 1a2b3c4", adding "plus local changes" when the working tree differs from that commit.

Report one line per connector with the file and line that proves it, the folders left out, and anything you could
not confirm and did not draw.
