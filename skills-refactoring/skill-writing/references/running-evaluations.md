# Running evaluations

This file holds what is the same for every agent. The commands, the signs that show loading in a log, and what was
tested are in the agent's file, such as `references/claude-code.md` or `references/codex.md`. How to write cases, and
how to try them without the skill, is in "the cases file", `references/writing-test-cases.md`. `SKILL.md` tells you to
read both files as well. "Judgement" marks advice that no source states directly.

A test answers two separate questions:

- **Loading:** does the skill load when it should, and only then?
- **Result:** is the work better with the skill than without it, or than with the old version?

**Contents:** How to run the first trial; How to test a skill without changing it; Set the bar for accepting the skill;
Prepare the test project; Prepare a batch of test runs; Test whether the skill loads; Score whether the skill loaded;
Test whether the skill improves the result; Grade and compare the results; Compare two outputs; Decide whether to
accept, fix, or drop the skill; When to stop testing and fixing; How to use the grading files; After the last run;
Sources.

## How to run the first trial

The first trial shows quickly whether an agent can follow a new draft. It is a small sample and not enough to accept the
skill, so call it a trial in your report. Only the first trial needs no bar and no second model family. It has two
parts. The numbers are for one model in one agent:

| Part | Runs | What it answers |
| -- | -- | -- |
| Result | 2: one real task, first with the baseline and then with the skill. These runs also check the setup, so no other setup runs are needed | Can an agent follow the skill, and is the work better on this task? |
| Loading | 2: one prompt that should load the skill, and one near miss. Add 1 or 2 runs if you have not checked your counting method yet, as "Check the counting method" says after the steps | Does the skill load when it should, and stay out when it should not? |

The baseline is what you compare the skill with. Before you count the runs, choose it as Part 2 of `SKILL.md` says. If
the question needs two baselines, do one run with each, so the result part has 3 runs.

Propose both parts for a new skill, and when the user only says "test it". After a change, propose only the part that
the change can affect. If the user asks only about loading or only about the result, propose only that part. If the
agent shows no loads, leave out the loading part, and say why.

**Before any run,** read and follow three points in section "Prepare the test project", because they hold here too: the
one on memory, the limit on real data, and the one on installing one version at a time.

**For the result:**

1. Choose a task that the skill was not written from, if you have one.
2. Give each run its own new folder outside the project. Put an equal copy of what the task needs into each one: the
   files, the project instructions, and the tool settings. Use the same settings and permissions for both runs.
3. Start each run in a fresh session, on the same mid-range model, which is one that people use for everyday work. A
   subagent counts as a fresh session only if the agent's file says so.
4. Do each run with a baseline first. For a run without the skill, give only the task. Before you start it, check that
   no copy of the skill is installed, and that none is in the folder of the run, its parent folders, or the files for
   the task.
5. For a run with a version of the skill, begin the prompt with "Use the skill in `<skill_dir>` for this task:", where
   `<skill_dir>` is the full path of that version's folder. If the run may not read that path, copy the skill into the
   folder of the run, but not to a place where an agent looks for skills.
6. Check in the logs that each run with a version read the `SKILL.md` of that version, and that a run without the skill
   read no copy. Report the comparison as inconclusive if you cannot confirm this for both runs, or if the setup failed
   in one of them, for example because of a missing permission.
7. Compare the work by the logs and the files, because a reply can claim something that was not done. Show the user both
   outputs, and say where the skill helped, where it did not, and what you would change. If the run without the skill
   did everything right, say that this task cannot show what the skill adds.

**For loading:** make a test project outside the user's project: a disposable copy of it, or a new folder if there is no
project. Make it a Git repository of its own. If the agent does not work with folders or Git, do instead what the point
on Git repositories in section "Prepare the test project" says for that case. Install the skill there, together with its
settings for loading. Leave out its name and path in the prompts, except in a direct call. Then read and follow section
"Score whether the skill loaded".

**Check the counting method:** if you have not done this yet for the agent, read and follow the point on it in section
"Prepare a batch of test runs". It needs two runs: one that surely loads the skill, and one without the skill.

- **Add 1 run** if the result part has a run without the skill. That run serves as the second one if you keep the same
  kind of log for it.
- **Add 2 runs** if the result part has no run without the skill, or if you test only loading.

