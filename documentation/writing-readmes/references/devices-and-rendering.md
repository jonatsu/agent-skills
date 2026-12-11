# Devices and Rendering

Rules for the aids around a README's prose and for how the file renders where readers meet it.

## Contents

- [Recommend Devices; Apply Them on Request](#recommend-devices-apply-them-on-request)
- [Badges](#badges)
- [Render Targets](#render-targets)
- [Images and Demos](#images-and-demos)
- [Repository Furniture](#repository-furniture)

## Recommend Devices; Apply Them on Request

Produce the README plain: no contents list, badge row, centered masthead, emoji, logo, or raw HTML. Then name the
devices you would add and the trigger each one meets. The user decides. Apply a device unasked only where the
surrounding documentation set already uses it, because consistency is the stronger claim. The costs are asymmetric: a
reader who wanted no badges has to remove them, while a reader who wanted them says one word.

Each device solves one reader problem, and a recommendation that cannot name the problem is decoration:

- **Contents list**: from roughly six top-level sections, where a reader would otherwise scroll past three screens to
  reach a section they already know they want. It goes below the opening block, never above it. A hand-written list
  must name every heading, because one that omits a real section lies to the reader who trusts it. GitHub builds an
  outline from the headings, so a hand-written list earns its place only where the README is read elsewhere too, such
  as a registry page, and it goes stale on every heading change.
- **Badges**: see [Badges](#badges).
- **Centered masthead**: only where three or more elements stack above the fold. Where prose starts a line or two
  after the title, leave it left-aligned.
- **Raw HTML**: where the layout is something Markdown cannot express, such as grouped badge rows, a bordered box, a
  forced line break inside a table cell, or an image sized to signal importance. A document that is linear text and
  code gains nothing from it, and registries and terminals may strip it.
- **Admonitions**: for a skippable aside, never a required step, so that skimming past one costs nothing. Match the type
  to the severity rather than repeating one. They are GitHub-only and degrade to blockquotes elsewhere.
- **Emoji**: where they do a job, such as marking each section in a long contents list for scanning.

The defect is undirected length, not length. Every aid and every line traces to a reader problem. A long document with
the aids that make it navigable beats a short one that had to cut real content.

## Badges

Judge each badge by the reader question it answers: does it run on my system, is it maintained, does the suite pass,
what licence, what version. Omitting a badge is a decision too: a project with no build carries no build badge, and a
bare star count carries no checkable fact.

Use the distinction the badge study draws:

- Keep **assessment signals**: a third-party check backs the badge, and it cannot pass unless the underlying fact holds.
  Examples are CI status, coverage, the published version, and dependency freshness.
- Cut **static statements** such as "PRs welcome" or "Made with Rust". They state an intent that nothing verifies.
- Cap the row at five. In the study, among already-popular packages those showing many badges tended to have fewer
  downloads, with the curve turning at about five badges. That is a correlation in npm packages, not proof that badges
  cost readers, so justify each surviving badge by its question instead of arguing about the number.
- Expect the maintainer to over-value the row. In the study's survey, 88% of 32 maintainers called badge presence an
  indicator of project quality, against 53% of 57 contributors, and 61% of contributors said badges do not influence
  their decision to contribute. Quote these figures when a maintainer resists cutting.
- Build status mostly serves maintainers, who are better served by a failing-build notification.

Source: Trockman, Zhou, Kästner, and Vasilescu, "Adding Sparkle to Social Coding: An Empirical Study of Repository
Badges in the npm Ecosystem", ICSE 2018, studying 294,941 npm packages (DOI 10.1145/3180155.3180209). The survey and the
five-badge turning point are in sections 3.2 and 4.

## Render Targets

A README reaches readers on the code host, on a package registry page, in a terminal, and through a screen reader.
Audit each target you can reach, because the registry page often has more readers and different rules.

1. **One rendered README.** The host renders the first of `.github/README.md`, the root `README.md`, and
   `docs/README.md`. A second copy is never shown and silently diverges, while registries and mirrors publish the root
   file. Keep exactly one.
2. **Relative links and images.** They resolve from the README's own directory on the code host. A registry page
   renders the file on its own domain, so a relative image or link there may resolve to a dead address. Where the
   README is published to a registry, use absolute URLs for images and links that must work there, and check the
   rendered page instead of assuming.
3. **Stripped HTML.** Check that the page still reads correctly where raw HTML is stripped. A `<details>` block that
   holds a configuration table hides the table from every reader whose renderer drops it.
4. **Alt text on every image.** State what the image shows. Put every instruction, command, and decision-relevant fact
   in text as well, because a screenshot or animation is invisible in a terminal, on a stripped registry page, and to a
   screen reader.
5. **A packaging fault.** A README missing from the published package itself belongs to the project's packaging, not
   the README.
6. **A monorepo root README is a router** to the per-package READMEs, one line each. Each published package carries its
   own README for its own registry page.

## Images and Demos

A visual earns its place when the result is visual. Pick the medium by what the project does: a GIF or screenshot for a
visual result, numbered figures for hardware, and a worked example with real output for a text tool. Host images you
control, because a hotlinked stock photo or shop image rots silently.

A terminal demo is the highest-value element for a CLI or visual tool whose output is the product. Place it right after
the tagline, keep it short, high-contrast, and legible at embed scale, and generate it from a script, such as a VHS tape
or an asciinema cast, so re-rendering stays cheap when the output changes. It costs a day or two and then becomes a
standing job. Delete it for a library with no visible output, because a demo of an import statement earns nothing, and
a deleted idea does not reappear as scope later. Its conversion benefit is practitioner consensus, not a measured
result, and a large GIF can dominate page weight. Say so when you recommend one.

## Repository Furniture

The repository's description, website link, topics, and social preview are the only text a reader sees before opening
the file. Search listings carry the first three, and the social preview is what unfurls when someone pastes the link
into a chat. They live in the code host's settings, not in the repository, so ask the user to set them and give the
exact text. Use the agreed one-liner for the description. When effort is short, fix the furniture first, the render
mechanics second, and the demo third. Promote the demo above the render mechanics for a CLI or visual tool, and say that
you are departing from the order.
