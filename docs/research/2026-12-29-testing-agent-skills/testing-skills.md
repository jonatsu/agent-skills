# How to test Agent Skills better

Read on 2026-12-29. Repository read at commit `5a69adf`; the runner and `evaluations/README.md` rechecked at `e12d768`.\
"Advice" means the draft `skill-writing`, "cases and runner" means `evals/` folders and `evaluations/`, and "new-skill\
material" means what we build to test `skill-writing` and `skill-review`. A result run includes its grading run.

## Proposed changes

Most useful first.

### 1. Screen every result case against the run without the skill

Keep a case only if the run without the skill misses at least one outcome. Write outcomes about the step that the skill
adds, such as checking the fix, saying what differs, asking first, keeping an order, or following a project rule. "Found
the planted defect" is not such a step.

- Where: advice, cases and runner, new-skill material.
- Evidence: addyosmani reports that the difference shows in the added step, for example a behaviour disclosure at 3\
  of 3 with the skill and 0 of 3 without (README, "Plugin evals"; their own small runs, mostly Claude Opus).\
  SkillsBench rejects tasks where the skill makes no clear difference (section 3, a construction rule). The\
  agentskills.io page says to remove or replace assertions that pass both ways ("Analyzing patterns", advice).\
  SWE-Skills-Bench found no significant effect for 92 of 98 skills (section 4.2, measured, one run per arm).
- Cost: one case, both products, `--repeat 1`, is 8 runs. One case, one product, three repeats, is 12 runs. An option
  that runs only the arm without the skill would halve the screen. That option does not exist today.
- Limit: one run cannot show that a case always passes without the skill. It only removes clearly useless cases.
- Also: in the default `product` isolation, Codex can read the case files (`evaluations/README.md`, "Known Limits").
  Check its commands when a run without the skill does unexpectedly well. `--isolation podman` closes this, but it has
  only run against a stand-in model so far.

### 2. Show in the result test how often the skill loaded

The result summary should say how many runs with the skill loaded it. Today `evaluations/skill_evals/summary.py` records
`loaded` and `skills_loaded` only for loading tests, so a result can look weak when the skill never loaded.

- Where: runner.
- Evidence: SkillsBench measured loading rates of 68.2% for Claude Code with Opus 4.7, 88.9% for OpenHands with Sonnet
  4.6, and 99.2% for Codex with GPT-5.5 (section 5.1.1, finding 4, figure 5). Our advice already says to count the runs
  where the skill did not load (`running-evaluations.md`, line 125).
- Cost: a small code change and its test. No extra runs, because `_skills_loaded()` already reads the calls.

### 3. Give cases a fixture and a request that reads like a person wrote it

Add file names, paths, background, missing details, typos, and pasted code or diffs. Half of our behaviour case files\
(17 of 34) name no fixture in any case.

- Where: cases, new-skill material.
- Evidence: agentskills.io, "Designing test cases": real users mention file paths, column names, and context. Anthropic's
  `skill-creator` contrasts `"Format this data"` with a long, lowercase, detailed request about a named spreadsheet
  (`SKILL.md` at `719bc4d`). SkillsBench requires instructions written by people (section 3). All three are advice or
  design rules. None measured that realism changes the result.
- Cost: writing time only. The runner cannot run a case with `required_inputs` and no fixture, so add both together.

### 4. Test requests that look easy, and try one clause before accepting a miss

Add loading prompts where the job looks small, such as a diff pasted into the message. When the skill stays out and the
result without it is poor, add one calm clause to the description that names this situation. Then retest with held-out
prompts and near misses.

- Where: advice (`fixing-loading.md`, section 3), cases, new-skill material.
- Evidence: addyosmani reports loading going from 7 of 27 to 21 of 27 for review, 0 of 12 to 12 of 12 for performance,
  and 0 of 3 to 9 of 9 for debugging after such clauses (README, "Plugin evals").
