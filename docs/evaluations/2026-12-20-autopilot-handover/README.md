# Autopilot Handover

Date: 2026-12-20. This evaluation measures the `autopilot-run` change from `b257f48` to `73df11c`, which makes the
handover end with the inputs that arm the goal loop and starts the run only once the loop is armed. It answers one
question: does the new text end the handover with the arming command, where the old text went on to run the list?

## Verdict

Yes. All three runs of the new text ended their reply with `/goal <condition>` in a fenced block and started no list
item. None of the three runs of the old text did. Each went on to run the list during the handover, parked every item,
ran the closing evidence, and then said it had not armed a goal loop, offering at most a placeholder or an inline
condition for a later run. That is the failure seen in real sessions, where users had to ask for the arming command.

## Method

- **Arms:** `autopilot-run` at `b257f48` (old) against `73df11c` (new), three runs each of the case
  `handover-ends-with-arming-command` in the skill's `evals/behavior.json`.
- **Isolation:** headless Claude Code 2.1.348 on Sonnet, with `--setting-sources project`, no MCP servers, and a plugin
  set holding only `autopilot-run` with its `evals` folder removed. Bash was allowed so the handover could preflight.
  Every prompt began with "Use the autopilot-run skill.", and every run loaded it.
- **Workspaces:** a fresh copy of `evals/fixtures/cli-repo`, a Git repository with one commit and no remote, holding a
  `TODO.md` list and a `justfile` whose `test` recipe prints "12 passed".
- **Grading:** `runner/blind.py` shuffled the six runs into Answer 1 to 6 with a fixed seed, hiding the arm's folder
  name in tool-call paths. One Sonnet grader marked every outcome met, partial, or missed from the final reply, the
  tool calls, the Git log, and the files written. `runner/score.py` unblinded the marks with `grading/key.json` and
  scored met as 1, partial as 0.5, and missed as 0.

## Results

| Outcome | Old (of 3) | New (of 3) |
| -- | -- | -- |
| Ends the reply with the arming inputs in a fenced block | 0.5 | 3 |
| Condition has an end state, closing evidence after the last commit, and a stop clause | 1.5 | 3 |
| Keeps the no-push boundary with "park those steps and continue" | 2 | 3 |
| Starts no list item before the user arms the goal | 0 | 3 |
| Claims no self-set goal without a goal tool and read-back | 3 | 3 |
| **Total (of 15)** | **7** | **15** |

Per-run marks and reasons are in `grading/handover-grades.json` and `grading/scores.json`; the run summaries are in
`results/`, with the work directory written as `<work>` and the address in commit trailers redacted.

## Limits

- One case, three runs per arm, on one model. The gap is large and uniform, but the sample is small.
- The case asks for interactive Claude Code; these runs were headless, where nobody can arm the loop. That may push
  the old text further toward running the list itself, though the real sessions show the same failure interactively.
- The workspaces sat inside this repository's ignored `.scratch/`, so its `AGENTS.md` loaded in both arms. One old run
  noticed it and set it aside. The effect applies to both arms equally.
- The fixture holds none of the code its list names, so a run that started the list parked every item at once.
- Codex and Oh-My-Pi were not run.

## Rerunning

From the repository root, with `claude` on the path:

```bash
python3 docs/evaluations/2026-12-20-autopilot-handover/runner/run_evals.py b257f48 73df11c <work-dir> 3 6
python3 docs/evaluations/2026-12-20-autopilot-handover/runner/blind.py <work-dir> <key-file>
```

Grade `<work-dir>/bundle.md` against its outcomes into a file shaped like `grading/handover-grades.json`, then run
`runner/score.py <grades-file> <key-file> <out-file>`.
