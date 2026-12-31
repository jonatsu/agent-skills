# Patterns for instructions

Use a pattern only where the skill needs it. The commands, files, and names in the examples are made up, so replace
them with real ones. Only the `pandoc` commands are real.

| Pattern | Use it when |
| -- | -- |
| Commands of a complex tool | The skill teaches a tool with many options, and a few jobs come up again and again |
| List of gotchas | The project has facts that go against what an agent would expect |
| Output template | The output needs an exact format. Say whether the agent may adapt it |
| Checklist | Steps depend on each other, or an agent could skip one |
| Separate cases | Different inputs need different steps. Say how to recognize each case, which steps it needs, and where to continue afterwards |
| Check-and-fix loop | A check can find errors that the agent can repair. Run the check, fix what the task caused, and repeat until it passes. Say when to stop and report instead |
| Plan, check, run | A batch change is costly to undo. Write the planned changes to a file, check them against the source data, and only then apply them |
| Search before a change | A step creates, sends, changes, or deletes something because a search or check found nothing |
| Act only once | An action must not happen twice, such as sending, publishing, paying, or deploying |

**Contents:** An example of a complete skill; Commands of a complex tool; List of gotchas; Output template; Checklist;
Separate cases; Check-and-fix loop; Plan, check, run; Search before a change; Act only once; Sources.

## An example of a complete skill

This example is a project-specific skill. Its folder also holds `references/backfills.md`.

```markdown
---
name: write-schema-migration
description: "Creates and validates Postgres schema migrations. Use when adding or changing a migration, including when the user only asks for a new column or index. Not for query tuning."
---

# Write a schema migration

This skill is for the `billing-api` repository. Write the migrations that the requested change needs. They must apply
and roll back cleanly on the test database.

You can write new migrations and use the disposable test database without asking.

Always ask before you change any other database, because it can hold real data.

1. Find the table and the change in the request and the project's files. Ask only if something is still missing.
2. If the change updates existing rows, read `references/backfills.md`.
3. For a new migration, run `make migration name=<name>`, with a `<name>` such as `add_due_date`. Edit the file of an
   existing migration only if it has not run on a shared database, such as production. If it has, put the change into a
   new migration, because an edit would not reach that database. If you cannot tell, ask the user.
4. Write both the upgrade and the rollback.
5. Check that `TEST_DATABASE_URL` points to a disposable database. If it does not, or you cannot tell, skip step 6 and
   report what you need. An approval does not make another database fit for this check.
6. Run `make check-migrations`. Fix the failures that your migration caused, and run it again. Report any other failure.

## Gotchas

- Create indexes on `invoices` with `CREATE INDEX CONCURRENTLY`, because a normal index build blocks writes to this
  large table. Give the index its own migration, and turn off its transaction.

## Done when

`make check-migrations` passes after the last edit. If it could not run or still fails, the work is not done. Then
report why, and what is still open. Your reply names each migration file and the check's result.
```

## Commands of a complex tool

Show one command for each common job, and say what is fixed and what may vary. This pair is from an imagined skill that
turns reports into web pages. The options are from the [pandoc manual][pandoc]. Both commands were tested with pandoc
3.15.

**Bad:** the agent has to work out the options, and may not notice that one is missing.

```markdown
Convert the report to HTML with `pandoc`. Use the right options for a complete page that includes its images.
```

**Good:**

```markdown
Run the command in the folder of the report, because `pandoc` looks for the images there.

- **One HTML file to open in a browser:**
  `pandoc 'report.md' --standalone --embed-resources --output 'report.html'`
- **The same page with a table of contents:**
  `pandoc 'report.md' --standalone --embed-resources --toc --output 'report.html'`

Change only the two file names. Keep `--standalone`, because the result is otherwise only a part of a page. Keep
`--embed-resources`, because it puts the images into the file. Without it, they are missing when someone opens the file
on another computer.
```

The second command shows which part belongs to the job and which part stays the same.

## List of gotchas

In each entry, name the fact and what to do about it.

