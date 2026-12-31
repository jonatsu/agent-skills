# Quality Checks

The questions, evidence, and common findings for each quality, and how to walk the scenarios. Read the section for
each quality you judge. A question that does not fit the project is skipped with its reason, not forced.

## Contents

- Walk the scenarios
- Organized
- Changeable
- Extensible
- Adaptable
- Usable
- Documented
- Sources

## Walk the Scenarios

A scenario is one person doing one task. Start where they start and use only what they would have. Record the steps
attempted, results, and where the reader had to guess, switch documents, or get help. For a live walkthrough, record
elapsed time and the conditions that affected it, such as a warm cache. If a workaround gets you further, retain the
original blocker and report the workaround separately.

- **First use.** Start from the supported entry point for the user, such as a download, web app, or checkout.
  Follow the published guidance until the user gets the result they came for and can tell it worked. Try recovery
  from a common mistake when it is safe and relevant.
- **First contribution.** Start from a clean checkout and the entry point for contributors. Follow the setup steps,
  locate a representative change, and make it in the isolated copy. Run the relevant check and record what it verified.
  If a blocker stops the path, trace the change under [Changeable](#changeable) as far as the evidence allows.
- **Extension.** Take a plausible addition of a kind the project already has more than one of, such as a backend,
  a format, a command, or a rule. Find the seam it goes through and what else must change.
- **Adapt to another user.** Take a need or environment the author does not have, such as another platform, path, or
  account. Follow the steps and verify that the adapted setup works and can survive a routine update.
- **Maintainer task.** Take a routine upkeep task, such as updating a dependency, cutting a release, or running the
  full checks. Follow it from the docs and task commands alone.

## Organized

A reader can tell where a change belongs and what it will touch.

- From the layout and entry points, predict where the change, its guidance, and any helper tool belong.
  Check those predictions. Can a newcomer tell when to use the helper and how to run it?
- What rule explains where related files go? Grouping by feature, layer, or a mix can work when the rule is
  consistent and serves the task. Apply the same test to the docs layout. A folder count alone proves little.
- Does the top level show the project's parts, and does each have one job a reader can name?
- Does each file belong clearly to one part, or do some sit where no part owns them?
- Do the docs, or the layout alone, say what each top-level part is for?
- Does one concept live in one place, or is it spread across parts that must change together?
- Are generated files, vendored code, and the project's own work kept apart?

Common findings: a catch-all directory such as `misc/` or `utils/` that holds unrelated work; two parts that each do
half of one job; a layout that no doc explains and that a newcomer cannot guess; the same configuration defined in two
places.

## Changeable

A maintainer can trace a change through clear code boundaries and check what it could break.

Trace the representative change from its entry point to the code that owns the behavior. Follow the dependencies
across that boundary and identify which other behavior could break. Look for hidden coupling, such as shared mutable
state, import cycles, or core rules that depend on a particular interface or storage implementation. Judge the
structure against the project's goals and complexity. Name the check that would catch a regression or show where
a gap remains.

- Which parts must change together, and what about the requirement makes that necessary?
- Is there one command that runs the checks a change needs, and does it pass on a clean checkout?
- Does a long unit, deep nesting, or duplicated logic make the change harder to trace or verify?
- Can a maintainer tell what a part does and why from the code and its comments, without asking the author?

Common findings: a change to one behaviour needs edits in several unrelated places; no automated check covers a
fragile area; the test command is undocumented or fails on a clean checkout; one rule copied into several places that
drift apart. `coding-standards` carries the code-level detail.

## Extensible

A planned kind of addition goes in without reworking the core.

- Where the project has several things of one kind, is there a seam, such as a registry, an interface, a plugin
  folder, or a table, that a new one goes through?
- Does adding one mean editing a central switch or list in several places?
- Is the seam documented, with an existing instance a newcomer can copy?
- Is the extension point real, used by at least two instances, rather than speculative?

Common findings: each new kind needs edits to the same long conditional; the seam exists but nothing says it does;
an abstraction built for extensions that never came, which makes every change harder. Leave extension points out where
no second instance is planned.

## Adaptable

Someone else can fit the project to their own environment and needs, efficiently and without guesswork.

- Does the project run outside the author's machine: no hard-coded personal paths, hosts, accounts, or credentials?
- Are the settings a different user needs to change exposed, documented, and given working defaults?
- Does it install and uninstall cleanly on the platforms it claims, with its requirements stated?
- When a need goes beyond the settings, is the edit contained and documented, or does it mean forking the project?
- Does a local adaptation survive an update, or does every upgrade overwrite it?

Common findings: a path or username from the author's setup in code or config; a setting that exists but is not
documented; an install that assumes a tool the docs never mention; customisation that only works by editing tracked
files an update replaces.

## Usable

Each interface fits the task, explains itself, behaves as expected, is learnable, leaves the user in control, and
handles mistakes. Interfaces include commands, an API, configuration files, output, and error messages.

- Suitability for the task: does a typical task take only the steps it needs, with defaults that fit it?
- Self-descriptiveness: can the user tell what the interface does and what state it is in, without reading the code?
- Conformity with expectations: does it follow its platform's and its own conventions consistently?
- Learnability: can a first-time user succeed with the help and examples it provides, and explore it safely?
- Controllability: where an action is costly or hard to undo, can the user stop it, preview it, or undo it?
- Use error robustness: does it prevent likely mistakes, tolerate the ones it cannot prevent, and say what went
  wrong and how to fix it?
- User engagement, where people choose whether to keep using it: does it give them reason to trust it and come back?
- Reach: where the people lines include users with different abilities, languages, or setups, can they all use it?

Weigh these by the people lines: a tool its author runs twice a year needs a clear error and a dry run more than
engagement. Common findings: an error that shows a stack trace instead of the cause and the fix; a destructive command
with no confirmation or dry run; two commands that name the same option differently; output that only the author can
read. `cli-ux-design` covers command-line tools in depth, `usability-engineering` other interfaces, and
`accessibility-engineering` accessibility. A finding reasoned from reading is a prediction until a real user, or a run
in the walkthrough, confirms it.

## Documented

A newcomer can see where the project is going. Users and contributors can find and follow the guidance for their tasks.

Start at the README and follow the project's route to its goals. State why the project exists, whom it serves, what
it aims to deliver, where its scope ends, and what evidence would show success. Check that the README, goals, roadmap,
and stated support agree where they cover the same ground. Distinguish current behavior from a future target.
Report missing or conflicting answers with their effect on a decision. A short README can hold the answers.

- Does the README say what the project is for and who it is for in its first lines?
- Do the docs cover installing, starting, and using it, and the reference for its external interface beyond code
  comments?
- Is there a short description of the architecture: the top-level parts and how they fit?
- Is each claim still true: commands that run, paths that exist, behaviour the code still has?
- Does each routine task have one authoritative procedure from prerequisites through completion? Check development
  setup in particular. Link to shared reference material and keep the steps together.
- Can a reader spot the needed command, fact, figure, or limit? Use plain terms, explain necessary jargon where
  it first matters, and flag prose that repeats accessible code or output without explaining a decision.
- When setup, commands, or behavior change, how does the project check the affected guidance in that same change?
- Does each fact have one authoritative home that other pages can link to?
- Do the docs say how to contribute, how to run the checks, and what changed between releases?

Common findings: setup steps that fail on a clean checkout; a README that describes features the code no longer has;
no architecture description, so every newcomer reverse-engineers the layout; accurate steps split across pages with
no complete procedure. `documentation-architecture` checks docs for truth in depth, `readme-writing` the README,
`repo-community-docs` the other common repository documents, and `documentation-writing` guides and references.

## Sources

The qualities are project-level readings of these sources; none of them defines quality for a whole project.

- **ISO/IEC 25010:2023**, the product quality model. Maintainability is a product's capability to be modified by its
  intended maintainers effectively and efficiently, through modularity, reusability, analysability, modifiability,
  and testability. Flexibility is its capability to be adapted to changes in its requirements, contexts of use, or
  system environment, through adaptability, scalability, installability, and replaceability. The standard counts
  adaptation within maintainability's scope too; the skill separates Changeable and Adaptable by who adapts the
  project and why. Interaction capability covers appropriateness recognizability, learnability, operability, user
  error protection, user engagement, inclusivity, user assistance, and self-descriptiveness; Usable's reach question
  draws on inclusivity and user assistance. Organized, Changeable, Adaptable, Usable, and Documented draw on these.
- **ISO 9241-110:2020**, interaction principles: suitability for the user's tasks, self-descriptiveness, conformity
  with user expectations, learnability, controllability, use error robustness, and user engagement. Usable follows
  them. ISO 9241-11:2018 defines usability as an outcome for specified users, goals, and context, which is why every
  review starts from the people lines.
- **IEEE Std 610.12-1990** and the **SEI reports on maintainability (2020) and extensibility (2022)**. IEEE separates
  maintainability, extendability, and flexibility. SEI measures maintainability as the work needed to modify, test,
  and maintain the software, and treats extensibility as adding capabilities through planned extension points
  without changing the core. Changeable and Extensible draw on these. The scenario checks follow SEI's advice to
  analyse concrete change scenarios; SEI adds code and history metrics once a system exists, which `coding-standards`
  and `architecture-review` cover.
- **OpenSSF Best Practices badge criteria**: basic documentation on installing and using the project, reference
  documentation for its external interface, an architecture description, a quick start, and an effort to keep the
  documentation consistent with the current version. Documented draws on these.
- **Aghajani et al., ICSE 2019**, and **Steinmacher et al., 2015**: Aghajani's taxonomy of documentation issues
  puts correctness, completeness, and being up to date among the problems with what documentation says. Steinmacher's
  review groups the barriers newcomers meet into social interaction, previous knowledge, finding a way to start,
  documentation, and technical hurdles. The first-contribution walkthrough targets the last three.