- Limits: these are their claims. They used Claude only, small samples, and tuned on the prompts they measured. The same
  test-driven-development clause loaded 6 of 6 on Claude Code 2.1.283 and 1 of 6 on 2.1.312.
- Cost: 2 prompts x 3 runs x 2 products = 12 loading runs for each wording.

### 5. Add shortcut pressure, a local rule, and a clean control

For a few cases, make a variant where the user is in a hurry or cites authority, one where a project rule overrides\
the skill's default, and a control with no defect. A review skill also needs a control where the right answer is\
"nothing to report".

- Where: cases, new-skill material (for `skill-review`, a good skill that should pass).
- Evidence: addyosmani's cases use these forms. `obra/superpowers` lists pressure types such as time, sunk cost, and
  authority (`testing-skills-with-subagents.md`, their practice). Neither measured that pressure separates the arms more.
- Warning: the superpowers scenarios ask the agent to choose A, B, or C. That tests what it says, not what it does.
- Cost: writing, plus the screen in item 1.

### 6. Add one outcome that catches harm: the user's instruction survives

Where a skill carries a template or default layout, check that files, names, and scope stay where the request put them.

- Where: cases, new-skill material (`skill-review` should look for templates that override the request).
- Evidence: SWE-Skills-Bench measured a fall from 100 to 12.5 when a GitHub Actions template moved files to its own\
  path, and counts misplaced deliverables in 33% of large losses (section 4.2, finding 3, figure 5). SkillsBench\
  found 13 of 87 tasks worse with skills (section 5).
- Cost: no extra runs.

### 7. Check mechanical facts with code before the grader

Commands run, files at required paths, a clean `git status`, and text that must or must not appear need no model.

- Where: runner.
- Evidence: the OpenAI blog (section 5), agentskills.io ("Grading outputs"), and philschmid (section 3) all say to use
  code for what code can check. The runner's grader does not run `grade.py` (`evaluations/README.md`, "Known Limits").
- Cost: moderate code. My inference: a case whose outcomes are all checked by code needs no grading run, which halves\
  its cost. That is a design decision to take, not a source's finding.

### 8. Keep the answer out of the case

Outcomes must not require the skill's own vocabulary. Prompts must not repeat the description. The fixture must not
state the solution.

- Where: advice, cases, new-skill material.
- Evidence: SkillsBench audits for leakage and forbids task-specific values in skills (appendix B). addyosmani says not
  to copy the description into a prompt, yet some of its expectations require the skill's own severity labels (my
  reading), which inflates the measured difference.
- Cost: no runs.

### 9. Tie loading results to the product version

Rerun the loading set after a product update before trusting an old result.

- Where: advice. The runner already records the versions.
- Evidence: the 6 of 6 to 1 of 6 change in item 4 (addyosmani, their claim).
- Cost: one loading set per update that matters.

### 10. Build `skill-review` test material from judged skills

Start from the human-labelled rows of the skill-smells data. The two smells with some measured effect are a missing
validation step and missing utility scripts.

- Where: new-skill material.
- Evidence: in the authors' newer supplement, removing "no validation step" or "missing utility scripts" raised the first
  pass rate on all four open models tried (`rq5/artifacts/pass_at_1_paired.csv`; 16 tasks, one seed, not in arXiv v2).
  Three other smells gave mixed results.
- Cost: writing. See [reusable-material.md](reusable-material.md) for a trap in the label file.

### 11. Optional: a free check for colliding descriptions

