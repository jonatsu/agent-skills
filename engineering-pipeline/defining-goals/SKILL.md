---
name: defining-goals
description: Define goals and the constraints they must respect, at two scales, a project's lasting goals and constraints (purpose, success signals, scope, limits, who decides), set up, retrofitted, or revisited, wired into README and AGENTS.md; or one run's measurable finish line, armed in the goal loop (/goal, create_goal). Use to set up, state, revisit, or tidy a project's goals, constraints, or purpose, to check that they do not conflict, or to set a goal before autopilot work; not for unformed ideas (idea-brainstorming), acceptance criteria (writing-specs), implementation plans (implementation-planning), or ordinary tasks.
license: Apache-2.0
metadata:
  author: Joonas Onatsu
---

# Defining Goals

A goal names an outcome and the evidence that proves it. A constraint names a limit that must keep holding, the check
that shows it holds, and where it comes from. One requirement can be either, depending on the work: a latency target
is the goal of a performance project and a constraint on a feature run in the same repository. This skill writes goals
and their constraints at two scales, and the request decides which:

- **Project goals** say where a whole project is going: its purpose, success signals, scope, the constraints every
  change must respect, and who decides a change. They last as long as the project and bind every session. Use this mode
  when the user wants to set up, state, retrofit, revisit, or tidy a project's goals or purpose, whether the project is
  new or already exists. Read [references/project-goals.md](references/project-goals.md) and follow it; the rest of this
  file covers run goals only.
- **Run goals** set the finish line for one task or agent run and arm it in the harness's goal loop, so work
  continues until the evidence exists. Use this mode for a goal, objective, or autopilot run, including a one-off
  task that belongs to no project. In the engineering pipeline
  it follows `implementation-planning` and precedes `incremental-implementation`; for a bounded request with no
  plan, it is the whole of the preparation. Run, outcome, unit, and slice mean what `implementation-planning`'s
  Planning Terms define.

A run goal never rewrites the project goals. When the requested run would break them, stop and ask, because the
project goals belong to their owner.

Every harness with a goal feature runs the same loop: the user sets an objective, the harness resumes the agent
whenever it would stop, and something judges whether the objective is met. The objective text is the only part of
the conversation the loop reliably sends back, so it must carry everything the judge needs.

## Confirm a Goal Is Wanted

Use this skill when the user asks to define, set, or sharpen a goal, asks for goal-backed or autopilot work, or
wants "done" made measurable before a long unattended run. For an ordinary task, do the work directly: a goal
pays for itself only when a loop or a long run needs an explicit finish line.

Take the outcome from its authority rather than inventing it. An accepted plan supplies the final integration
gate, a requirements specification supplies acceptance criteria, and a bounded request supplies its own
result. When the repository states project goals, read them first and carry their scope and limits into the
run goal's boundaries. The deliverable is the goal itself, not a plan file. When the purpose itself is
unsettled, return to `idea-brainstorming`; when intended behavior or acceptance is open, to `writing-specs`; when
the work spans several dependent units with no plan, to `implementation-planning`.

## Write the Goal

Write the goal in five parts:

1. **Objective:** the concrete thing that will be true, and the artifact, system, or behavior it concerns.
2. **Success criteria:** the binary or quantitative thresholds that define success.
3. **Verification:** the exact commands, checks, or observations that prove each criterion, and what passing
   output looks like.
4. **Boundaries:** what is in scope, what is out, and constraints that must keep holding, such as files left
   untouched or checks that stay green, each with the check that proves it holds.
5. **Stop conditions:** when to stop and ask instead of grinding, such as a decision the user owns, a criterion
   proved unreachable, or a boundary that would have to break.

The goal is ready to arm when each part is concrete enough that someone outside the session could check it.
Rewrite a weak goal when local context makes the rewrite safe. Arm only an outcome: rewrite an activity goal, such as
"make progress", "keep investigating", or "improve the tests", as the outcome it serves.

