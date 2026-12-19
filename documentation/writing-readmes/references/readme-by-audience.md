# README by Audience

A README answers the questions its reader will have, and different readers need different sections. Classify the
repository, pick the matching template under `assets/`, and keep only the sections marked for that type.

## Contents

- [Project types](#project-types)
- [Section matrix](#section-matrix)
- [Section order for a public project](#section-order-for-a-public-project)
- [Sections that belong elsewhere](#sections-that-belong-elsewhere)

## Project types

- **Open source**: public projects for users and contributors worldwide. The reader needs install, usage, contributing,
  and licence. Template: `assets/README.oss.template.md`.
- **Personal**: side projects, portfolio pieces, experiments. The reader is future you and a portfolio visitor.
  Template: `assets/README.personal.template.md`.
- **Internal**: team codebases, services, internal tools. The reader is a new teammate who needs setup, architecture, and
  runbooks. Template: `assets/README.internal.template.md`.
- **Configuration**: XDG config directories, dotfiles, script folders. The reader is future you, probably confused, asking
  "what is this?". Template: `assets/README.config.template.md`.
- **Files**: a shared folder, dataset, archive, or shipped bundle outside a code repository. The reader found or received
  the files and asks what they are and where to start. Template: `assets/README.files.template.md`.

When the type is unclear, ask. Default to the generic `assets/README.template.md` rather than assuming open source.

## Section matrix

| Section | Open source | Personal | Internal | Configuration | Files |
| -- | -- | -- | -- | -- | -- |
| Name and description | Yes | Yes | Yes | Yes | Yes |
| Badges | Yes | Optional | No | No | No |
| Status | Yes | Optional | Owner and on-call | Last reviewed | Version or date |
| Installation | Yes | Yes | Yes | No | No |
| Usage and examples | Yes | Yes | Yes | Brief | First step |
| What's here | No | No | No | Yes | Yes |
| Where it came from | No | No | No | No | Yes |
| How to extend | No | No | Optional | Yes | No |
| Contributing | Pointer | Optional | Pointer | No | No |
| License | Pointer | Optional | No | No | Terms of use |
| Architecture | Optional | No | Yes | No | No |
| Gotchas and notes | Optional | Optional | Yes | Yes | Optional |

**Pointer** means one line naming the file and linking it, never a section body. Contribution guidelines and licence
text live in `CONTRIBUTING.md` and `LICENSE`, and restating them here creates two copies that drift.

## Section order for a public project

Pick the order by what the reader is deciding, not by what the code happens to be. A library and a CLI can share a
language and still need opposite orders, because one reader asks "does this fit my codebase" and the other "does this
replace a tool I already run". Each order below is a start, not a form to fill. Drop what the project does not need.

**Library or SDK.** The reader is judging whether to add a dependency, and the cost of removing it later.

1. Name and one-line description.
2. Two to four sentences: the problem, the approach, the shape of the API.
3. Why this and not the alternatives, on concrete axes only, with when to use something else.
4. Usage: the smallest complete example, with its output.
5. Install, including runtime and version requirements.
6. The handful of entry points, not the full surface.
7. Status and stability promises, such as a versioning policy.
8. Links out, then licence and contributing pointers.

**CLI tool.** The reader is comparing it with a tool already on their machine, so show the invocation and its output
first.

1. Name and one-line description.
2. One real command and its real output, as a terminal transcript.
3. Why this and not the incumbent tool.
4. Install per platform, with the package-manager one-liners first.
5. Three or four common invocations, each with a comment saying what it is for.
6. The options most users touch, as a block mirroring `--help`, with a link to the rest.
7. Status, versioning, and upgrade notes, then licence and contributing pointers.

A recorded terminal session is fine as an addition. It is never the only place the commands appear, because a reader on
a registry page or in a terminal sees nothing.

**Application, service, or self-hosted product.** The reader is deciding whether to run infrastructure, so operational
cost dominates.

1. Name, one-line description, and a screenshot with alt text.
2. What it does and who it is for, with any licence restriction.
3. Why this and not the hosted or incumbent option.
4. A way to try it: a hosted demo, a one-command container run, or a sandbox.
5. Requirements: runtime, memory, storage, external services.
6. Install and first-run configuration.
7. Architecture in a short paragraph, or one diagram with a text summary.
8. Security and data handling, status, release cadence, and upgrade and backup notes.
9. Support channels, then licence and contributing pointers.

**Framework or platform.** The reader is deciding whether to build on it, the least reversible choice of all.

1. Name and one-line description.
2. The mental model in one paragraph: the two or three concepts everything else derives from.
3. Why this and not the alternatives, including what it deliberately does not do.
4. A complete small application, end to end.
5. Install and the scaffold command.
6. Extension points.
7. Stability and long-term support promises, because this reader asks about the five-year horizon.
8. Documentation, community, governance, and licence.

**Template, starter, or learning resource.** The reader is deciding whether to copy it.

1. Name and one-line description.
2. What you will have after using it, stated as an outcome.
3. Prerequisites and assumed knowledge.
4. The clone or scaffold command and the first thing to run.
5. A short map of what is inside, and what to change first.
6. Currency: which versions it tracks and when it was last verified, because a stale starter is worse than none.
7. Licence and attribution terms.

**Minimal.** A small, single-purpose project is complete with four sections: name and one-liner, a usage example with
its output, install, and licence.

A monorepo root README is a router: one sentence on what the repository holds, then a table of packages with a
one-line purpose and a link each. It does not cover any package inline.

## Sections that belong elsewhere

Move these out, and leave a one-line pointer for each, so the README stays at the length where a reader still reads it.

| Content | Home |
| -- | -- |
| Full contribution process and development setup | `CONTRIBUTING.md` |
| Release history | `CHANGELOG.md` |
| Behaviour expectations | `CODE_OF_CONDUCT.md` |
| Vulnerability reporting | `SECURITY.md` |
| Full API reference | A documentation site or generated reference |
| Step-by-step teaching material | A tutorial in the docs |
| Hand-written table of contents | Nothing, when the host builds an outline from headings |
