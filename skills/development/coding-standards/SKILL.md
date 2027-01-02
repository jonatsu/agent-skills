---
name: coding-standards
description: "Sets out how to design, write, and change code in any language: where it belongs, how to divide it, when an abstraction is worth it, and how to name, comment, and guard it. Use before writing or changing code, from a small fix to a new feature, when refactoring, when a file or function has grown too long, when merging duplicated code, or when adapting code from another project. Not for the rules of one language (`python-style`), reviewing a finished change (`review-code-changes`), the structure of a whole system (`architecture-review`), or planning and writing tests (`test-engineering`)."
license: MIT
metadata:
  author: Joonas Onatsu
---

# Coding standards

These are general guidelines on how to design software, and defaults for code in any language. The project comes first:
its instruction files, such as `AGENTS.md`, and the conventions of the surrounding code. Then comes the skill for the
language, and then this skill. If a task needs something else, change only that part, and tell the user.

## Before you write code

Start with the size of the change:

- **A fix inside an existing function:** correct the cause in every function where the same wrong rule stands. Search
  for it as question 2 says. Skip the other questions, but follow the paragraph on repeated rules below them, and
  "Callers" further down. Change nothing else. The list under "Write a test only for" says whether to add a test.
- **A refactoring:** first read "Change existing code without surprises". Answer the questions only for a new
  function or file.
- **Anything new, such as a function, an option, or one more kind of something that exists:** answer these four
  questions, and do what each says.

1. **What does the code have to do, and which parts are separate jobs?** List the jobs, such as "read the file,
   calculate the fee, print the total". Give a job its own function if another place needs it, if it needs a test, or
   if the code would otherwise pass about 50 lines. Without such a sign, a short script can stay in one piece. Keep
   calculations apart from input and output: functions that calculate take values and return values, and other functions
   read files, use the network, or ask for the time.
2. **Does the project already have some of it?** Search the whole project for each job, by likely names and by what
   such code must contain, such as a field, a library call, an error message, or a constant. Use or extend what you
   find. Otherwise, use the standard library or an installed dependency, unless the skill for the language prefers a
   library for this job.
3. **Which module should own it?** Choose the one that holds the data or the rule that the code works on. Count its
   lines. If your code would leave it with more than about 400, follow "Long files". List every function that has to
   change. If you add a kind, search for the name of an existing one.
4. **What is likely to vary later?** Keep such a thing, for example a price or a file format, in one named constant
   or one function.

**If your code would repeat something that also stands in another function,** putting it in one place is part of the
task. This holds for a rule, such as how a price is calculated, and for a condition on a kind, such as
`if ticket_type == "child"`. First bring the existing rules together in the design that the table below names, without
changing behavior. Then add the new one, or make the fix. A condition in only one function stays there.

Do not bring them together if that would also change existing code outside these functions, such as a public name or a
stored format, or more than about 400 lines. Then add the new part, or fix each copy, and propose the larger change in
your reply. A public name is one that code outside the project can use.

## Choose the simplest design that does the job

- **KISS:** Choose the simplest design that meets the stated requirements, and the obvious solution over a clever
  one.
- **YAGNI:** Build only what the current task needs. Add an abstraction only for a sign from the table below, and an
  option, a setting, or a second way only if somebody really uses both, or the task asks for it. Leave out empty
  layers: a class with one method and no state, or a function that only calls another one.
- **DRY:** Give each piece of knowledge, such as a rule or a price, one authoritative definition. If a change to one
  place must also be made in another, merge them now, even if there are only two. Leave lines alone that only look
  alike, because they can change for different reasons.
- **SOLID** is for the boundaries between modules, not for every small function:
  - **Single Responsibility:** Give each module one reason to change.
  - **Open/Closed:** Add a new variant beside those that already share an interface or a table, and leave the working
    ones alone.
  - **Liskov Substitution:** Inherit only if the subtype can stand in for its base type without refusing a call or
    surprising a caller.
  - **Interface Segregation:** Give an interface only the calls that its users need.
  - **Dependency Inversion:** Code that decides or calculates something, such as a price, gets its database connection
    or service passed in. It does not create one itself.