Make it quantitative where the domain supports it, with numbers that represent real success rather than
decorative precision:

- **Bug:** reproduce it first, then fix it; success is a check that failed before the fix and passes after.
- **Tests:** the exact command and the required pass condition.
- **Performance:** the metric, the threshold, the measurement method, and the number of runs.
- **Quality work:** an observable bar, such as lint, type check, and tests passing, a count of reviewed
  examples, or an artifact the user approves.
- **Research:** the decision the research must enable, the sources or systems in scope, and the evidence
  standard.
- **Operations:** the healthy state, the observation window, the failure threshold, and the rollback or
  escalation trigger.

Ask one short question only when a reasonable rewrite risks pursuing the wrong outcome, aimed at the missing
threshold, environment, or minimum evidence. When the user has no metric, propose the most honest binary check
available and ask them to confirm it.

Strong: "Reduce checkout API p95 latency below 250 ms on the documented slow path with the smallest safe
server-side change; verify with `npm run test:checkout` passing and the local latency benchmark showing p95
under 250 ms in 3 consecutive runs." Weak: "Make checkout faster."

## Check That They Fit Together

Before arming, check the goal's criteria and boundaries against each other, and against the project goals and
constraints: two criteria that cannot both pass, a boundary that rules out the only route to a criterion, or a project
constraint the objective would break. Ask the user about each conflict, with the options and your recommendation,
because resolving it is their decision: never drop or loosen an item to make the set fit. The goal is ready to arm
when no conflict is left open.

## Carry the Closing Check

When a spec, technical design, or implementation plan governs the work, the goal carries the closing check.
Add the success criterion "a conformance review against those documents leaves no Must fix finding open", and make
its verification that review's report. Because the loop re-sends the goal at every stop, the check written here
still reaches the agent at the end of a long run.

Run the review as its own dispatch: a fresh subagent or review lane whose brief names `conformance-review` and
supplies each governing document with its revision and the delivered change. For a small change whose plan lets one
reviewer give both conclusions, that reviewer's conformance conclusion is the verification. A correctness conclusion
never stands in for the conformance one. A mismatch in the code is work for the loop. A mismatch that needs a
document changed is a stop condition, because that document's owner decides it.

## Write the Condition

Compress the goal into one condition of at most 500 characters: the end state, the command whose output proves
it, the pass signal, the closing check when one applies, the boundary that matters most, and the stop condition.
Some judges read only the transcript and run no tools, so write a condition that recent output alone can
confirm. Name the command and its pass signal, such as "`pytest tests/auth` exits 0", rather than "auth works".
The closing check fits in one clause, such as "and a separate conformance review against `docs/design/auth.md`
leaves no Must fix finding open". Ending with "or stop and report when …, and do not continue or retry after such a
stop" lets a judge recognize a goal that cannot be met; without it, a judge keeps rejecting a run that can only
wait for the user.

## Arm the Goal

Identify the harness from your own tool list and system prompt, then read
[references/harness-goal-loops.md](references/harness-goal-loops.md) for how that harness sets, forwards, and
judges a goal. Some harnesses let only the user set one; there, hand the user the exact command to run with
the condition filled in. Set a token or credit budget only when the user named one. Replace an active goal only
after the user confirms the old one is finished or abandoned.

For an unattended run on a task list, the `autopilot-run` skill covers the handover before the user leaves and the
conduct during the run.

In every harness, also write the five-part goal into the session's durable checkpoint or the plan's execution
record. That copy survives a fresh session, and it is the source for every brief written while the goal runs.

## Work Toward It

Run the verification as the last step, after the last change, so the passing output is the latest evidence in
the transcript; a check that passed before a later edit no longer proves anything, the closing review included.
No harness passes a goal to a subagent, so restate in each brief the criteria that lane owns. When a stop
condition fires, stop and report which one, with the evidence, rather than working around it. Declare the goal
met only when every success criterion has its verification output in hand. A run that ends on a stop condition is
stopped, not met: report it as stopped, even where the harness records it as met.
