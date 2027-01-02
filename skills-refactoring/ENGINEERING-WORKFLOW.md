# Rework of the Engineering Skills

This document keeps track of one larger piece of work: how the skills for engineering work together, from an idea to
verified work. We look at the whole workflow first, and change single skills only after that. It collects the problems
that I have with these skills, the material for the work, and the jobs of the skills that are ready to be worked on.

It is temporary, like the [list of finished skills](SKILL-REFACTORING.md). How the workflow was built is in
[docs/engineering-pipeline.md](../docs/engineering-pipeline.md). Keep everything here free of private projects, because
this repository is public.

**Next step:** I review the proposals for the workflow, which an agent prepares with opinions from other models. Then we
agree on the job of the leading skill. No skill changes before that. I still look for examples of specs that I consider
good, for projects of different complexity.

## What the Workflow Should Do

Projects start from different points. Some start with a brainstorming and a few plans. Some start with a single
`PLAN.md`, because I already know more or less what I want to do. Others start with requirements and specs, and go on to
detailed designs and implementation plans.

Where to start and how much to write depends heavily on how complex the task is. From each starting point, the work
should still go through the same core pipeline:

1. many kinds of input
2. one or several designs
3. a design review
4. one or several implementation plans, with or without milestones
5. plan reviews
6. implementation slices
7. the implementation, and what follows it

## Problems

An entry says what goes wrong, in which skill or between which ones, and an example if there is one. The examples come
from the specs and designs of two projects that were written with these skills: a small home project, and a larger tool
for agents.

### Nothing Tells Agents How to Fit a Spec or Design to the Task

This is the main problem. A complex project needs a more complex design, and separate specs and designs for its
subsystems are fine there. A simple one does not need them. The amount of text, the number of files, and the form of
the document should all follow from the task.

The skills already ask for this, but they do not say what it means:

- `writing-specs` says to keep a bounded spec in one file "while a reader can load and review it comfortably".
- `technical-design` says to use "the smallest design depth that settles the consequential system choices".
- The pipeline document has "Proportion" as a principle.

None of them has the agent decide with the user, before it writes, how much this project deserves. They test each
requirement on its own, but never the whole.

### Specs and Designs Try to Close Every Hole

The goals of the home project ask for something robust that tolerates faults and recovers by itself. That is a lot to
ask, and it needs careful specs. But the specs try to cover every single case, as if the project were the backbone of a
country's banking system.

Each failure gets its own mechanism, and each one has a reason, but nobody adds up what all of them cost to build, run,
and understand. A rule that every addition has to earn its upkeep did not stop this, because it was applied to one
addition at a time.

### Too Many Files for the Size of the Project

The home project has eight spec files and two more for decisions and old numbers, and a design for each part. They were
split because one file became too long. The real question was why it became so long. For a project of that size, I would
take one file over many.

The skills make this grow: `writing-specs` splits a large spec by domain, and `technical-design` then proposes one
design file for each domain.

### Too Many Requirements Are a Must

The home project has about 170 requirements, and 104 of them are a Must. Nobody can follow them all, and the priorities
no longer help to decide what to build first.

### The Documents Miss What the User Wants Most

- **The everyday use is missing.** In the home project, the most common task became the heaviest path: a full test run
  of about 50 minutes for each change, however small. The designs of the tool for agents show none of its commands as an
  agent would see them, although ease of use for agents is one of its goals.
- **There is no smallest useful version,** and no order of value.
- **What is general and what belongs to one person's setup is mixed,** so somebody else cannot tell what to reuse.
- **The product that already works is left out.** New designs do not say how far they are from it, or what the rewrite
  costs and brings.

### Decisions Are Made Too Early or Too Quietly

- **Specs contain design,** such as programming languages and internal test details.
- **An expensive requirement does not go back to the user.** One Must helped to bring in a permanent background process
  with its own database. The document does not ask whether a weaker requirement would do.
- **A limit that defeats a goal stands near the end of a design,** where the user can easily miss it.
- **Designs are accepted while their basic assumptions are untested,** where a small prototype could have settled them.

### The Documents Are Hard to Read

- One requirement holds several rules, exceptions, and references to other files.
- Requirements, acceptance criteria, and the evidence for each Must say the same thing three times.
- Designs explain at length why other options lost, but show no example and no ordinary use from start to end.
- A document says "accepted" although its main idea was dropped later, and only another file says so.

### The Workflow Is Splintered into Many Skills

The steps of the workflow, and above all its reviews, are spread over many skills. Six skills only review: plans,
architecture, code changes, security, conformance with the spec, and the quality of a whole project. `writing-specs` has
a review part of its own too. From an idea to a reviewed plan, eight skills with about 23,700 words can take part, and
no skill shows the whole way. Only the pipeline document does, and agents do not load it.

### A Likely Cause

The process mostly asks what is missing and what could go wrong, so each round of writing and review adds something.
Four questions are missing or come too late:

- What does a normal day with this look like for its user?
- What is the smallest version worth having?
- What does the whole thing cost to build, run, and understand?
- Which requirement should become weaker, because its solution is too expensive?

## Material

An entry says what it is, where it is, and what to take from it.

- **Examples of good specs for projects of different complexity.** I will look for them.
- **[`spec-driven-development`](https://github.com/addyosmani/agent-skills/blob/abeb209c43eb9fff62ab078d48c16d8d11d6257c/skills/spec-driven-development/SKILL.md)
  by Addy Osmani,** as a counterexample to our many skills. One skill of about 2,700 words leads from the request to the
  implementation, and points to other skills for the details of planning and building.
- **[`writing-plans`](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-plans/SKILL.md)
  and
  [`brainstorming`](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/brainstorming/SKILL.md)
  in Superpowers, by Jesse Vincent,** as another example of how to define a workflow. `brainstorming` says how big the
  work is before it writes, and the size decides between no document, a short design, and a full one. Spec and design
  are one document. `writing-plans` compares the length of the plan with the length of the spec.

## Ideas

An idea here is not decided. An entry says what it would change, what I think of it, and what is still open.

- **Agree on a short frame before anything is written.** It says what the work is and for whom, what happens if it
  fails and which failures are fine, the smallest version worth having, and which documents the work gets, with their
  rough length. If the work outgrows the frame, the agent comes back to the user instead of adding a file. I think this
  could be a workable path. Still open: how the agent judges the size, and which skill holds the frame.

- **First sketch of the skills,** proposed by an agent. The number of skills looks about right to me:

  - **The leading skill** agrees on the frame, chooses the shortest way through the pipeline, and says where the user
    approves something. It leaves the details to the others, so that it stays small.
  - **One skill for specs and designs,** from `writing-specs` and `technical-design`. By default, both are one document.
    Separate ones are for complex projects.
  - **One skill for plans,** from `implementation-planning`.
  - **One skill that reviews these documents,** from `plan-review`, `architecture-review`, and the review part of
    `writing-specs`.
  - `incremental-implementation`, `review-code-changes`, `security-review`, and the skills for goals, ideas, interviews,
    tests, and autopilot runs stay separate.
  - Still open: where the check of the finished work against its documents belongs, which is `spec-conformance-review`
    now.

## Jobs That Are Ready

A skill gets an entry here when we have agreed on its job. Then it goes through
[`skill-production`](../.agents/skills/skill-production/SKILL.md).

## Decisions

- **A small leading skill, and skills behind it that also work alone.** The leading skill shows the whole way, in the
  style of Osmani's `spec-driven-development`, which I think covers what I need. I can still start in the middle, for
  example with a finished `PLAN.md`. A plain chain, where each skill only hands over to the next, was the other choice.
