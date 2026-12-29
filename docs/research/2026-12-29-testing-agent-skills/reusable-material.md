# Reusable material for eval cases

Read on 2026-12-29. Nothing was downloaded to disk and nothing was run; rows were read through fetch tools. "LICENSE\
read" means I read the file or the dataset card. "Index" means a licence shown by a code search, not read.

No single set fits. The useful path is to take case shapes and wording, then write our own cases. I found no open set\
of realistic coding-agent requests with known good results, and none of documents with judged problems.

## Worth taking

### 1. addyosmani/agent-skills eval cases (MIT)

Use: behaviour cases whose graders look at the step the skill adds, plus pairs of prompts that should load a skill and
should not. Includes time and authority pressure, a local rule that overrides, a change where an existing test is green
but crash safety fails, and a review with new and old defects, a clean control, and a comment that tries to instruct the
reviewer.

First step: adapt the debugging case and the simplify case to our own debugging and code skills, with a longer and less
tidy request, then screen them as in item 1 of [testing-skills.md](testing-skills.md).

Change first: loading prompts are short, tidy, and without typos. Some expectations require the skill's own words.
Fixtures are small. Keep their copyright and licence notice.

### 2. Trace Commons agent traces (CC BY 4.0 compilation)

Use: how people really write to Claude Code, Codex, Cursor, OpenCode, and Pi.

First step: read the 30 rows' `prompt` column, and rewrite five requests in the same style about our own fixtures.

Change first: rewrite, do not copy. The licence covers the compilation; the card says contents may carry their own
licences, and the providers' terms are the donor's responsibility. Traces are scrubbed but "not certified anonymous".
They also hold system and skill listing text that reads like instructions. Strip it.

### 3. Skill-smells labels (MIT)

Use: judged good and bad skills for `skill-review`, and a checklist of 26 problems.

First step: filter `rq3/artifact/rq3_stage_2.csv` to rows marked `original_human_label`.

Change first: trap. Most rows are marked `AI_generated_seed3_calibration`, and the file marks them
`calibration_only_not_independent_validation`. Only the human rows are judgements. The MIT licence covers the authors'
work, not the copies of other people's `SKILL.md` files, so write our own flawed skills from the labels.

### 4. SkillsBench tasks (Apache-2.0)

Use: realistic tasks written by people, each with a project, skills, a reference solution, and a scripted verifier.

First step: list the 87 `task.md` files, and pick two or three software tasks near our skills. Read each task's data
licence before copying any file.

Change first: the tasks are heavy and chosen for hard domain knowledge. Each needs its own container. Remove author names
and email addresses from task headers. A new case must not reuse a skill and its task together if it gives the answer
away.

### 5. Bug Fix Jobs, MouseWurX (CC0 own part, projects keep their licences)

Use: small real projects with a bug report, hidden tests, another right fix, and tempting wrong fixes. The wrong\
fixes are ready-made "plausible but wrong answers" for grader checks.

First step: read `jobs.jsonl`, pick two of the four Python jobs (MIT or Apache-2.0), and read their code and tests.

Change first: the set is days old, from an unknown publisher, and its checks are the publisher's claim. An AI chose the
fixes and wrote the reports, and the card names no model, so output terms are unknown. Reports are far more exact than
real requests. Agents will likely fix many with or without a skill (my prediction), so grade the way of working: root
cause, a regression test, no unrelated change. Run only in a container without network.

## All candidates