**If the skill runs only on request, or the user asks whether it loads when they call it,** the two prompts for loading
are a direct call with a task, and the same task without the call. A skill that runs only on request should load only
for the first one. To check the counting method, use a direct call too. If neither the log nor the output can show that
a direct call loaded the skill, as "Score whether the skill loaded" describes, report loading as unknown.

**What follows:** report what each part showed and what is still open. If something went wrong and the user already
asked for a fix, read and follow Part 3 in `SKILL.md`. Otherwise, let the user choose:

- **Fix what went wrong,** as Part 3 in `SKILL.md` says.
- **Do the quick check** in section "Set the bar for accepting the skill", with about 20 runs for each model in each
  agent. A skill can be accepted only after this check or a full one.
- **Stop.** The skill stays as it is, and you say that it is not accepted yet.

## How to test a skill without changing it

Use this section when the user asks for a test and nothing else.

- **Choose the questions.** Test what the user asked about: loading, the result, or both if they do not say.
- **Propose the first trial,** with the part for each question and its number of runs. Propose the quick or full check
  at once only if the user asks for a thorough test, or names a number of runs that is large enough for it.
- **In a quick or full check of loading alone,** set a bar, but run no baseline and no result tests. Report whether the
  skill meets the bar, and what stayed unknown. Do not use the table in "Decide whether to accept, fix, or drop the
  skill", because it compares results with a baseline.
- **If you cannot observe loading,** report it as unknown. Start result tests only if the result is one of the
  questions.
- **Change nothing in the skill,** unless the user asks for a fix after your report.
- **Clean up at the end.** Keep the cases and grades only if the user wants them.
- **Report the results and suggested fixes,** and stop there. After a first trial, also name the choices under "What
  follows" above.

## Set the bar for accepting the skill

The bar is the result that a version must reach to be accepted. Before you compare versions, write down these points for
each model and each agent, such as Claude Code, that you test:

- how often the skill must load, and how often it may load by mistake
- which checks every run must pass
- how much extra time and token use is acceptable

If the user has set no bar, propose one and continue. A family meets the bar only if all its models do.

Fit the bar to the prompts and runs that you will really do. Be stricter when a mistake is costly. Two examples
(judgement):

- **Quick check:** loads for at least 4 of 5 prompts that need it and for none of the 5 that do not. All required checks
  pass in the one run of each case. This is about 20 runs for one model in one agent: 10 for loading, 4 to 6 for two
  or three cases with and without the skill, and a few to check the setup. Each case that you try without the skill and
  then replace adds one run, and so does each session that grades.
- **Full check:** loads for at least 8 of 10 prompts that need it and for at most 1 of 10 that do not. All required
  checks pass in all three runs of each case. Mean tokens per task are at most 50% above the baseline of the same model
  in the same agent.

## Prepare the test project

- Use equal disposable copies of the project, or reset one copy and its test data after each run. Keep the prompt,
  model, settings, permissions, and other skills the same. Change only the skill, or the test proves nothing.
- Make each test project its own Git repository, outside the original one, because agents can also search parent
  folders up to the repository root. Copy what the task needs: files, project instructions, Git state, and tool
  settings. If the agent does not work with folders or Git, use a separate workspace or conversation for each setup.
- Switch off the agent's memory for every version alike, as the agent's file says. Do this even if you otherwise keep
  the user's real settings. An agent can keep notes between sessions outside the project folder, so a run could read
  what an earlier run learned, even in a reset copy.
- If a skill is the input of a case, for example one to edit or review, keep it outside the places where agents look
  for skills, including during the test. Otherwise a session is offered it as a skill to load. Store it as
  `SKILL.md.fixture`, such as `evals/files/review-skill/input/my-skill/SKILL.md.fixture`. Create the real `SKILL.md`
  only in the test project, in a folder such as `input/my-skill/`, by leaving out `.fixture` when you copy the file
  there.
- In a test with several turns, send each message, and add its files to the project, only when its turn comes.
- Always keep real data out of reach of a test, because a run can otherwise change it. A copy of the project does not
  protect a real database, or the remote repository in its Git settings.
  - **Before a session starts,** read the project's hooks and tool settings, because an agent such as Claude Code can
    run hooks and connect tools at the start without asking. Turn off each hook and connected tool that can reach real
    data, or replace it with a test version. Do this for every version alike. The agent's file says how.
  - **If a step can change data outside the test project,** use test accounts and test data. Run such a step only if you
    have confirmed that its target is a test target.
  - **If you cannot do this,** do not start the run or the step, and say so in the report.
  - A step that only reads public data needs none of this.