**If KISS and SOLID disagree,** a sign from this table decides. Look for each sign in the code and the task, and ignore
one that you only expect. Start with the row on kinds, because one shared function or an enum alone leaves such
conditions scattered.

| What you see | Design |
| -- | -- |
| None of the signs below | A plain function |
| The same condition on a kind stands in two or more functions | One place for these rules: one table if only values differ, otherwise an interface with one implementation for each kind. No other function then tests the kind |
| A second place needs the same rule | One function for both, with the differences as parameters, unless a kind decides them |
| One long chain of conditions only maps one value to another | A lookup table |
| A value has a fixed set of states | An enum, or a tagged union if each state carries other data |
| Several functions pass the same values around, or one takes more than three or four parameters | A type that holds the related values |
| Several functions must keep the same state consistent, such as a balance and its history | A class that owns this state |
| The code calls an outside service, such as a payment service, that a test or a second provider has to replace | An interface between your code and this service, even with one implementation |
| Variants share real code, and each can stand in for the base | A base class |

**If the conditions on a kind answer unrelated questions,** such as the price and the way of sending, give each
question its own table or interface, in the module that owns it.

**Before you divide a grown function or file,** read `references/worked-example.md`.

## Solve structural problems with their usual remedy

The numbers say when to look. They are not limits.

- **A function has more than about 50 lines:** give each job a function. Keep one unavoidable sequence, such as a long
  switch, in one piece.
- **Conditions are nested more than about four levels deep:** return early, or extract a function.
- **A function calls named steps, but also holds the details of one, such as a database query:** move the
  details into a step of their own.
- **A function changes state and also answers a question:** write two functions, unless both must happen at once, such
  as taking a job from a queue.
- **A boolean parameter switches between two different jobs:** write two functions.
- **Code uses shared mutable global state:** pass the dependency in.
- **A special case stands in code that has nothing to do with it,** such as a check for one customer: move the rule
  into the module that owns it, or let the caller pass the value.

## Use types and new values to prevent mistakes

- **Make illegal states unrepresentable:** If several functions take a value with limits, such as a percentage, give it
  a small type that refuses a wrong value.
- In a typed language, justify in a comment each place that bypasses the type checker, such as `any` or an unchecked
  cast.
- Return new values instead of changing the input or shared state. Where the language usually changes values in place,
  or a copy would be large, keep the change local, and document it.

## Name things so that a newcomer understands them

- **Function with an effect:** verb and thing: `write_fee_letters`, not `process`
- **Function that returns a value:** the value, or a verb and what it finds: `late_fee_cents`, `find_loan_by_id`, not
  `get`
- **Boolean:** a positive claim: `is_ready`, `has_error`, `can_submit`, not `is_not_ready`
- **Number with a unit:** the unit at the end, if the type does not show it: `timeout_seconds`
- **Type:** the one thing that it stands for: `Loan`, not `LoanData` or `LoanManager`
- **File or module:** its subject: `dates`, `money`, not `utils`

Write words out, except abbreviations that everybody knows, such as `url` or `id`.

**Compare each new name with its neighbors** in the same file, folder, or list of options. If the names alone do not
tell a newcomer which one they need, as with `report` and `report_new`, put the difference into the name:
`monthly_report` and `yearly_report`.

Give each concept one name, and each name one meaning, in code, record keys, file names, and documentation. If an
existing word already means two things, keep them apart in your new names. Rename an old name only if it is neither
public nor stored, and all its uses stand in files that you change anyway. Otherwise, leave it, and report the problem.

## Write comments that say why

If a better name would remove the need for a comment, rename instead. Use a comment for what the code cannot show: a
reason, a constraint, an algorithm choice, a workaround, or a unit. For the line `due = due + timedelta(days=1)`,
compare:

