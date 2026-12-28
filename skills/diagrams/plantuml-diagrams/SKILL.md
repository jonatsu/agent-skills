---
name: plantuml-diagrams
description: "Create, edit, render, or check PlantUML diagrams and the SVGs rendered from them, kept as .puml text beside the SVG a document links: sequence, state, activity with swimlanes, timing, component, deployment, C4, class, and ER. Use for .puml files, or when the request or the project has chosen PlantUML. Not for choosing the view or notation (diagram-design), Mermaid (mermaid-diagrams), or draw.io files (drawio-diagrams)."
license: MIT
compatibility: Python 3.10 or later for the bundled script. Podman, or Docker rootful or rootless, to build and run the image from the bundled `container/Dockerfile`, or a local `plantuml` command. On SELinux hosts the bind mounts may need a volume label.
metadata:
  author: Joonas Onatsu
---

# PlantUML Diagrams

Write each diagram as a PlantUML source file, render it to SVG in a local container, and commit both. Documents link
the SVG, so every reader sees the diagram whether or not their renderer knows PlantUML, and the source stays
reviewable as text. PlantUML fits where Mermaid's layout breaks down: composite and concurrent states, sequences
with phases and grouped participants, timing diagrams, and C4 or deployment views.

## 1. Lay Out the Files

- Keep each `<name>.puml` beside its rendered `<name>.svg`, in the folder the user names, or else the one the project
  keeps diagrams in. Name the file for the question it answers, such as `update-install-phases.puml`. When the
  project has no diagram folder yet, ask the user where diagrams go, suggesting one such as `docs/diagrams/`, and
  offer to record the answer in the project's instructions, such as its `AGENTS.md`, so every later diagram goes
  there too. When nobody can answer, as in an unattended run, use the folder you would have suggested and say in your
  report that it needs the user's confirmation.
- Put one diagram in each file. Each source must produce exactly one SVG named after its file: start it with the
  family's start line and no name after it, such as `@startuml` or `@startnwdiag`, and split a `newpage` sequence into
  separate files.
- Link the SVG from the document by its path relative to the document, with alt text that states what the diagram
  shows, such as "Update install: stage, verify, write, switch, reboot, confirm".
- Put shared styling and shared participant declarations in an included file, such as `styles/common.iuml`. Every
  view of one system then shares its names, order, and colours. Changing an included file changes every diagram
  that includes it, so render and check all of them.
- Commit SVG, not PNG, unless a consumer needs a raster image.

## 2. Write the Diagram

Read the reference for the diagram family before writing it:

| Diagram | Reference |
| -- | -- |
| Sequence | [references/sequence.md](references/sequence.md) |
| State machine | [references/state.md](references/state.md) |
| Activity, swimlanes, failure trees | [references/activity.md](references/activity.md) |
| Timing | [references/timing.md](references/timing.md) |
| Component, deployment, C4, network, packet | [references/component-deployment.md](references/component-deployment.md) |
| Class and ER | [references/class-er.md](references/class-er.md) |
| Shared style, legends, focal colours | [references/styling.md](references/styling.md) |

These rules hold in every diagram:

- For who acts at each step and where work changes hands, draw an activity diagram with one swimlane per actor; a
  sequence diagram shows the messages between them instead.
- Declare participants, components, or states at the top, in reading order, so a set of views keeps one order.
- Give one or two focal elements the accent colour, and keep the rest neutral.
- Give each kind of edge its own line style. Use direct labels or a `legend` to name what each kind means. Skip the
  legend when every meaningful distinction is clear from labels or standard notation at viewing size. Pair meaningful
  colours with a label, line style, or shape.
- Draw trust, custody, and network boundaries as boxes or packages, not as notes.
- Mark irreversible steps, and end every failure branch in a defined state.
- When a diagram needs more than about a dozen participants or states, split it by phase or by question.

## 3. Render Locally

Render with the PlantUML image that the skill's `container/Dockerfile` builds. It pins PlantUML, Graphviz, the fonts,
and the Java runtime, so machines of one architecture render the same bytes. Never send a diagram to a public
PlantUML server: it receives the whole source, which often describes internal systems.

Build the image once per machine and per skill update, with Podman or Docker. Replace `<skill-dir>` with the installed
skill directory:

```bash
podman build -t localhost/plantuml-diagrams:1.2026.10-1 -f "<skill-dir>/container/Dockerfile" "<skill-dir>/container"
```

The build needs the network and takes about a minute. Rendering runs with networking off. When the image is missing,
the script exits 2 and prints this command with the right engine and paths, so run what it prints.

Render from the project root with the bundled script, which uses that image unless told otherwise:

```bash
python3 "<skill-dir>/scripts/check-plantuml.py" render --root . <diagram-folder>
```

- It mounts the root read-only with networking off, so every source and every `!include` must sit under it. The C4
  library is bundled in the image, so `!include <C4/C4_Container>` works offline.
- It maps the container user for Podman and for rootful or rootless Docker, so the SVG belongs to you.
- Pass folders or individual sources, up to 100 unique sources per run. Split larger batches into several runs.
- Rendering never pulls an image. Pull an image from a registry yourself first, with `podman pull <image>` or
  `docker pull <image>`.
- Pass `--image`, or set `PLANTUML_IMAGE`, only when the project already renders with another image, such as one
  pinned as `name@sha256:<digest>`. A tag-only image still runs, with a warning that the rendered SVGs may change when
  the tag moves. Use the same image for rendering and checks, and record it in the project task commands.
- The image tag ends in the Dockerfile's revision. After a skill update that changes the tag, build the new image and
  run `check` over every diagram folder. A new PlantUML version makes every SVG stale; render the stale ones and commit
  them.
- A source with a syntax error is reported as broken. A source is also rejected when its start line has a name, its
  file name starts with `-`, or its name is another source's page file, such as `a_001.puml` beside `a.puml`. None of
  these gets an SVG.

When no container engine is available, pass `--plantuml plantuml` to use a local command instead. Its SVGs differ
from the container's, so use one renderer per project. `--plantuml` runs PlantUML on the host, outside the container,
with network and file access. Use it only for sources you trust.

On an SELinux host that denies the bind mounts, add `--selinux-label` to apply the shared `:z` label to both mounts. Set
`--root` to a dedicated directory holding just the diagrams and includes before opting in to host relabeling.

```bash
python3 "<skill-dir>/scripts/check-plantuml.py" render --selinux-label --root docs/diagrams docs/diagrams
```

See [Podman's `--volume` options](https://docs.podman.io/en/latest/markdown/podman-run.1.html) and [Docker's SELinux
mount labels](https://docs.docker.com/engine/storage/bind-mounts/#configure-the-selinux-label).

After rendering, open the SVG and look at it: syntax that renders can still lay out badly.

## 4. Keep the SVG in Sync

A committed SVG drifts from its source when someone edits the source and forgets to render. The bundled checker
re-renders every source into a temporary folder and compares the result with the committed SVG byte for byte:

```bash
python3 "<skill-dir>/scripts/check-plantuml.py" check --root . <diagram-folder>
```

`check` exits 1 on a missing, stale, extra, or broken diagram and names each one. Run `--help` for the engine and
renderer options. Add `check` to the project's pre-commit hooks or CI with the same image, so a
stale SVG fails before it merges.

The diagram is done when it renders without error, its SVG is committed beside the source, `check` passes, and the
rendered image answers the question its file name states.
