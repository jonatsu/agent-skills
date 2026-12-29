# Running and Isolating Headless Agent Runs

What did we learn about running and isolating headless agent runs, and what would we need for a better harness? This
record keeps the notes of the 2026-12-29 research and trials, so that a more advanced harness can start from them.

## Decisions

- Plain promptfoo runs the evaluations, in [`evaluations/`](../../../evaluations/README.md).
- The runs move into rootless Podman containers. One `podman run -i` keeps standard input, and in the comparison it
  started faster, used less memory, and cleaned up after a killed launcher. The launcher that followed is
  [`evaluations/agent_box/`](../../../evaluations/README.md#run-each-agent-in-a-container).
- microsandbox is the second choice, for code that nobody trusts, because it gives each run its own kernel.

A sandbox launcher that is still in development may replace the Podman launcher later. That was not tried. A
replacement has to take the agent's arguments and pass standard input, output, and the exit status through. Whether it
keeps host paths inside the guest and forwards the environment variables that the Agent SDK sets needs checking.

## What the Record Holds

| File | Reader's question |
| -- | -- |
| [isolation.md](isolation.md) | How do Podman and microsandbox compare, which commands worked, and what goes wrong? |
| [tools.md](tools.md) | Which tools can measure and improve skills, what did the promptfoo trial show, and what do the terms allow? |
| [earlier-evaluations.md](earlier-evaluations.md) | What did earlier skill evaluations teach? |
| `runner/` | The scripts that repeat the isolation comparison |

"Measured" means run on 2026-12-29 or, for earlier evaluations, on the date given. "Read" means taken from a document
or source code.

## What a Harness Has to Meet

1. Subscriptions only. Claude and Codex are reached through their own commands and logins, with no API key, for
   grading and optimizing too.
2. Real agent runs: the product loads the skill, and the agent uses tools and files.
3. It answers two questions: does the skill load when it should, and only then, and is the work better with it than
   without it or with the old version?
4. Runs are comparable: a fresh session and a clean project for each, only the skill changes, several repeats, and a
   record of the model, the versions, time, and tokens.
5. Both product families run in one comparison, with cases written once.
6. Scripts grade where they can and a model where they cannot, with the evidence kept.
7. Proposing better wording from failures would help, but only after measuring works.
8. It is installed at a pinned version, starts with one command, and is small enough to maintain.
9. A run does not change the user's own configuration, and reads no memory or other skills unless the test says so.

[earlier-evaluations.md](earlier-evaluations.md#lessons-for-a-new-harness) adds the lessons that a design has to
respect.

## Unproven

- No run used a real login or made a real model request in the isolation comparison. Whether Anthropic accepts a
  setup token that the proxy sends on is not tested.
- microsandbox's replacement of a credential header on the way to a local TLS server was not measured. The safety hook
  on the test computer blocked creating the test certificate's `.key` files, and no other route was tried.
- Neither promptfoo nor the Agent SDK ran through either launcher. `runner/drive.py` imitates their stream-JSON pipe.
- macOS and Windows were not tried.
- Memory was measured with a trivial stand-in conversation. Real runs are larger with both tools.
- microsandbox 0.8.7 adds `msb run --stream` (read in source), which may make its launcher one command.
- Whether OpenAI's terms cover a third-party tool that drives Codex on a ChatGPT plan.

## Open Points for a More Advanced Harness

- Real runs through the container launcher. It has run only against a stand-in for the model.
- Trials not run yet: a case where a skill should load but does not, a behaviour case with several outcomes, a
  comparison of two versions of a skill, Codex as the grader, and several user turns.
- What `evaluations/` does not do, as its [known limits](../../../evaluations/README.md#known-limits) say: cases with
  several turns, the `grade.py` scripts of some skills, and fully blind grading.
- Rendered pictures for the grader, where the output is a diagram.
- A check of the model grader against hand labels.
- A step that proposes wording from failures, such as GEPA ([tools.md](tools.md#gepa)).
