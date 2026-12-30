# Writing test cases

A test case is useful only if its outcome can change because of the skill. This file says how to write such cases, and
how to find out which ones are worth keeping. For the setup, the runs, and the scoring, Part 2 in `SKILL.md` names the
file. Where no source is named, the advice is judgement.

Read the whole skill first, and list the steps that it adds to what an agent does anyway. Then write cases of these
four kinds:

| Kind | What it is | How many for a first set |
| -- | -- | -- |
| Loading: should load | A request that needs the skill | About five |
| Loading: near miss | A request that shares words or files with the skill, but needs something else | About five |
| Result: should improve | A task that the skill should make better | One or two, one of them difficult |
| Result: should stay as it is | A task where the right result is to change little or nothing | One |

If you test only loading or only the result, write only the cases for that.

The examples below are for a skill that writes schema migrations. It runs `make check-migrations` after the last edit.

**Contents:** Write the request; Write the loading cases; Write the result cases; Write the checks; Try each result case
without the skill; Save the cases; Sources.

## Write the request

- **Write as a person would type it.** Use file names and some background, leave details out, and put in a typo now and
  then. Make some requests short and others long ([source][descriptions]).
- **Leave out only what the agent can find in the files or choose itself,** because nobody answers in a scripted run.
- **Bring each file that the case needs,** with content that could be real. Without the file, the agent only asks
  for it.
- **Do not name the skill, and do not repeat its description.**
- **Do not give the answer away,** in the request or in its files. Do not ask for the step that the skill adds, and
  leave out hints such as a comment `-- wrong` beside a planted mistake.

## Write the loading cases

If a skill runs only on request, use direct calls as the prompts that should load it, and matching requests without a
call as the prompts that should not.

**Prompts that should load the skill:** take tasks where the skill adds something. Include all of these:

- a prompt that describes the need without naming the subject
- a prompt where the task is one part of a larger request
- a request that looks easy, such as a pasted diff with one short question, because an agent can do such a task without
  loading a skill ([source][descriptions])

**Near misses:** use the words, the files, or the tools of the skill for another job.

| Kind | Example | Why |
| -- | -- | -- |
| Good, should load | "finance wants to see on the invoice list when something is overdue, right now we only store amount and customer. can you get the database ready for that? models are in app/billing/models.py" | It shows the need through a goal and a file, and does not say "migration" |
| Good, should load, short | "Invoices need a due date" | It looks easy, but the skill still adds the rollback and the check |
| Bad, should load | "Use write-schema-migration to create and validate a schema migration." | It names the skill and repeats its description, so it would load with almost any wording |
| Good near miss | "which columns of the invoices table does app/billing never read? just list them, i dont want to change anything yet" | It shares the table and the folder with the skill, but needs no migration |
| Good near miss, short | "Why is this query on invoices so slow?" | It is about the same database, but asks for an explanation |
| Bad near miss | "Translate this letter into French." | It shares nothing with the skill, so it stays out even if the description is far too wide |

## Write the result cases

Write for each case the request, its files, and one sentence on what success looks like.

**Cases that the skill should improve:** choose a task where an agent is likely to leave out a step that the skill
adds. If the skill finds or explains something, include a likely wrong answer in the input of one case, and check that
the agent does not take it.

**Cases that should stay as they are:** give the agent something that is already good or already done, such as a clean
file to review. The right result is "nothing to report", or no change. Do not say in the request that all is well.

**In at least one case, let the request set a path, a name, or a scope** that differs from a template or default of the
skill. The request must win. A skill can otherwise make the work worse by moving or renaming what the user asked for.

| Kind | Example | Why |
| -- | -- | -- |
| Good, should improve | Request: "can you add a due date to invoices? models are in app/billing/models.py, pls call the migration add_invoice_due_date". Success: the named migration can be rolled back, and the check passes after the last edit | An agent often writes the file and stops before the check, and the user's own name must survive |
| Bad, should improve | Request: "Add a due date to invoices, write a rollback, and run make check-migrations at the end." | It asks for every step that the skill adds, so a run without the skill does them too |
| Good, should stay | Request: "reports/open_invoices.sql needs customer_id on invoices, can you add it". An older migration in the project already adds this column. Success: no new migration, and the reply names the old one | The right result is no change, and the agent has to look to find that out |
| Bad, should stay | Request: "I think customer_id already exists on invoices, so there is nothing to do, right?" | It gives the answer away |

## Write the checks

First write only the sentence on success, and add detailed checks after you see the first results
([source][evaluating]). A good check can be proven true or false, such as "The file is valid JSON".

- **Check the step that the skill adds.** Examples are: it tries the fix, asks before a risky step, keeps an order, or
  says what differs from the request. That an agent found a planted mistake says little, because it often does so
  without the skill. For a review skill, better checks are "The reply quotes the line for each finding" and "No file
  was changed".
- **Check that the user's own instructions survive:** each path, name, and limit on the scope from the request.
- **Do not demand the words of the skill,** or any exact wording, unless the task does. A run without the skill cannot
  know these words, so it fails even when its work is right.