- **Bad, because it repeats the code:** `# Add one day to the due date.`
- **Good, because it gives the reason:** `# The desk opens at noon, so a return the next morning is still on time.`

For every comment:

- Keep it to the one or two sentences that carry the reason.
- **Never invent a reason.** If the code, its history, and the documentation show none, name the value, leave the
  reason out, and say so in your reply.
- In the doc-comment of a public function, write what the signature cannot say, such as units, valid ranges, side
  effects, errors, and ownership.
- Leave out history, plans, commented-out code, and dividers. If a function needs numbered step comments, extract the
  steps.
- Mark unfinished work with `TODO:`, and name the condition that ends it.
- Leave out what goes stale unnoticed, such as line numbers, the current value of a setting, or a list of other
  files. If a type, an assertion, or an import can express a dependency, use that.

Read `references/comments.md` if you cannot decide whether a comment is worth writing, if you need a label for a
hazard, or if you clean up old comments. **If the task is only about comments,** change no code.

## Keep related code together

Organize by feature or subject, not by technical type, unless the framework decides, and let the tests mirror the
source.

- **Shared code** stands at the lowest level that covers all its users: the file, the feature, or the level above
  several features. A feature never takes a helper from inside another feature, and shared code never imports from its
  users.
- **A boundary between two files is clear** when one needs only a few public names from the other. Keep the other
  names private. Parts that need each other's private details belong together.
- **Text layout:** use the project's formatter, only on the lines that you change.

### Long files

A few lines that belong inside an existing function or class, such as a fix or one more field, go there, however long
the file is. For more than a fix, propose a split past about 800 lines. For all other code:

- **More than about 400 lines, or your change takes the file past that:** name the responsibilities in the file,
  including that of the new code. If there is more than one, put the new code into a module of its own, or split the
  file.
- **More than about 800 lines:** split the file even if your code goes elsewhere, unless it is really one unit, such as
  a generated file, test data, or a long table.
- **The split would move more lines than the task adds or changes:** put the new code into a module of its own, let
  the old file only call it, and propose the split in your reply.
- **You wrote the file in this task:** make the split, however big it is.

**If the new module needs a helper from the old file,** the two would import each other. Move the helper into a third
module that both import, or let the old file pass the result in.

Split between parts that work on different data or change for different reasons. Keep the old public names and import
paths working. Test files follow the same rules.

## Guard the input, and test what fails silently

Put the guard into the code, where data comes in from outside: a request, a command line, a file, a setting, the
answer of a service, or a call to a public API. It refuses the input with a clear message (fail fast), or handles the
case, such as an empty list. Parse the data into a type that the rest of the code trusts. A test does not replace a
guard.

For each new input, think of empty, missing, wrong, and very large values, and of those right at a limit. How likely a
case is with the real users, and what it would cost, decides what you write:

- **A guard,** if the case happens in normal use, if somebody can cause it, or if it is rare but costs a lot, such as
  lost data or a wrong payment.
- **No guard,** if it is rare and costs little, such as a full disk that stops an export. Leave an existing guard
  alone.
- **Nothing,** if a type, a parser, or a check where the data comes in already stops the value on every path, before
  anything is stored or sent. An assertion may state what no type can express. Never check outside data with one,
  because a runtime flag can switch assertions off.

Write a test only for:

- a bug that you reproduced, unless a type or a parser now makes it impossible on every path
- a failure that would pass silently and cost something, such as a wrong total. For a guard, that means one test for
  each rule that keeps dangerous input out, not for each bad value, and none if the program would stop at the value
  without it
- a path that nothing else runs before release, such as the upgrade of an old database
- what the user or the project's test policy asks for

Test behavior, not the implementation. Do not test what a library does, or what another test already guards. The code
has to work for every valid input, not only for the tested ones.

## Let every error reach somebody

- Follow each error to the place where somebody sees it, and add the context that is missing there. Never drop one, or
  turn a failed step into an empty or default value.