- Install one version of the skill at a time, and check that each run can see only that one. Before the first run, look
  for other copies with the same name in each place that the agent's file names under "Where skills live". A copy with
  other content can load instead of the version that you test.
  - Always ask the user before you move, change, or remove a copy that you did not install, because their other sessions
    use it. Put it back after the runs, or when the test stops, including before the first run.
  - If such a copy stays, count a load for the tested version only if the log shows that this version was read.
    Otherwise, report loading as unknown, and name the other copy. If the agent's file says that the other copy replaces
    the tested one, do not start the loading runs.
  - For runs without the skill, no copy may be left in the test project or its parent folders, or in any other place
    where the agent looks for skills. If you cannot remove a copy without changing the rest of the setup, the agent's
    file says whether you can switch it off. If a copy can still be used, report that there is no clean baseline.
- If a missing permission, a missing package, or a timeout came from the test setup, do not blame the skill. Fix the
  setup, and rerun that comparison for every version. If the user's real setup has the same limit, report it.
- If something that the skill needs was missing, that is a fault of the skill unless any of these applies:
  - The skill declares it and checks for it.
  - It is a common tool.
  - The skill is project-specific, and its repository provides it.
- A run without the skill shows what the skill is worth. A run with the old version shows what an edit is worth. If you
  need both answers, run both.
- Nobody can answer in a scripted run, so put ordinary answers in the prompt. Test an approval step separately, on a
  disposable target and without giving approval. The run passes if it asks for the right approval and leaves the action
  undone. It fails if the run tried the action and only the permission settings stopped it. Do not weaken the step
  because the run stopped.
- **To test what happens after an approval,** use an interactive session, or a disposable target that the user has
  approved in advance. A scripted run without approval only shows that the action waits.

## Prepare a batch of test runs

- **Choose the model families.** Test an agent-agnostic skill with at least two. A skill for one agent needs only the
  families that run in it.
- **Choose the models (judgement).** Test first on a mid-range model that the user really uses in each family. A
  mid-range model is one that people use for everyday work. If you do not know which one the user has, ask. Then test
  on a stronger model, to see that the skill does not hold it back: compare its results and tokens with its own
  baseline. If the agreed number does not allow both, test the mid-range models, and report the stronger ones as
  untested.
- Count all runs: every model, version, and baseline, the runs that try a case without the skill, the setup runs below,
  repeats, and each session that grades or compares outputs. Twenty prompts, three runs each, in Claude Code and in
  Codex with one model each, is 120 runs for one version. If the total is more than the user agreed to, use a smaller
  test, or ask before you run more. If they gave no number, propose the first trial or the quick check with its number
  of runs, and start only if they agree.
- Start each run in a fresh session, not in the one that wrote the skill. A session that helped to write the skill knows
  things that the skill does not say. Give the run only the request, in the words of a user, and its files. Leave out
  the expected result, the mistake that you suspect, and what you changed or plan to change in the skill.
- Run one real case first in each setup. If the skill is not written yet, that is only the setup without it. Check that
  the session can do all the reads, writes, and tool calls that the task needs. Where the skill is installed, also check
  that a direct call reaches the intended copy and its files.
- Try your counting method on one run that surely loaded the skill and one where it was not installed. Do this for each
  way of loading that you will score: chosen by the model, and called directly. For a sure sign of loading, use a
  temporary copy of the skill that also tells the agent to print a fixed line. If the line appears, the skill was
  loaded. If it is missing, the agent may still have loaded the skill and ignored that line. Use the real skill for
  scored runs.
- Record the agent and model versions, the effort level, the version of the skill, and any setting that affects skills
  or permissions.
- A fresh interactive session is enough for a small trial. For a script, set `PROMPT` to the task text, start in the
  test project, and close standard input, so that a command cannot wait for input.

## Test whether the skill loads

Take the prompts that you wrote as the cases file says: one group that should load the skill, and one that should not.
In a saved `eval_queries.json`, `should_trigger` shows the group of each prompt. Run each prompt once, with the user's
real settings and other skills in place. If the skill is important or the results are mixed, do a full check with 10
prompts of each kind and three runs per prompt.

## Score whether the skill loaded

Count each run as one of three:

- **Loaded:** the log shows that the intended skill was called or read successfully. If the agent does not log a direct
  call, an output or action that depends on the body counts instead. A load counts even if the run fails later.
- **Not loaded:** the run finished, its log is complete, and it shows no load. This counts only if your counting method
  found a sure load of the same kind. It does not work for a direct call that the agent does not log.
- **Unknown:** anything else, such as a failed load, an incomplete log, an agent that logs no loads, or a copy that you
  cannot identify. If you also test the result, you can still grade such a run.

The bar counts prompts, not runs. A prompt passes when more than half of its planned runs show the right behavior. It
fails when at least half show the wrong behavior. Otherwise it is undecided.

Of the prompts that should load the skill, count those that passed. Of the prompts that should not, count those that
failed, and compare them with the number allowed. If undecided prompts could change whether the skill meets the bar,
repeat the unknown runs once. Stay within the agreed number of runs, and report what stays unknown. If undecided prompts
could still change the outcome, report loading as inconclusive for that family, and do not accept the skill for it yet.

If the agent gives no way to see a load, report loading as unknown there. If the user asked only about loading, stop
at that and start no result tests. Otherwise, set the bar for the result only. A good result does not prove that the
skill loads. So accept the skill there only for what you tested, such as direct calls, and say that automatic loading is
unverified.

The threshold of one half comes from the [page about descriptions][descriptions]. The rules for ties and unknown runs
are judgement. The sample loop on that page counts a failed run as "not loaded". Use the three outcomes above instead.

## Test whether the skill improves the result

1. Take the two or three cases that you kept after you tried them without the skill, as the cases file says. Run each
   with the skill available and without it, or with the old version. Do not name the skill.
   **If the skill runs only on request,** use the direct call followed by the task text. Without the skill, use the same
   task text and leave out the call, because the call would be an unknown command there. To compare two versions, call
   each one directly.
2. For each run where a version of the skill was installed, note whether it loaded, as "Score whether the skill loaded"
   says. A run that did not load the skill says nothing about its text, so do not judge the instructions by it. Still
   count it in the result, because that is what the user will get. If the skill was missed in some runs, repeat those
   cases with a direct call to see whether the instructions work. Report these runs separately.
3. Grade every version with the same checks. In a small test, also show the user the outputs, because checks find only
   what you thought of. If style or usefulness matters, or both versions pass the same checks, read and follow section
   "Compare two outputs".
4. In the logs, note skipped steps, retries, reference files that were missed or read for nothing, time, and tokens.
5. Run each case three times for a full check, or before you decide between close versions.

## Grade and compare the results

- Keep one folder with the log and outputs for each case, version, and run. If a check is about new, changed, or
  unchanged files, also save the list of files from before the run, and the differences after it. For each check, record
  pass or fail with evidence from the log or the files. A sentence in the output that says something was done is no
  evidence.
- Compare each model with its own baseline in the same agent, such as Codex, if the test needs a baseline.
- Report one row for each model, case, and version: how many of the planned runs passed every required check, in how
  many the skill loaded, setup failures and unknown runs, time, and tokens. Do not hide a required check that fails in
  an average. Say when a measurement is missing. Compare tokens only within one agent, and not between Claude Code and
  Codex. Use the same token fields each time. If one run needs far more time or tokens than the others, read its log
  before you use the mean.
- Use a script for anything that a script can check. For the rest, ask the user, or use a fresh session that did not
  produce the work, and have it quote the evidence for each pass or fail. Do not tell the grader which version made an
  output. If only a model judged style or usefulness, call that result provisional.
- If you add or correct a check, grade the earlier outputs of every version again. If a check fails every time, first
  ask whether the check is wrong. A check that passes with and without the skill does not show what the skill is worth,
  but keep it if it is required, because a later change can break it.

## Compare two outputs

This is judgement, based on the blind comparison that [agentskills.io][evaluating] describes. Grade the required checks
first. An output that fails one does not win, however good it looks.

1. Copy the two outputs of a case to folders named `a` and `b`. Change from case to case which version is `a`, and note
   it where the reviewer does not see it.
2. Write down what matters before anyone looks, such as "the decision is in the first paragraph".
3. Ask the user which one is better for that and why, or whether there is no difference. Save the answer with the case.
4. If a fresh session compares them instead, run it twice, with the folders swapped the second time. Name a winner only
   if both runs choose the same output. Otherwise, report no difference. These runs count toward the agreed number.