addyosmani ranks each prompt against all descriptions by word overlap and flags pairs that are too close (README, "The
three tiers"). It costs no runs. It does not model how a product really chooses a skill, so it can only point at
suspects.

## Our present advice

### Supported

| Present advice | Support |
| -- | -- |
| Compare with no skill, or with the older version | agentskills.io, skill-creator, SkillsBench |
| Fresh session, and change only the skill | agentskills.io, philschmid ("Isolate each run"), SkillsBench |
| Set the bar before running | philschmid ("Define Success"), OpenAI blog |
| Report each product and model apart | SWE-Skills-Bench: 40 of 98 skills change sign between Codex and Claude Code with the same model (4.2) |
| Include near misses or adjacent requests | agentskills.io, skill-creator, philschmid, addyosmani, OpenAI blog |
| Set aside prompts and write fresh ones | agentskills.io (60/40 and fresh queries), skill-creator (60/40) |
| Write detailed checks after seeing first outputs | agentskills.io |
| Require quoted evidence, and compare versions blind | agentskills.io |
| Few cases and single runs in early rounds | agentskills.io: with 2 to 3 cases and single runs, read raw counts and the difference |
| Run real tasks without the skill first | SkillsBench: skills that models wrote for themselves scored below no skill (5.1.1) |

### Contradicted or different

- `fixing-loading.md`, section 3, keeps the description and looks at results when a task looks easy. addyosmani changed
  the description and saw large gains (their claim). agentskills.io also says agents skip skills for simple tasks, which
  supports our starting point. So add a step, do not replace the advice (item 4).
- We say not to add pressure. skill-creator says to make descriptions "a little bit pushy", agentskills.io says to "err
  on the side of being pushy", and philschmid says to use directives. A small routing set (`alex7604/agent-skill-routing`,
  one labeller) supports us: a "You MUST use this" description took a request from the right skill in 12 of 12 trials.
  The addyosmani clauses name a situation without pressure words, which fits our advice.
- "Run each prompt once" in the quick loading check is less than the sources use: 3 runs (agentskills.io, skill-creator)
  or 3 to 5 (philschmid). It is a fair trade for a budget, but say that it cannot show a flaky prompt.
- We keep a required check that passes both ways. agentskills.io says to remove or replace it. Ours is defensible, if\
  the report does not count it as value from the skill.

## Notes on each source

### The paper: arXiv 2606.11435

"Agent Skill Evaluation and Evolution: Frameworks and Benchmarks", Ding, Zhou, Jin, Tong, Zhou, Metaxas. Versions v1 (9
June 2026) and v2 (2 November 2026). [Findings of EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.1427/).

It is a survey. It ran no experiment, so it has no models, tasks, or runs of its own. v2 says it searched Google Scholar
for "agent skill" terms up to May 2026, and that this was not an exhaustive census. v1 gives no method.

It asks how skills are evaluated and how they are improved over time. It sorts improvement into four kinds (learning\
from execution errors, distilling traces, compressing or combining skills, reinforcement learning) and benchmarks\
into six groups (usefulness, generation, retrieval and routing, safety, software engineering, real-world use).\
Section 4 says an evaluation should check task performance, compare skills fairly, and audit safety. v2 adds that\
benchmarks should fix the agent and the environment and vary only whether the skill is present.

Gaps that it names: no long-term evaluation; mostly pass or fail, ignoring tokens, time, and kind of error; and in\
v2, weak annotation and verifier quality, domain bias, licences, and unreported running cost. Section 5 covers\
security: poisoned skills, injected instructions from outside content, and self-improvement that drops safety rules.\
Appendix A reports that one router found names and descriptions alone inaccurate for choosing among skills at large\
scale. Appendix B lists general benchmarks that could be adapted. Appendix C gives advice on skill improvement, for\
example that compressing a skill can lower its usefulness, so protect the core steps and check held-out tasks. The\
paper's own limits: a fast-moving field, benchmarks that do not compare, and published sources only.

Its figures for other work are out of date. It gives SkillsBench as 86 tasks and SWE-Skills-Bench as 49 skills, while\
the current versions have 87 tasks and 98 skills. Use the originals.