```markdown
## Gotchas

- Deleted customers stay in the `customers` table with a date in `deleted_at`. Add `WHERE deleted_at IS NULL`, or the
  report counts them.
- The database calls the customer number `customer_id`, and the billing service calls it `account_ref`. The values are
  the same.
- `/status` answers 200 even when the database is down. Use `/ready` to find out whether the service works.
```

## Output template

Say what is fixed and what may vary.

````markdown
Write the release notes in this format. Keep the headings and their order. Leave out a heading that has no entries.
Write the date with the year first, such as `2026-03-28`.

```markdown
# <version>, <release_date>

## Breaking changes

- <what_changed>, <what_the_user_must_do>

## Fixes

- <what_works_now>
```
````

## Checklist

Write each item so that the agent can tell whether it is done.

```markdown
Copy this list into your reply, and check off each step when it is done. Keep the order, because the tag starts the
publication.

- [ ] The tests pass on the commit that will be released.
- [ ] `package.json` and `CHANGELOG.md` have the same version number.
- [ ] The user has approved the version number and the release.
- [ ] The tag is pushed.
- [ ] The published package installs in an empty folder.
```

## Separate cases

```markdown
1. Look at the name of the temperature column in the weather station's file, because it shows the unit:
   - **`temp_c`, for Celsius:** keep the values as they are, and go on with step 2.
   - **`temp_f`, for Fahrenheit:** convert each value to Celsius, round it to one decimal place, and go on with step 2.
   - **Any other name:** add nothing, ask the user for the unit, and stop. The numbers alone do not show it.
2. Add the rows to `measurements.csv`. Check that it has grown by the number of rows in the station's file.
```

## Check-and-fix loop

```markdown
1. Edit the pages in `docs/`.
2. Run `make check-links`.
3. If your edit broke a link, fix it and go back to step 2.
4. Finish when the check passes. If a link was already broken before your edit, or the same error is still there after
   three attempts, report it instead.
```

## Plan, check, run

```markdown
1. Write every planned change to `rename-plan.csv`, with the columns `old_path` and `new_path`. Do not rename anything
   yet.
2. Check the plan against the folder: each `old_path` exists, no `new_path` exists yet, and no path appears twice.
3. If a line is wrong, correct the plan and repeat step 2.
4. Tell the user how many files will change, and ask for approval.
5. After the user has agreed, rename the files as planned. Then check that each `new_path` exists.
```

## Search before a change

"The search found nothing" and "the search did not work" are two cases. Give each one its own next step, because an
agent can otherwise take a failed search for proof. A search that leads to no change needs no such text.

```markdown
Search all tickets, including closed ones, for the number of the failed build.

- **The search shows a ticket for this build:** create none, and name the ticket in your report.
- **The search worked and shows no ticket:** create one.
- **The search failed, or you cannot tell whether it worked:** create none, and report the error.
```

## Act only once

The result of such an action can be unclear, for example after a timeout. Write into the skill what the agent does then:

1. First look up whether the action happened. An empty search does not prove that it did not, because the action can
   still be running.
2. Never repeat the action unless at least one of these applies, because it can otherwise happen twice, such as a second
   payment:
   - A record or status proves that the action did not happen. The skill names this record or status.
   - The service makes sure that a repeat has no second effect.
3. If neither applies, stop and report.

## Sources

[Agent Skills best practices][best-practices] (agentskills.io, CC-BY-4.0), whose examples of gotchas, templates,
checklists, loops, and plans are adapted here, and [Anthropic's best practices][anthropic-best] for the separate cases.

On examples in general, Anthropic's page says that they show the wanted style and level of detail more clearly than a
description alone. [OpenAI's prompting guide][openai-examples] advises to show different kinds of input with the wanted
output. Neither page says that this helps mid-range models most. That is judgement.

[anthropic-best]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
[best-practices]: https://agentskills.io/skill-creation/best-practices
[openai-examples]: https://developers.openai.com/api/docs/guides/prompt-engineering
[pandoc]: https://pandoc.org/MANUAL.html
