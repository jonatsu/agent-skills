# How to review a migration

A migration changes real data, often in a way that cannot be undone. That it matches the models is not enough: a tool
can turn a renamed column into a dropped and a new one, which fits the models and loses the data. So a migration often
needs an edit by hand. Report such an edit only if it is wrong.

Read each step, and check:

- **Existing rows.** What happens to the values in a column or table that is dropped, renamed, or gets another type?
  Does a new column that must not be empty, or a new unique rule, work with the rows that are there?
- **The result.** Does the schema at the end fit what the code and the models expect?
- **The time of the release.** Does the old code still work after the migration, if both run at the same time for a
  while?
- **Large tables.** Does a step block a table that is in use for a long time?
- **The way back.** Is there a rollback where the project asks for one, and does it restore what it can?
- **Migrations that already ran.** If the change edits an existing migration, the edit does not reach a database where
  it already ran. Such a change belongs in a new migration.

Lost data is a Must fix. An example of a finding, with an invented project:

```markdown
**F1. Must fix, confidence High:** `migrations/0042_customer_phone.sql:3`

- **Problem:** The migration drops `customers.phone` and adds an empty `customers.phone_number`. Every stored phone number
  is lost.
- **Evidence:** lines 3 and 4. No step copies the values. The task asks for a new name for the column, not for new data.
- **Fix:** Rename the column instead: `ALTER TABLE customers RENAME COLUMN phone TO phone_number;`
```
