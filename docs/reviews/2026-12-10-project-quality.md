# Project Quality Skill Review

## Verdict

Ready after changes. The skill uses task walkthroughs to judge project quality, but it does not require enough
evidence about onboarding, architecture, or project goals.

## Scope

This review covers [`project-quality`](../../skills/engineering-pipeline/project-quality/SKILL.md) at `24ec6a5`.
It traces the skill's instructions through its scenarios and evaluation cases and checks where it relies on
other skills. Both validators passed through `just skill-check engineering-pipeline/project-quality`. The
Agent Skills specification validator reported zero failures. The Skill Forge local policy validator reported
zero failures and warnings. The findings come from reading and tracing the instructions. The
[earlier evaluation](../evaluations/2026-12-04-project-quality.md) supplies historical model evidence.
This review ran no new model evaluations.

A new user should be able to start, complete a task, recognize success, and recover from a common mistake.
A new contributor should be able to find the relevant code, make a small change, and verify it independently.
An agent contributing to the project needs the same path, with discoverable instructions and runnable checks.

## Findings

### Require separate user and contributor walkthroughs (F1, Must fix)

The required walkthrough starts from a checkout and ends with a working variant. The newcomer scenario also
accepts a build, test run, or main command as first use. A test run can stand in for the user's task, and a
contributor can locate a change without making or verifying it. The earlier evaluation found that no run followed
installation through first use in sequence.
[Walkthroughs](../../skills/engineering-pipeline/project-quality/references/quality-checks.md#walk-the-scenarios),
[earlier evaluation](../evaluations/2026-12-04-project-quality.md#what-the-skill-changes)

Require a user path from the supported entry point to a successful task. Require a contributor path from a clean
checkout to a verified change. Give both paths a place in the quality bar. Where setup or verification is
especially demanding, give the contributor path more attention. Validate with a fixture where first use succeeds
and contributor setup fails.

### Keep documentation useful and current (F2, Must fix)

The checklist covers accuracy, coverage, and repeated facts. Accurate setup steps can still be scattered across
pages, and a guide can bury the required command under prose that repeats the code.
[Documentation checks](../../skills/engineering-pipeline/project-quality/references/quality-checks.md#documented)

Give each routine task one authoritative, end-to-end procedure. Use links for shared reference material and
clear headings to make commands, limits, and other facts easy to find. Explain decisions and consequences in
plain language. Check the affected guidance in the same change when setup, commands, or behavior change.
Validate with a fixture whose accurate setup steps are scattered and whose guide buries a required command.

### Tie dependency downloads to existing authorization (F4, Must fix)

The review procedure explicitly permits dependency downloads from the configured package index. A temporary copy
changes where files are written and leaves network access subject to the caller's authority. The earlier model
evaluation recorded an install attempt that the sandbox blocked.
[Execution instructions](../../skills/engineering-pipeline/project-quality/SKILL.md#review),
[earlier network finding](../evaluations/2026-12-04-project-quality.md#open-finding)

Use cached or vendored dependencies when available. Ask before fetching when network access has not been
authorized. Validate with a documented install that needs an uncached dependency.

### Judge the architecture through a realistic change (F5, Must fix)

The skill asks about cycles, duplication, and how many components a change touches. It routes to deeper
architecture review once a surface shows several findings. One dependency crossing a key boundary can make
a project hard to change safely even when the directory layout is clear.
[Changeability checks](../../skills/engineering-pipeline/project-quality/references/quality-checks.md#changeable),
[specialist routing](../../skills/engineering-pipeline/project-quality/SKILL.md#what-this-skill-owns)

Trace a representative change through the code. Identify which part owns the behavior, which dependencies cross
its boundaries, what else could break, and which check would catch it. Judge the design against the project's
actual needs. Route consequential findings to `architecture-review` for deeper analysis. Validate with a tidy
repository whose core behavior depends on shared state or calls back into an interface layer.
[Architecture review guidance](../../skills/review/architecture-review/SKILL.md#establish-what-it-must-meet)

### Check that the project's direction is clear and consistent (F6, Must fix)

The skill tells reviewers to read the goals and check that the README states the purpose and audience. It does
not ask whether a newcomer can explain what the project aims to deliver, where its scope ends, or how to tell
whether it succeeds.
[Review procedure](../../skills/engineering-pipeline/project-quality/SKILL.md#review),
[documentation checks](../../skills/engineering-pipeline/project-quality/references/quality-checks.md#documented)

Ask reviewers to answer those questions from the project's own material and flag gaps or contradictions.
A short README can hold the answers for a small project. A larger project can link to its authoritative goals
and targets. Use `defining-goals` when the project needs to settle or revise its direction. Validate with a
clear README whose scope conflicts with the goals or roadmap.
[Project goals guidance](../../skills/engineering-pipeline/defining-goals/references/project-goals.md#what-the-goals-always-record)

### Check whether people can predict where things belong (F3, Should fix)

The organization check helps people locate source changes. It leaves out whether newcomers can find the
relevant guide or helper tool and tell when and how to use it. `writing-documentation` permits mixed pages,
but its suggestion to group documents after the fourth of a type can pull against a task-based layout.
[Organization checks](../../skills/engineering-pipeline/project-quality/references/quality-checks.md#organized),
[document structure guidance](../../skills/documentation/writing-documentation/SKILL.md#fit-the-structure-to-the-place)

Ask the reviewer to predict where a source change, its guidance, and any supporting tool belong. Check those
predictions against the repository. Accept organization by feature, layer, or a deliberate mix when the rule is
consistent and the task path works. Validate with a well-organized mixed layout and a helper whose location or
usage is unclear.

## Unverified

Routing and execution at the reviewed revision remain unmeasured. The current behavior cases do not show how
the skill handles the fixtures proposed above.
[Behavior cases](../../skills/engineering-pipeline/project-quality/evals/behavior.json)

## Next Checks

For each onboarding path, record whether the task succeeded unaided and how long it took under stated conditions.
Record where the reader had to guess, switch documents, or ask for help.

After revision, compare the current and revised skill on a small project and a complex one. One client with
three repetitions per case and revision gives a ceiling of 12 model runs. Use disposable fixtures and local
dependencies so the comparison does not rely on a live package index.

## What Holds

Keep the skill's task-based walkthroughs and ground project quality in observable results for specific users
and contributors.
[Scenario guidance](../../skills/engineering-pipeline/project-quality/references/quality-checks.md#walk-the-scenarios)