| Candidate and version | Licence (how read) | Covers data? | Origin and size | Use and limits |
| -- | -- | -- | -- | -- |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/702dac3bb2282d8c88c003acb15070e21331cd08/evals) `702dac3` | MIT (LICENSE read) | Yes, whole repository | Written for the project; cases per skill | Take 1 |
| [trace-commons/agent-traces](https://huggingface.co/datasets/trace-commons/agent-traces), updated 2026-06-18 | CC BY 4.0 (card) | Compilation only | Donated by users from public repositories; 30 sessions | Take 2 |
| [skill-smells supplement](https://anonymous.4open.science/r/skill-smells/), with arXiv 2607.01456v2 | MIT (LICENSE read) | Authors' work only | 238 real skills; 53 labelled by two authors, no agreement score | Take 3. Detector against labels: precision 0.79, recall 0.78 |
| [benchflow/skillsbench](https://huggingface.co/datasets/benchflow/skillsbench) v1.1, `2773838` | Apache-2.0 (LICENSE and card) | Repository; task data may differ (not checked) | People; 87 tasks | Take 4 |
| [MouseWurX/bug-fix-jobs-machine-gradable](https://huggingface.co/datasets/MouseWurX/bug-fix-jobs-machine-gradable), updated 2026-12-27 | CC0 for reports and scripts; each project's own, mostly MIT and Apache-2.0, 3 jobs EPL-2.0 (card) | Own part only | AI-made from real fixes; 343 jobs, 16 languages; zips 68 MB and 322 MB | Take 5 |
| [withmartian/code-review-benchmark](https://github.com/withmartian/code-review-benchmark) `main` | MIT | Comments, not the diffs | Human-curated; 50 pull requests, 173 expected comments, judge prompts | For `change-review`. Diffs keep upstream licences: Grafana is AGPL-3.0 and Sentry is source-available (GitHub API). Use only permissive repositories. Some entries are noisy or duplicated |
| [review-bench/ReviewBench](https://github.com/review-bench/ReviewBench) `main` | MIT (LICENSE present) | Repository; reviewed code keeps its own | 219 pull requests, 2,591 findings, mostly produced by models | Each finding is marked true or false with a reason, which helps test a grader. Holds reviewers' user names and links. Project says final submissions wait for 1.0 |
| [SWE-Skills-Bench](https://github.com/ControllableModel/SWE-Skills-Bench) | MIT (GitHub API) | Repository | Model-written requirements; 98 skills | Source of skills measured as harmful. Cases not opened |
| [deer-flow trigger set](https://github.com/bytedance/deer-flow/blob/main/skills/public/systematic-literature-review/evals/trigger_eval_set.json) | MIT (LICENSE read) | Yes | Authors; one skill | Loading set shape, with a reason per row |
| [awesome-llm-apps first-reader cases](https://github.com/Shubhamsaboo/awesome-llm-apps/blob/main/agent_skills/evals/first-reader/trigger-cases.json) | Apache-2.0 (LICENSE read) | Yes | Authors; 8 yes, 7 near misses | Good near misses for writing skills. Tidy, no typos |
| [pascalorg/editor trigger evals](https://github.com/pascalorg/editor/tree/main/skills) | MIT (LICENSE read) | Yes | Authors; per skill | Shape only; unrelated subject |
| [khazix-skills](https://github.com/KKKKhazix/khazix-skills), [ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | MIT (index) | Not checked | Authors; Chinese and several languages | ffmpeg-skill also publishes per-prompt results |
| [anthropics/skills](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/skill-creator) `719bc4d` | Apache-2.0 (LICENSE read) | Yes | Anthropic | Schema and examples; no case set |
| [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/tests) `522986d` | MIT (LICENSE read) | Yes | Authors | Pressure scenario ideas; multiple-choice form |
| [SWE-chat](https://huggingface.co/datasets/SALT-NLP/SWE-chat), updated 2026-10-03, and the [open copy](https://huggingface.co/datasets/cfahlgren1/SWE-chat) | ODC-BY (card) | The database, not each content item | Real users of one tool, public repositories; 5,851 sessions | Study how requests look. Do not copy. See below |
| [DevGPT](https://doi.org/10.5281/zenodo.16392320) | CC BY 4.0 (record) | As published | Shared ChatGPT links; 17,913 prompts; 927 MB | Rows not opened. Chat era, consent unclear |

SWE-chat needs care. The original is gated and I did not request access. An open copy exists, which goes around that gate,
so read the gate terms before taking anything from either. Redaction covers only prompts and assistant text, and one
sampled row holds a real user name in a folder path.

## Sample rows

- Trace Commons: "this is what we are going to make, do a PROJECT.MD with several milestones layouted so we can do it\
  one by one [emoji] ..." and "Today, our target is to reach till milestone 3, also note, for the github version of\
  this project the cryptoscam will just be random hashing..."
- SkillsBench `react-performance-debugging/task.md`: "There's an e-commerce website implemented in Next.js that is
  extremely slow and users keep complaining about it..."
- Skill smells: `audit-dependencies,no,no,no,...` and `minimax-xlsx,no,no,no,yes,...,original_human_label`
- Bug Fix Jobs `RB-PY-003`: "Adding relativedelta(yearday=366) to January 1 of a leap year gives December 30 instead of
  December 31 ... Yeardays before the leap day and ordinary month/day/weekday arithmetic should remain unchanged."
- Martian: "Using Python's built-in hash() to build cache keys is non-deterministic across processes..." (low severity)
- ReviewBench: "AppStats and host stats are fetched with a hardcoded limit of 1000..." marked `tp`; and a question about
  a follow-up pull request marked `fp`, "not an actionable code review finding".
- first-reader near miss: "fix the grammar and typos in this document", `should_trigger: false`

## What the licences mean for a public MIT repository

- MIT and CC0: usable. MIT needs its notice.
- Apache-2.0: usable. Keep the notices and say what we changed.
- CC BY 4.0: usable with credit and a note of changes. It covers the data only as far as the publisher had the rights.
- CC BY-SA: share-alike. An adapted case would have to carry that licence. Do not copy.
- CC BY-NC: no commercial use. An MIT repository promises that use. Do not copy.
- Model output: I did not read any provider's terms. Copy only human-written wording, rewritten, until someone has.

## Rejected

| Candidate | Reason |
| -- | -- |
| [alex7604/agent-skill-routing](https://huggingface.co/datasets/alex7604/agent-skill-routing) | CC BY-NC 4.0. Take only the idea: each case lists `must_load`, `must_not_load`, `no_skill_at_all` |
| [obaydata/claude-agent-skills-benchmark](https://huggingface.co/datasets/obaydata/claude-agent-skills-benchmark) | CC BY-NC 4.0; unrelated subjects |
| NoriResearch/ai-agent-skills-sample | Licence "other"; free sample of paid data |
| agentskillspro/skill-eval-cases | CC BY 4.0 subject to each source skill's licence; written by a model from each `SKILL.md`, unreviewed; the rubric repeats the skill, so the run without it cannot pass |
| Zenodo 10.5281/zenodo.23452689 (hands-on-harness) | README says CC BY-SA 4.0, record metadata says CC BY 4.0 |
| knacco/agent-skills-study | Metadata statistics only, no cases |
| voidmatcha/e2e-skills-benchmarks | Run records for one testing skill set |
| Suzhen/SWE-Review-Chat | Real people's review comments and names; the card's Apache-2.0 cannot grant rights over them |
| MouseWurX/bug-fix-lessons-machine-gradable | Training transcripts written by models; mixed licences |
| Sunday272000/plain-language-tech-guides | Card says no open licence is granted |
| bitwarden/server trigger set | AGPL-3.0 and Bitwarden licence. Worth reading for realistic near misses, such as "query production and tell me how many enterprise orgs we have right now" |
| ArcReel trigger set | AGPL-3.0 |
| Model-generated "vibe coding" and instruct sets | Not realistic; provider terms |

## Searched without a result

- Hugging Face dataset search: "skill trigger", "coding agent prompts", "coding agent trajectories", "code review human",
  "tool selection trigger", "code review human annotations judge agreement", "skill smells", "developer prompts claude
  code", "agent skills trigger", "judge agreement", "skill evals", "coding prompts", "readme quality", "documentation
  errors", "bug fix tasks agents". "readme" and "plain language" gave only raw README dumps and one unlicensed set.
- Kaggle, through web search for coding agent sessions, prompts, and agent skills: nothing relevant.
- Web search for human-annotated README or documentation quality data: nothing relevant.
- `openai/skills`, code search for `should_trigger`: nothing.
- A released set that compares a coding or skill grader with human verdicts: only the skill-smells labels.

Found and not opened: Zenodo 10.5281/zenodo.25491829 (GitSkills evidence, CC BY 4.0), 10.5281/zenodo.24026259, the
GitSkills dataset (arXiv 2608.10906), `sx4im/skillcheck`, `boheling/skillbench`, `agent-ecosystem/agent-skill-implementation`,
`TiesPetersen/SkillBenchmark`, `yinita/ps4mas-judge-agreement-oss500x4`, and the trajectory sets
`benchflow/skillsbench-trajectories-apr2026` and `xdotli/skillsbench-trajectories`.
