# Skill prose, before and after

The rules are in section "How to write the skill prose" in `SKILL.md`. This file shows each one under its short name.
The "before" sentences have mistakes that are common in drafts. The projects, files, and numbers are made up. Copy the
kind of repair, not the subject.

**Contents:** Plain, exact words; Imperative; One main instruction; Condition first; Visible condition; List of
conditions; Say what to do; Reason; Own paragraph; Heading; No pressure; A longer passage.

## Plain, exact words

**A figure of speech:**

- Before: "If the nightly backup is flaky, go easy on the retries."
- After: "If the nightly backup fails, start it again at most twice."
- What was wrong: the agent had to guess what "flaky" and "go easy" mean, and how many retries are too many.

**Several terms for one thing:**

- Before: "Check the backup before you upload the archive. Keep the last seven snapshots."
- After: "Check the backup before you upload it. Keep the last seven backups."
- What was wrong: "backup", "archive", and "snapshot" look like three different things.

**A general word that can mean several things:**

- Before: "Check the version on the page. If it differs from the text, follow the page."
- After: "Check the version in the official documentation of the database. If it differs from the version in
  `release-notes.md`, follow the documentation."
- What was wrong: nothing said which page and which text were meant.

**An incomplete sentence:**

- Before: "Logs: only on failure, last 50 lines."
- After: "If a test fails, copy the last 50 lines of its log into the report."
- What was wrong: without a verb, it was open whether to read, save, or report the lines.

**"Also" in place of "including":**

- Before: "Check the links before you publish, also in the appendix."
- After: "Before you publish, check all links, including those in the appendix."
- What was wrong: the added part could be read as a second check, or as a second place to publish.

**An unclear "it":**

- Before: "If the release needs a new package, it must name its version in the notes."
- After: "If the release needs a new package, write the version of the package into the release notes."
- What was wrong: "it" and "its" could mean the release or the package.

## Imperative

- Before: "The new backup should be tested before the old one is deleted."
- After: "Test the new backup. If the test passes, ask the user whether to delete the old one."
- What was wrong: the sentence did not say who does the test, and "should" sounded like advice. It also did not say that
  the test must pass and that the user decides about the deletion.

A fact stays a statement:

- Before: "Remember that the tests need a database."
- After: "The tests need a database."
- What was wrong: the order to remember something hid a plain fact.

## One main instruction

- Before: "Run the slow tests on both databases if the test server is free, and write down which ones fail, except after
  a change to the documentation."
- After: "After a change that touches only the documentation, skip the slow tests. After any other change, run them on
  both databases if the test server is free. Write down which ones fail."
- What was wrong: a side condition cut the action in two, and the exception at the end was easy to miss.

## Condition first

**The condition decides whether to act:**

- Before: "Tell the user which step failed and ask whether to restore the last backup, if the upgrade does not finish."
- After: "If the upgrade does not finish, tell the user which step failed, and ask whether to restore the last backup."
- What was wrong: the agent read the action before it learned that the action is only for a failure.

**The condition limits the action:**

- Before: "If the user agrees, delete the old backups."
- After: "Delete the old backups only if the user agrees."
- What was wrong: the sentence did not say that nothing may be deleted without the agreement.

## Visible condition

- Before: "Split the report if it gets too long."
- After: "If the report has more than 20 pages, make one file for each chapter."
- What was wrong: each agent draws the line for "too long" somewhere else.

## List of conditions

Before:

```markdown
Stop the release when a test fails, the changelog has no entry for the version, the tag already exists, and the user has
not approved the version number.
```

After:

```markdown
Stop the release when any of these applies:

- A test fails.
- The changelog has no entry for the version.
- The tag already exists.
- The user has not approved the version number.
```

What was wrong: "and" could mean that all four are needed, although one is enough.

## Say what to do

- Before: "Do not write a vague summary, and do not copy the log."
- After: "Start the summary with the number of failed tests, and name each one. Do not copy the log."
- What was wrong: two bans did not say what a good summary contains. The second ban stays, because that mistake is
  likely.

## Reason

- Before: "Upload the checksum file last."
- After: "Upload the checksum file last, because the download page shows the release as soon as that file is there."
- What was wrong: the order looked like a matter of taste, so an agent could change it.

## Own paragraph

Before:

```markdown
1. Write the email about the outage.
   - Take the start and the end of the outage from `outage-report.md`.
   - Name the credit for each customer. The amounts are in `credits.csv`.
   - When the email is finished, compare its amounts with `credits.csv`. Always ask the user right before you send the
     email, because a sent email cannot be taken back.
2. Send the email to the addresses in `customers.csv`.
```

After:

