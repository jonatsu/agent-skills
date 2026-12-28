# plantuml-diagrams

An Agent Skill for writing, rendering, and checking PlantUML diagrams, kept as `.puml` text beside the SVG that a
document links. It covers sequence, state, activity, timing, component, deployment, C4, class, and
entity-relationship diagrams. It renders in a container image that the skill builds from its own
[Dockerfile](container/Dockerfile), so machines of one architecture produce the same SVG bytes, and its checker fails
when a committed SVG no longer matches its source. An agent follows [SKILL.md](SKILL.md); this file is for the person
who installs the skill.

Choosing whether to draw a diagram, and in which notation, belongs to the `diagram-design` skill. Mermaid diagrams
belong to `mermaid-diagrams`, and draw.io files to `drawio-diagrams`.

## What It Needs

You need Podman or Docker to build the image. The checker runs the image with Podman or Docker, whichever it finds
first, and the SVGs from the two engines were byte-identical.

| Tool | What it does here | Tested with |
| -- | -- | -- |
| Podman | Builds the image and renders in it | 5.7.0 |
| Docker | Does the same as Podman, when Podman is absent | 29.1.3 |
| Python | Runs `scripts/check-plantuml.py` | 3.11.18 (the script allows 3.10 or later) |
| PlantUML | Renders the SVGs; the Dockerfile downloads its jar | 1.2026.10 |
| Graphviz | Lays out class, component, and C4 diagrams; the Dockerfile builds it from source | 14.0.1 |
| Temurin JRE | Runs PlantUML; it is the image's base | 21.0.13.1 (`eclipse-temurin:21-jre-noble`) |

The build needs network access to the Docker Hub, GitHub, GitLab, and `snapshot.ubuntu.com`, and takes about a minute.
Rendering needs none. The image was built and run on an amd64 host only, with Podman and rootful Docker; an arm64
build and rootless Docker are untested.

Build the image once, from the skill folder:

```bash
podman build -t localhost/plantuml-diagrams:1.2026.10-1 -f container/Dockerfile container
```

Without the image, the checker exits 2 and prints this command with the engine and paths filled in.

## Updating the Image

The Dockerfile pins every input that can change an SVG: the base image digest, the Ubuntu snapshot date, and the
PlantUML and Graphviz releases with their SHA-256 values. A comment beside each pin says where to look up a newer one.
To update:

1. Change the pin, using the lookup in the comment beside it. For the base image, pin the digest of its
   multi-architecture index, never one platform's manifest.
2. Change the image tag to match. It ends in the Dockerfile revision, which restarts at 1 for a new PlantUML version
   and otherwise counts up. The tag lives in `DEFAULT_IMAGE` in `scripts/check-plantuml.py`, in the Dockerfile's
   header comment, in [SKILL.md](SKILL.md), and in this file.
3. Build the image with Podman and with Docker, render the same diagrams with both, and confirm the SVGs are
   byte-identical.
4. Update the versions in the table above and in [ATTRIBUTIONS.md](ATTRIBUTIONS.md).

Every SVG records the PlantUML version, so a new PlantUML release makes the checker report every committed SVG as
stale. A change to another pin can change the layout, so run `check` over the project's diagrams with the new image
and render again where it reports stale SVGs.

## Licence

MIT for the skill, the Dockerfile included. Building the image downloads the PlantUML jar (GPL-3.0-or-later) and the
Graphviz source (EPL-1.0), and installs Ubuntu packages, so an image you build carries those licences; check their terms
before you redistribute it. PlantUML's `LICENSES.md` states that the images it renders are not covered by the GPL.
[ATTRIBUTIONS.md](ATTRIBUTIONS.md) names the sources.
