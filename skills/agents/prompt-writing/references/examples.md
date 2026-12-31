# Complete examples

All subjects, files, and numbers are made up. Copy the kind of content, not the wording or the subject. Use the headings
only if the prompt is long enough to need them.

**Contents:** Find a cause (delegation prompt); Check a change (delegation prompt); Make a change (own prompt, improved
before sending); Research (a user's draft, improved).

## Find a cause

```markdown
# Your task

Find out why the upload on our club's website fails for `photos/team.jpg`. Another person makes the repair, so stop at
the cause and change no code.

# What you need to know

- `team.jpg` failed three times on December 3 with "Upload failed". `photos/logo.jpg` worked each time, with the same
  account and browser.
- `team.jpg` has 6.2 MB, and the upload allows 10 MB. That limit is decided.
- I suspect the new resizing step, because it came the day before the first failure. I have not checked it.
- The code is in `upload/`, and the log is `logs/upload.log`. If the log does not open, use the copy
  `materials/upload-log.txt`.

Never upload a photo to the live website, because all members see it at once. Use the local copy that `make site`
starts.

# Steps

1. List the differences between the two photos, such as size, format, color, and turned or upright.
2. Follow both photos through the code and the log. Find the first place where they are treated differently.
3. Test your explanation: make a copy of `logo.jpg` in `work/`, and change only the property that your explanation
   names. Write down what you expect, and then upload it to the local copy of the site. If you cannot start that copy,
   skip this step and say so.
4. Look for something that speaks against your explanation, such as a photo in the log that has this property and
   worked.

You may read everything in this folder, run `make site`, and make files in `work/` and `output/`.

# Result

Write `output/upload-cause.md`:

- the cause, with the line of the code or the log that shows it
- the test, with what you expected and what happened
- what speaks against it, and what you did not check

If the evidence runs out or fits two explanations, do not pick one. Give the narrowest conclusion that it supports, what
speaks for and against each explanation, and the one record or test that would decide.

Reply in at most 80 words. Start with each place where this prompt has two meanings and your choice changes the result.
Then give the cause, and say how sure you are that it stops `team.jpg`. If that does not fit, go over the limit rather
than leave out a place with two meanings.
```

## Check a change

```markdown
# Your task

`guide-new.md` is a shorter version of `guide-old.md`, the guide for new volunteers at our food bank. Find each rule
that got lost or changed its meaning, so that a volunteer would now do something wrong. Change neither file. Another
person makes the repairs, so describe the problem and propose no wording.

# What you need to know

- The new guide has 1,900 words and may have 2,000.
- The opening hours were compared with the plan for January. Nobody has compared the rules on cooling and allergies.
- These things are decided. Report them only if you can show that they make a volunteer do something wrong: the history
  of the food bank is gone, and all phone numbers are on the last page.

Always report a lost or weaker rule on food safety, even if it is rarely needed, because one mistake can make a visitor
ill.

# Steps

1. Go through the old guide from the first line to the last. For each rule, condition, and exception, find the place in
   the new guide that says the same.
2. Follow these cases through the new guide: frozen fish arrives just before closing time, and a visitor asks whether
   the bread on the table contains nuts. Then follow an ordinary one: a volunteer sorts cans on the first day. Add two
   of your own.
3. Look for places in the new guide that no longer agree with each other, such as a second list of allergens that lacks
   one.

You may read the two guides with any tool, and write your report file. Change nothing else. If you have no tool for
comparing files, compare by reading, and say so.

# Result

Write `output/lost-rules.md`, with the most harmful finding first. Number the findings. For each one, give:

- the old and the new text, as quotes
- what a volunteer would do wrong
- `ordinary` (several of a hundred shifts would meet it) or `rare`
- how sure you are that the meaning changed, and how sure you are that a volunteer would go wrong

Then list decisions that do harm, if there are any, with the evidence. End with what you did not check.

Reply in at most 100 words. Start with each place where this prompt has two meanings and your choice changes the result.
Then say whether the guide is ready, ready after repairs, or not ready, and which findings must be repaired first. If
that does not fit, name the findings by number only.
```

## Make a change

The first draft, written by an agent for its subagent:

```markdown
Rename the "Gold" plan to "Plus" everywhere, as discussed. Be careful and don't break anything.
```

The receiver cannot know what was discussed, what "everywhere" covers, or what must keep the old name. The improved
prompt:

```markdown
Rename our membership plan "Gold" to "Plus" in all text that members read. The new name starts on January 1.

The text is in `site/` and `emails/`. Search both for "Gold" in any capitalization. Keep the old name in
`site/history.md` and in old invoices, because they record what members bought. The database value `gold` stays. It is
not text that members read.

Change only files in `site/` and `emails/`. Do not send an email or publish the site.

After your edits, run `make check-links`. Fix the links that your change broke, and run it again. Report every other
failure, and say so if the check cannot run. If a place could mean the metal or the color, leave it and list it.

Reply with one line for each place that you found: changed, left as it was and why, or failed. Then give the result of
the check.
```

## Research

The user's draft. They asked for a better prompt, not for the research:

```markdown
research heat pumps for me and tell me the best one
```

Before writing, the agent asked what changes the result: the house, the budget, and what "best" means. The answers are
in the improved prompt:

```markdown
Find the best heat pump to replace the gas boiler in my house.

The house is in northern England, built around 1930, with 110 square meters and radiators. The walls are not insulated.
I can spend up to £9,000 after grants. I care most about yearly running cost, then noise, then price. I have not had a
heat loss survey, so do not assume a heat demand without saying which one and why.

Use official grant pages, manufacturers' data sheets, and independent tests, preferably from the last two years. Check
that each grant is still open, and report any that is closed or that you could not check. Give the source of each
number, and say which figures are your own estimates.

Do not contact anyone or fill in any form.

Name the one model that you recommend, and why. Compare it with at most four others in a table: price with
installation, expected running cost, noise, and the main drawback. Then say what I should find out before I decide. If
you cannot find reliable figures for a model, say so instead of estimating silently.
```

With the prompt, the agent told the user what it changed and why: the house and budget decide which models fit, "best"
now has an order, and the figures can be checked. It named what it had added on its own, which was the two-year
preference, the grant check, and the table. It also said that the receiver must be able to search the web. It did not
start the research.