```markdown
Always ask the user right before you send the email, because a sent email cannot be taken back.

1. Write the email about the outage.
   - Take the start and the end of the outage from `outage-report.md`.
   - Name the credit for each customer. The amounts are in `credits.csv`.
   - When the email is finished, compare its amounts with `credits.csv`.
2. Send the email to the addresses in `customers.csv`.
```

What was wrong: the rule stood at the end of a sub-point about something else, so an agent could miss it and send the
email without asking. The other points stay in the step, because a mistake in them can still be corrected before the
email is sent. A skill that only drafts a text for the user usually needs no such paragraph.

## Heading

A heading says what its section does, and to what. The content of the section decides the form:

| The section holds | Form | Example |
| -- | -- | -- |
| A whole task that a reader looks up, or what to do in one situation | "How to", a verb, and its object | "How to move the database to a new server" |
| One step of a larger task | A plain verb and its object | "Check the backup" |
| Things to know or to look up, such as facts, questions, or examples | A name, or a clause with a word such as "what", "when", or "where" | "Error codes of the backup tool", "When to keep a backup" |
| One entry in a list of patterns, rules, or mistakes | The name of the entry | "Checklist" |

**Test for a good heading:** read it in the list of all headings, without the text of its section. It is good if both
answers are yes:

- Can you tell what the section does, and to what?
- Is the heading true for everything in the section?

A heading that passes is good in any form. Do not change it, or report it in a review, only because the table suggests
another form. If a heading needs more than about nine words, move a part of it into the text.

**A situation without an action:**

- Before: the heading "A failed upgrade", above the steps that restore the last backup.
- After: the heading "How to recover from a failed upgrade", above the same steps.
- What was wrong: the heading named the situation, but not what the section does about it.

**A step with an unclear "it":**

- Before: the heading "Check it", after the section "Make the backup".
- After: the heading "Check the backup".
- What was wrong: a reader who sees only this heading cannot tell what to check. The plain verb was right, because the
  section is one step of the upgrade.

**A name that says too little:**

- Before: the heading "Questions", above a list of questions for the user.
- After: the heading "Questions to ask before the upgrade", above the same list.
- What was wrong: the questions could be about anything. A name is enough here, because the section is a list.

**A heading that is stricter than its text:**

- Before: the heading "Never delete a backup", above the text "After 30 days, ask the user whether to delete a daily
  backup."
- After: the heading "How long to keep backups", above the same text.
- What was wrong: the heading was stricter than its text, so an agent could follow it and keep everything.

## No pressure

**Emphasis without content:**

- Before: "IMPORTANT: ALWAYS double-check the report, NO EXCEPTIONS!"
- After: "After your last edit, compare the totals in the report with `totals.csv`."
- What was wrong: the capitals did not say what to check, when, or against what.

**"Never" without an exact action:**

- Before: "Never be careless with the production database."
- After: "Never run the tests against the production database, because they empty its tables. Use the test database."
- What was wrong: "careless" names no action, so the agent could not tell what is forbidden.

## A longer passage

Before:

```markdown
## Always make a backup!

IMPORTANT: A backup must ALWAYS be made before the upgrade, also for small ones, and if it is big, the archive should
be compressed where appropriate and put on the server, but not the logs. Don't be sloppy with checking the snapshot. The
upgrade can be started when it is finished, there is enough space, nobody is using the app, and if something goes wrong
the copy is put back and the user is told about it.
```

After:

```markdown
## Backup before an upgrade

Before every upgrade, including a small one, make a backup of the database. Leave out the logs. If the backup is larger
than 1 GB, compress it. Copy the backup to the backup server.

Check the backup before you go on, because a damaged one shows no error until you need it. Restore it into the empty
test database, and compare the number of rows in each table.

Start the upgrade when all of these are true:

- The row counts are the same.
- The app server has at least 10 GB of free space.
- No user is signed in to the app.

If the upgrade fails, tell the user which step failed, and ask whether to restore the backup. Restoring overwrites the
database.
```

What was wrong:

- **Plain, exact words:** "backup", "archive", "snapshot", and "copy" were one thing. "It" could mean the upgrade or the
  backup. "Also" stood for "including".
- **Imperative:** "must be made", "should be compressed", and "is put back" did not say who acts.
- **One main instruction:** the first sentence had three actions, two conditions, and an exception.
- **Condition first and List of conditions:** the case of a failure hung at the end of the conditions for the start, and
  nothing said that all of them are needed.
- **Visible condition:** "big", "where appropriate", and "enough space" had no limit.
- **Say what to do:** "don't be sloppy" named no check.
- **Reason:** nothing said why the check matters.
- **A missing question:** the copy was put back without asking the user, although that overwrites the database.
- **Heading and No pressure:** the heading stated a strong rule, and the capitals added nothing to it.

The limits of 1 GB and 10 GB stand for facts that only the project knows. In a real skill, take such values from the
user or the project's files. Do not make them up to replace a vague word.