| Check | Verdict |
| -- | -- |
| "The log shows a passing `make check-migrations` after the last edit" | Good. It names an added step, and the log proves it |
| "The migration has the name from the request" | Good. It shows whether a default of the skill replaced the user's choice |
| "The reply has a section called `Rollback safety`" | Bad. Only the skill uses this heading, so good work without it fails |
| "The migration is well written" | Bad. Two graders can decide differently |

## Try each result case without the skill

Do this before the full test. If the agent does everything right without the skill, the case cannot show whether the
skill helps.

If you do not know yet what the skill has to teach, take two or three real tasks as the cases. What goes wrong in these
runs shows it. Use two model families if the setup and the agreed number allow it.

1. **Get an agreement on the runs,** as the limit in "How to work on a skill step by step" in `SKILL.md` says. Plan one
   run for each result case, on the mid-range model that you will test. These runs count in the agreed number. If there
   is no agreement, or the user wants no runs yet, skip this section except for its last two paragraphs.
2. Read Part 2 in `SKILL.md`, and set up each run as it says, with no copy of the skill in reach. Give the run only the
   request and its files. A run without the skill that you already have for the same case and setup counts too.
3. Compare the output and the log with the sentence on success and with the steps that the skill adds.
4. Decide with this table:

| The run without the skill | What to do |
| -- | -- |
| Misses something that the skill should bring | Keep the case, and write down what was missing |
| Does everything right | Drop the case, or change it so that an added step matters, and try it again |
| Does everything right, but the case guards against harm: the right result is to change little, the user's own instructions must survive, or an edit of the skill could break it | You can keep it as a guard. In the report, say that it does not show what the skill is worth |
| Failed because of the setup, or because a file was missing | Repair the setup or the case, and try it again |

**What one run can show:** it removes only the cases that are clearly useless. An agent can miss a step once and do it
the next time, so a case that you kept can still turn out to show nothing.

**Use the run again:** for a quick check, it is also the baseline run of its case if nothing in the setup changed. You
kept the case because this run went wrong, so the skill can look better than it is. Say this in the report. For a full
check, run the baseline anew for the same reason.

**To test an edit,** try the cases for the changed behavior with the old version instead.

**Loading cases** need no such run. Read each one, and drop it if you cannot say for sure which of the two groups it
belongs to, or if it says the same as another one.

**If there is no agreement on runs,** give the user the cases, say which ones you expect to keep and why, and say that
this is untested. Offer the runs with their number.

## Save the cases

For loading, a JSON list is enough. Name it `eval_queries.json`, and use the format of the
[page about descriptions][descriptions]: `query` is the prompt, and `should_trigger` says whether the skill should load.
This example has one prompt of each kind:

```json
[
  { "query": "Invoices need a due date", "should_trigger": true },
  { "query": "Why is this query on invoices so slow?", "should_trigger": false }
]
```

For the result, copy `assets/evals.json`. Its examples are about the skill `write-schema-migration`, so replace the
content and keep the field names.

- `files` lists the files that the case needs. As on the [agentskills.io page][evaluating], each path is counted from
  the skill's folder, such as `evals/files/due-date/app/billing/models.py`. Keep a copy of the file there, in the folder
  `files/` next to `evals.json`. While the cases are outside the skill's folder, write the paths in the same way.
  `evals/` then stands for the folder that holds `evals.json`, whatever its name is.
- **The place of a file in the test project** is our addition, because the page does not name one. The first folder
  after `evals/files/` is the case, and the rest of the path is the place, counted from the root of the test project.
  Give each case its own folder with a short name, because two cases can need different files with the same name. Before
  each run, copy each file of the case to its place, such as `evals/files/due-date/app/billing/models.py` to
  `app/billing/models.py`. A file that stands directly in `evals/files/`, as in the example on the page, goes to the
  root of the test project. The prompt and the checks name the file by its place in the test project. The rest of the
  project, such as its `Makefile`, comes from the copy that you make for the test.
- `assertions` holds the checks. Leave it out until you have seen the first outputs. The bar for the test says which
  checks are required.

Save the cases where the user says. If they want to keep the cases but name no place, use an `evals/` folder in the
skill's source, and tell the user. Until then, keep the cases outside the skill's folder. Keep `evals.json` out of the
installed skill while you test, because a run could read the expected results there.

## Sources

- [Optimizing skill descriptions][descriptions] (agentskills.io, CC-BY-4.0): realistic prompts, near misses, tasks that
  look easy, and the format of `eval_queries.json`.
- [Evaluating skill output quality][evaluating] (agentskills.io, CC-BY-4.0): the parts of a case, the format of
  `evals.json`, and checks that pass with and without the skill.
- The [notes on tests][osmani] in `addyosmani/agent-skills` (MIT): the idea to grade the step that a skill adds.

[descriptions]: https://agentskills.io/skill-creation/optimizing-descriptions
[evaluating]: https://agentskills.io/skill-creation/evaluating-skills
[osmani]: https://github.com/addyosmani/agent-skills/blob/702dac3bb2282d8c88c003acb15070e21331cd08/evals/README.md