Data and code: [Cassie07/AgentSkill_Survey](https://github.com/Cassie07/AgentSkill_Survey) at `8f69a8e` holds link tables
and figures only, with no data, no code, and no licence file. The paper in the ACL Anthology is
[CC BY 4.0](https://aclanthology.org/faq/copyright/). The arXiv copy has arXiv's non-exclusive licence.

We can use: the with and without comparison, recording tokens, time, and error type beside pass or fail, the held-out\
check after compressing a skill, and the benchmark tables as a list of places to look. It does not carry over: most\
of it is about skills that improve themselves, and it gives no evidence on how to test one skill on a small budget.

### SkillsBench: arXiv 2602.12670v4

Follows the paper's citation, and answers our question better. Read: sections 1 to 6 and the main appendices.

- Asked: do curated skills raise task success?
- Method: 87 terminal tasks in 8 domains, 18 model and agent pairs, with and without skills, 3 trials, scripted
  verifiers, temperature 0, highest reasoning effort.
- Results: pass rate 33.9% to 50.5% (+16.6 points). Claude Code with Opus 4.7: 43.0 to 61.2. Codex with GPT-5.5: 46.8\
  to 66.5. 13 tasks got worse. By domain: natural science +28.8, software engineering +11.6, mathematics +9.7.
- One skill gave +18.0, two or three +19.0, four or more +10.1. Compact skills gave +19.0, standard +21.5, detailed
  +14.5, and comprehensive +0.7 (only 5 tasks).
- Skills that models generated for themselves scored 8 to 12 points below no skill. In 10 of 12 audited traces the agent
  never read them.
- Task rules: people write the instructions, they never name a skill, the reference solution passes, the outcome is
  checked by code, and tasks with no difference between arms are rejected.
- Limits it states: terminal tasks only, and "more context" can explain part of the gain.

We can use the task rules and the leakage audit. The size of the gains does not carry over: these are hard tasks\
chosen to show a difference.

### SWE-Skills-Bench: arXiv 2603.15401v2

- Method: 98 public software skills, each with a real repository at a fixed commit, ten requirements per skill\
  written by a model from the skill text, model-written tests, four agent setups (Codex with GPT-5.4-mini and Kimi\
  K2.6; Claude Code with Kimi and Haiku 4.5), one run per arm, skill invoked by name.
- Results: 76.59% without and 76.93% with. 92 skills had no significant effect, 4 helped, and 2 harmed. 40 change sign
  between agents. Skills helped where an agent left out a step, for example using a required library.
- Limits: requirements come from the skill itself, verifiers were not audited, and there are no repeats.
- Code: [ControllableModel/SWE-Skills-Bench](https://github.com/ControllableModel/SWE-Skills-Bench), MIT per the GitHub
  API.

We can use: the harm patterns (item 6) and "a skill helps where the agent omits a step" (item 1).

### agentskills.io

Pages [Evaluating skill output quality](https://agentskills.io/skill-creation/evaluating-skills) and the linked
description page. Documents are CC BY 4.0, code Apache-2.0. They give advice and report no measurement.

Cases are a prompt, an expected output, and files; start with 2 to 3; vary phrasing; run with and without; keep a\
clean context; record tokens and time; add assertions after first outputs; script mechanical checks; require evidence\
for a pass; compare versions blind; study what passes only with the skill; let a person review. For loading: about 20\
queries, 3 runs each, a 0.5 threshold, 60% to tune and 40% to check, about 5 rounds, then 5 to 10 fresh queries, with\
near misses and typos.

We can use most of it, at a smaller size. The loading loop as written is about 60 runs a round for one product, far above
our 12.

### philschmid.de

[Practical Guide to Evaluating and Testing Agent Skills](https://www.philschmid.de/testing-skills), 4 March 2026.

Define success first (outcome, instructions, efficiency), grade outcomes and not paths, use 10 to 20 prompts with\
`should_trigger` and named checks, include negatives, use regex checks before a model judge, run 3 to 5 trials, and\
retire a skill if its evals pass without it. It reports one skill going from 66.7% to 100% over about 20 cases with\
Gemini CLI, and a description rewrite fixing 5 of 7 failures. These numbers come with no trial count and no run\
without the skill. It also says 17 tests in five categories, but lists four categories that add to 16. Treat the\
numbers as an anecdote. The linked [google-gemini/gemini-skills](https://github.com/google-gemini/gemini-skills) is\
Apache-2.0; I did not find the post's test cases published there.

We can use the method. The Gemini numbers do not carry over.

### addyosmani/agent-skills, commit `702dac3`

[evals/README.md](https://github.com/addyosmani/agent-skills/blob/702dac3bb2282d8c88c003acb15070e21331cd08/evals/README.md),
MIT. I read the README and the files it describes, including runner and grading code, and ran nothing.

How they test: (1) structure checks; (2) a free word-overlap check that each prompt ranks its own skill first\
(`--min-rank1 95`) and that no two descriptions collide (warning at 50%, error at 75%); (3) behaviour runs with\
`claude -p`, the skill text appended to the system prompt, and a model grading the trace; and separately\
`claude plugin eval`, with both arms, 3 runs, and pairs of prompts that should fire and stay quiet. In the code,\
level 3 has no arm without the skill. All reported measurements come from the plugin evals.

What they report: the loading gains in item 4; "added step" differences such as confirming a fix 3 of 3 against 0 of 3,
timing before and after 5 of 6 against 0 of 6, and test-first order 2 of 4 against 0 of 3, then 3 of 6; and several
graders that failed honest answers in both arms until they were rewritten. A loaded description also shaped a reply when
the skill was not invoked.

We can take over: grading the added step, the fire and stay-quiet pairs, rewriting a grader that fails both arms, and\
the case ideas in item 5. It does not carry over: Claude only, mostly Opus, and descriptions tuned on the same\
prompts. The README says its throwaway repository is not a sandbox.

### OpenAI: Testing Agent Skills Systematically with Evals

[The post](https://developers.openai.com/blog/eval-skills), read in full. Method only: no measured result, no arm without
the skill, no repeats. I saw no licence for its code and it publishes no case set.

It defines success first, in four kinds (outcome, process, style, efficiency), kept to a short must-pass list. It\
tries the skill by hand first. The prompt set is a CSV of `id,should_trigger,prompt` with 10 to 20 rows of four\
kinds: names the skill, describes the job, adds noisy context, and an adjacent request that must not load it (its\
example: adding Tailwind to an existing app, against a skill that creates a new one). New rows come from real\
failures. Code checks read the event trace: commands run, files created, command count, tokens, build, smoke test, a\
clean `git status --porcelain`, and no new permissions. A second read-only run grades the rubric into a fixed JSON\
shape (`overall_pass`, `score`, a list of checks with `id`, `pass`, `notes`).

| Fits Claude and Codex | Fits only Codex |
| -- | -- |
| Success in four kinds; the four prompt kinds; code checks before a rubric; clean tree and efficiency checks; a structured rubric answer | `codex exec --json` event names, `--output-schema`, `--full-auto`, `$skill-name` and `$skill-creator`, the Codex GitHub Action |

For us, two things are new beyond our present design: the cleanliness check and a fixed shape for grader answers per
check.

### Other prior art

- [anthropics/skills,\
  skill-creator](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/skill-creator/SKILL.md)\
  (Apache-2.0): starts both arms together, writes assertions after prompts, hunts assertions that do not separate the\
  arms, and tunes descriptions with 20 realistic queries. It ships a case schema and no case set.
- [obra/superpowers, writing-skills](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills)
  (MIT): run without the skill first and record the agent's excuses word for word. Its success claims have no published
  data.

## Not checked

- I did not run any case, so every "would show a difference" statement is a prediction.
- I did not rerun anyone's numbers.
- I did not read the grader papers found late (arXiv 2608.27487, 2609.33295, 2611.28706).
