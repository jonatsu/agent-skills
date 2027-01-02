# How to write comments

A comment tells the reader what the code cannot show. Most code needs none, because its names and structure say enough.
This file says which comments are worth writing, and shows good and bad ones. At the end, it has the steps to clean up
the comments of an old file.

## Comments worth writing

- the reason for a rule that the code cannot explain, such as why orders close at noon
- the choice of an algorithm that is not obvious, with its name and why it fits
- what a regular expression matches, in plain words
- an outside constraint, such as a rate limit, a bug in a library, or a required order
- the source or the reason of a constant, if the code, its history, or the documentation shows it
- a unit or a scale that neither the name nor the type shows
- an unusual construct at which a fluent reader would stop
- in the doc-comment of a public function, what the signature cannot say: units, valid ranges, side effects, errors, and
  who owns or closes a resource

## Good and bad comments

Bad, because it repeats what the code already shows:

```python
# check if user is admin
if user.role == "admin":
    ...
```

Good, because it carries a constraint that the code cannot show:

```python
# Billing exports stay admin-only until the security audit is finished.
if user.role == "admin":
    ...
```

Bad, because it retells the mechanics:

```python
# loop through items and sum the non-refund values
total = sum(item.value for item in items if not item.is_refund)
```

Good, because the reason is not obvious:

```python
# Each refund is already subtracted from the item that it belongs to.
total = sum(item.value for item in items if not item.is_refund)
```

Bad, because the doc-comment repeats the signature:

```python
def postage_cents(weight_grams: int) -> int:
    """Return the postage in cents for the weight in grams."""
```

Good, because it says what a caller has to know:

```python
def postage_cents(weight_grams: int) -> int:
    """Charge each started 500 grams. Raise ValueError above 30 kg, which the carrier refuses."""
```

## Comments to leave out

- code that is commented out, because version control keeps the history
- who changed what and when, and which features will come later, including in file headers
- a name for something well known, such as a standard port, unless it gives the reason for the value
- dividers, banners, emoji, and capitals for emphasis
- a repetition of the name of a function or a variable
- a label without a fact that a reader can check, such as "Important", "Main logic", or "end if". "Retries only on 5xx
  responses" can stay
- numbered steps through a long function. If the task includes the code, extract each step into a function whose name
  says what the label said. If only comments may change, keep the labels, and propose the functions in your reply
- a remark about the comment itself or the layout of the file

## Labels for unfinished work and hazards

Name the condition that ends the note, or a fact that a reader can check:

```text
TODO: replace with the user's own login after the security review
FIXME: the connection pool leaks under sustained load; repair before the next release
HACK: works around a bug in version 2.1.0 of the library; remove after the upgrade
NOTE: assumes UTC for every time in this module
WARNING: changes the argument in place and returns no copy
SECURITY: the caller must check this path before it reaches the file system
```

## Keep comments from going stale

The next person who edits the code also corrects the comment beside it. A comment about anything else goes wrong without
an error.

- Describe what a setting is for, and leave its value to the code: "retention is set below", not "30 days of retention".
- Describe a group by its rule, not as a list of files: "any module that reads X without a fallback", not "seven modules
  do this: a, b, c".
- Describe the result and why it holds, not the search for the bug that led to it.
- Point to something outside the file only if that prevents an editing mistake. Name a mechanism if you can, otherwise a
  stable name, and a path only as the last choice. Leave out line numbers.

## How to clean up the comments of an old file

**If the task is only about comments,** change no code, not even a name. If a rename or a new function would make a
comment unnecessary, keep the comment, and propose that change in your reply.

Starting again from nothing is more reliable than editing a pile of comments that never earned their place.

1. Remove the existing comments, except these, which have a legal or technical effect:
   - license and copyright headers
   - shebang and encoding lines
   - instructions to tools, such as `# noqa`, `# type: ignore`, `// @ts-ignore`, and `// eslint-disable`
2. Keep each line break that a removed comment carried. In some languages, such as JavaScript with its automatic
   semicolons, a missing line break can change how the code is parsed.
3. Go through the removed comments, and put back each one that passes the rules above. Shorten it to the sentence that
   carries the reason.
4. Check in the diff that only comments changed. Then run the build and the tests.
