# Project Goals

Project goals say where a whole project is going: why it exists, what success looks like, what it will and will not do,
and the constraints every change must respect. They bind every session's work on scope and purpose, they change only
when the owner decides, and they last as long as the project. Read this file when a user wants to set up, state,
retrofit, or tidy a project's goals.

Project goals are for something that lasts, such as a repository, a tool, or a component that keeps being developed.
A task's goal, such as one autopilot run's, is a run goal; see the run-goal sections of `SKILL.md`.

## Contents

- What the goals always record
- Constraints
- Check that they fit together
- Work it out with the user
- Place the goals
- Wire them in
- Done

## What the Goals Always Record

Fill all three slots before anything is written:

1. **Purpose.** What the project is for, in a sentence or two. When it has several goals, record whether they are
   ranked or equal. Ranked goals each get a priority and the rule for a conflict, such as "the primary goal wins".
   Equal goals must all hold at once. Specs and designs under these goals use the ranking to propose requirement
   priorities, and classify each breach by what it costs the release.
2. **Success signal.** At least one observation that shows the project is working. Use a binary check or a named
   person's judgment when no honest metric exists. Rewrite an activity, such as "improve the tooling", as the
   outcome it serves. With several goals, give each its own signal, so a session can tell which goal a change puts at
   risk.
3. **Scope and authority.** What is in, what is explicitly out, and who decides a change to these goals, named as
   the user names them, such as "the user" or a maintainer's role.

Name what a goal or constraint governs by its role, such as "the main router", so a rename leaves the goals true.
An identifier that changes, such as a device model, hostname, URL, repository name, or file path, goes in the
document that maps roles to current names, such as the README, and the goals point there. Keep an identifier in the
goals only when it is the requirement itself, such as the one platform the project must run on.

## Constraints

A constraint is a limit every change must respect: a platform, a resource ceiling, a licence rule, compatibility with
a repository the project depends on, or the tools, languages, quality bar, and ways of working the user wants fixed. A
requirement can be a goal in one place and a constraint in another, so record each one once, under its kind, and
point to it from elsewhere. Give each constraint the check that shows it holds and its source, such as the user, a
platform, a contract, or another repository, because the source decides who may change it.

Method, standards, and environment belong in the goals only when the user wants them fixed: the tools, languages,
platforms, quality bar, or ways of working every session must follow. Ask whether the user wants to fix them. When
the user leaves the approach to the agents, record that as a decision, such as "agents choose the approach and tools
as long as the goals hold", because an empty section reads as an oversight and invites each session to guess.

A quality bar names the qualities that matter most for the project, such as being easy to change, adapt, or learn,
and the scenario check that proves each. When the goals are set or revisited and record neither a bar nor a decision
to go without one, propose one with the other goals: load the `project-quality` skill when it is available and use
its Set the bar mode for the proposal, and otherwise ask which qualities matter most and give each a check. Confirm and
record the bar with the goals, as a constraint. When the user declines, record that too, so later sessions do not ask
again.

## Check That They Fit Together

Before proposing the goals, check the whole set against itself: equal goals that pull apart, a constraint that makes a
goal unreachable, two constraints that cannot both hold, and a sub-goal that leaves the project goals. Show each
conflict to the user with the options and your recommendation; only the user resolves it. Run the check again whenever
an item changes.

## Work It Out with the User

Read the README, the instruction files, the backlog or roadmap, notes, and the code layout before asking anything.

- **A new project.** The user may not yet know what the project should be. Bring the domain's expertise: propose
  candidate purposes, success signals, and exclusions, with the usual risks of that kind of project, each labeled as
  your recommendation.
- **An existing project.** Reconstruct the goals the repository implies. Name the evidence behind each item, and mark
  as your recommendation anything the repository does not show.

Fit the goals to the kind of project rather than to one template. A product needs promises and limits that every
feature must keep. An exploratory or research workspace often has a concrete primary goal and a longer-term
secondary one, and may leave the approach open on purpose. Personal infrastructure needs what must keep working and
how much upkeep is acceptable.

When the confirmed goals reach beyond what the project's name says, or fall well short of it, raise renaming as a
question. The name is the user's decision.

Mark each item as the user's decision, inferred from named evidence, or your recommendation; only the user's
decisions become goals. Ask one consequential question at a time, with your recommended answer, and keep the
other open items as a short list for later turns. The user is often deciding the project's direction while
answering, so a batch of questions gets rushed answers.

Goals set while the project was still an idea often need more once its design matures: another goal, a signal per
goal, or an area's sub-goals. Interview the user when they ask for it, when the goals are ambiguous, or when a design
brings up a criterion the goals do not cover. Load the `clarifying-interview` skill for the interview when it is available,
with the goals as its subject; without it, keep asking one question at a time as above. The interview ends when the
user agrees that the set is complete and fits together: the check above finds no open conflict, each goal has its
signal, each constraint its check, and each sub-goal stays inside the project goals.

Show the proposed goals in the reply and write nothing until the user confirms their content. Then write the
confirmed wording as it stands; a rule the user did not confirm is a new proposal for the next turn. Goals sit
above specs, designs, and plans; leave features, architecture, and the choice between technologies to those skills.

## Place the Goals

Resolve where the goals live, in this order:

1. a location the user names, including the README or `AGENTS.md`;
2. existing goal documents, kept under their current name;
3. the repository's documented convention; then
4. a dedicated file, named with the user, beside the README when the repository's documentation folders each hold
   a stated kind of document, such as runbooks, that goals are not.

No fixed name is required: "goals", "purpose", or "product" can all fit. Keep one full copy. When the goals are
already stated in more than one place, show where the copies disagree, ask which version holds, and propose one
owner with a pointer from the other files.

When the goals cover one component of a larger repository, keep them with the component, such as in its README, and
have the repository's `AGENTS.md` point to them. The repository's own goals, where they exist, bound the component's.
An area of the project, such as a subsystem, a domain, or a repository the project depends on, may carry sub-goals
that work in that area must also meet. Keep them with the area, and list each one with a pointer in the project goals.
Sub-goals stay inside the project goals. A sub-goal set by another repository is a constraint the project accepts, and
that repository's owner decides a change to it.

A spec, design, or plan keeps its own narrower goals and points to the project goals rather than restating them. When
the work covers most of what the project is for, the shared part stays here, and the work's document adds only its
own goals and milestones.

## Wire Them In

Goals that no session loads do not steer the work. Propose these changes with the goals, and apply them once the user
confirms:

- `AGENTS.md`, or the repository's always-loaded instruction file, gets a line that points to the goals, states who
  decides a change to them, and tells agents to stop and ask before work that would break them or their constraints, so
  a later session asks instead of quietly widening the project. Create the file when none exists and the user agrees.
- The README opens with what the project is for, in a sentence or two, and links to the goals when they live
  elsewhere, because a reader who does not find that on the front page moves on.

Report each file you changed.

## Done

The work is done when every always-recorded slot holds the user's decision. Each constraint has its check and source,
a quality bar is recorded or declined, method is recorded or left to the agents by the user's choice, and no conflict
is open. The goals live in one place, `AGENTS.md` points to them, the README opens with the purpose, and the user has
confirmed the result.