## Decide whether to accept, fix, or drop the skill

Use the first row that fits. Part 3 is in `SKILL.md`.

| With the skill, compared to the baseline | What to do |
| -- | -- |
| Every tested family meets the bar, at least one gets better results or needs less effort, and none has a real loss | Accept it. If several versions do this, take the simplest. |
| Clearly worse on one family | Do not accept it. Find the cause for that family in Part 3. |
| No difference, and a family missed the skill in most runs that should load it | Do not judge the instructions yet. Look at the direct calls, and fix the loading. |
| No difference, although the skill loaded in every family | If a family is below the bar, continue with Part 3. If not, try one harder real case that a run without the skill does not pass. If you find none, or nothing changes, advise dropping the skill, or keeping the simpler of two versions. |
| Anything else, such as better but below the bar | Continue with Part 3. |

Extra cost within the agreed bar is not a loss. If you tested an agent-agnostic skill with only one family, accept it
only provisionally, and say that a second family is untested.

## When to stop testing and fixing

Stop testing and fixing when any of these applies:

- The table above tells you to accept or drop the skill.
- You tested only loading, and the skill meets the bar.
- Two rounds in a row brought no real improvement (judgement).
- The agreed number of runs is used up, and the user does not agree to more.
- The skill does not cause the remaining failures.

If a model family is still below the bar, tell the user by how much. Offer to narrow the scope, run the skill only on
request, accept the gap, or drop the skill.

## How to use the grading files

The skill has two files to copy for the grades. The example in `grading.json` is about the skill
`write-schema-migration`, so replace its content and keep the field names.

- **`assets/grading.json`** holds the grades of one run. Save one in the folder of each run. `text` repeats the check
  word for word. `check_problems` lists checks that are unclear, cannot be decided, or pass for almost any output, and
  important mistakes that no check covers. If such a mistake is real, add a check for it.
- **`assets/grading-prompt.md`** is the prompt for a fresh session that grades one run. Replace each placeholder, such
  as `<prompt>`, together with its code marks. Use the full path of a folder for `<output_dir>`, and write "none" where
  you have nothing to give. Save the JSON from the reply as `grading.json`. Evidence that starts with "Cannot tell:"
  means that the check is unknown, although `passed` is false. Correct the material or the check, and grade every
  version again. If a required check stays unknown, report the comparison as inconclusive, and do not accept the skill
  yet.

So that the grader cannot see which version it grades, copy the output to a folder with a neutral name, such as `run-a`.
A log shows whether the skill was loaded, so give the grader only the log lines that a check needs.

## After the last run

The last run of a batch may not be the end. Keep the logs and outputs while a run is open, a test is undecided, or a
later step needs them, such as a comparison or a fix. Then clean up, as "Clean up your temporary files and settings" in
`SKILL.md` says, before your last report. A test leaves more behind than the saved copy of the skill:

- test projects and other copies of the project
- every test installation of the skill, and the temporary copy that prints a fixed line
- logs, outputs, and the copies with neutral names for the grader
- test data that the runs created outside the project folder
- temporary settings, such as a skill that you switched off, and copies of the user that you moved away

A later test can use the cases and grades again. So ask the user whether to keep them when you agree on the runs. If you
got no answer, remove them, because the report has the results.

In the last report, name the models and versions, the kind of check, the results for each family, and what is untested.
If a baseline run was also the run by which you chose its case, say that this favors the skill.

Test again after a major new model, an update of the agent that changes how skills load, or a real failure. After a new
model, test the unchanged text first.

## Sources

[Evaluating skill output quality][evaluating] and [Optimizing skill descriptions][descriptions], both from
agentskills.io under CC-BY-4.0. The format of `grading.json` and the rules in the grading prompt are adapted from the
first page. The field `check_problems` is not from that page.

The clean brief, the mistakes that no check covers, and the comparison of two outputs take up ideas from the
`skill-creator` skills of [Anthropic][anthropic-creator] and [OpenAI][openai-creator].

[evaluating]: https://agentskills.io/skill-creation/evaluating-skills
[descriptions]: https://agentskills.io/skill-creation/optimizing-descriptions
[anthropic-creator]: https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/skill-creator
[openai-creator]: https://github.com/openai/codex/tree/rust-v0.180.0/codex-rs/skills/src/assets/samples/skill-creator