- **If a stop between two steps would leave wrong data,** put both into one transaction if they can share one, such as
  two writes to the same database.
- **If one step happens in an outside service, such as a payment,** a rollback cannot undo it. First commit a record
  of the planned step, with an ID of its own. Send this ID with the call, and save the result. If the result is
  unknown, such as after a timeout, ask the service about this ID. Repeat the call only with the same ID, and only if
  the service promises to carry out each ID once. Otherwise, leave the step open for a person to decide.
- Log structured records with a level, the part of the program, the values needed to trace one run, and a UTC time in
  ISO 8601.
- Keep secrets out of every message and log.

## Keep settings, secrets, and private details out of the code

- Name every literal that is not obvious, such as a number, a path, or a URL.
- Read values that differ between environments from the configuration, and secrets from the environment or a secret
  store. A one-off script can keep everything except secrets as constants at the top.
- Document each setting of a product with its default. Stop at an unknown key or a wrong value, and name the key and
  the expected form.
- Move a list into a configuration file only if its users have to edit it, or if the version history shows several
  changes to its entries alone.
- Code that is meant to be general holds nothing from one person's machine, clients, or projects, including in its
  examples, tests, and comments. Search your change for such paths, hosts, accounts, and names.

## Change existing code without surprises

- **Scope:** Change only what the task asks for. Fix something else only if it is plainly broken, the correct
  behavior is settled, and the fix is small and easy to undo. Otherwise, report it. Working code that only differs from
  these defaults stays as it is, unless your code would repeat its rule.
- **Existing guarantees:** Keep what people rely on, such as a build, a release, or a public name. If you need a
  new input, file, or step, keep the old way working, or ask first.
- **Callers:** If a function now accepts, returns, or raises something else, such as another unit, order, or empty
  value, open every caller. Also update other implementations, stored formats (with a new migration), defaults, and
  documentation.
- **Refactoring** changes structure, not behavior, and the existing tests pass unchanged. It has to leave less to
  keep in mind. If the reader still has to know as many branches, modes, and layers, remove one, or keep the old form.
  If a small effect on behavior remains, tell the user.
- **Optimization** changes speed, not behavior. Measure before and after. Without a measurement, avoid only these, if
  the real amount of data makes them matter: database or network calls in a loop, loops or queries without a limit,
  unused fields in a query, blocking calls in asynchronous code or in code that runs very often, independent
  asynchronous calls one after another, expensive work repeated in a loop, and quadratic algorithms.
- **Separate commits:** Never mix refactoring, optimization, and new behavior in one commit.
- **Dead code:** Delete what your change leaves unused, including the old way beside the new one. First search the
  whole repository, including hidden and ignored files. Leave a public API alone.
- **Generated files:** Change the source, and generate the file again. Edit only a generated migration by hand, and
  read each line of it.
- **Migrations:** If one has already run somewhere, or you cannot tell, leave it as it is, because an edit does not
  reach that database. Add a new one after it.

## Check what you call and what you add

- Check in the project's code, or in the documentation or source of the pinned version, that each function, option, and
  setting that you use exists and behaves as you assume.
- Add a dependency only if question 2 leads to it, and name it in your reply.
- Pass values to SQL and shell commands as parameters. Never join them into the text.

**Before you copy or adapt code, configuration, or text from another project,** read and follow
`references/copied-code.md`.

## Check your work before you finish

1. Read your diff. If it adds a rule or a condition in several functions, or one that also stands elsewhere, go back to
   "Before you write code". Remove each new layer, interface, option, setting, and guard for which you cannot name the
   sign or the real danger, and each branch without which the result stays the same.
2. If a file that you added code to, or kept new code out of, has more than about 400 lines, follow "Long files".
3. Correct each comment and document that your change made wrong.
4. While you work, run only the checks that your change can affect, and run all of them once before the commit: the
   project's own tests, linter, type checker, build, and secrets scan. Fix what your change broke. If a check still
   fails or cannot run, do not silence it. Name it in your reply, with the reason.
