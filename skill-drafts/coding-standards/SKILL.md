---
name: coding-standards
description: "Sets out how to write and change code in any language: where it belongs, how to divide it, when an abstraction is worth it, and how to name, comment, and guard it. Use before writing or changing code, from a small fix to a new feature, when refactoring, when a file or function has grown too long, when merging duplicated code, or when adapting code from another project. Not for the rules of one language (`python-style`), reviewing a finished change (`review-code-changes`), the structure of a whole system (`architecture-review`), or planning and writing tests (`test-engineering`)."
license: MIT
metadata:
  author: Joonas Onatsu
---

# Coding standards

These are defaults for code in any language. The project comes first: its instruction files, such as `AGENTS.md`,
and the conventions of the surrounding code. Then comes the skill for the language, and then this skill. If a task
needs something else, change only that part, and tell the user.

## Before you write code

First look at the size of the change:

- **A fix inside an existing function:** read the function, and correct the cause in the style of the code around
  it. Change nothing else. If the function now accepts, returns, or raises something else, open every caller. If you
  reproduced a bug, add a test for it. Skip the questions, and go on with "Check your work before you finish".
- **A refactoring:** first read "Change existing code without surprises". Answer the questions only for a new
  function or file.
- **Anything new, such as a function, a command, or an option:** answer these four questions, and do what each says.

1. **What does the code have to do, and which parts are separate jobs?** List the jobs in a few words each, such as
   "read the file, calculate the fee, print the total". Give each job a function. Keep calculations apart from input
   and output: they take values and return values, while files, network, and the clock stay at the edges.
2. **Does the project already have some of it?** Search the project's text for the words of each job, such as a
   likely function name, an error message, or a constant. Then look in the standard library and the installed
   dependencies. Use or extend what you find.
3. **Which module should own it?** Choose the one that holds the data or the rule that the code works on. Count the
   lines of that file before you add to it. If your code takes it past about 400, follow "Long files".
4. **What is likely to vary later?** Keep such a thing, for example a price or a file format, in one named constant
   or one function. Build no option, layer, or interface for it until you see a sign from the table below.

If the code goes into more than one file, say in one line for each file which job it gets. Then go on without
waiting for an answer.

## Choose the simplest design that does the job

- **KISS:** Choose the simplest design that meets the stated requirements. Prefer the obvious solution to a clever
  one, because complexity is code that a reader cannot grasp quickly, or that invites bugs on the next change.
- **YAGNI:** Build only what the current task needs, and add an abstraction when the second use arrives. Leave out
  empty layers too: a class with one method and no state, or a function that only calls another one.
- **DRY:** Give each piece of knowledge, such as a rule or a price, one authoritative definition. DRY governs
  knowledge, not lines that look alike.
- **SOLID** is for the borders between modules, not for every small function:
  - **Single Responsibility:** Give each module one reason to change. Split one that answers to two owners.
  - **Open/Closed:** When variants already share a common form, add a new one beside them, and leave the working
    ones alone.
  - **Liskov Substitution:** A subtype must stand in for its base type without surprising a caller. If it would
    have to refuse a call, do not inherit.
  - **Interface Segregation:** Give an interface only the calls that its users need.
  - **Dependency Inversion:** Pass a connection or a service into the business rules, so that they do not create
    it. This alone calls for no interface.

**If DRY and YAGNI disagree,** ask whether a change to one place must also be made in the other. If so, merge them
now, even if there are only two. If the second user is only expected, or the two can change for different reasons,
leave them alone. **If KISS and SOLID disagree,** a sign from this table decides.

Start with the first row. Use a later one only for a sign that you see in the code or the task, not for one that you
expect. To merge duplicates, take the first row that fits.

| What you see | Design |
| -- | -- |
| One job with one user | A plain function |
| A second place needs the same rule | One function for both, with the differences as parameters |
| A long chain of conditions only maps one value to another | A lookup table |
| A value has a fixed set of states | An enum, or a tagged union if each state carries other data |
| Several functions pass the same values around, or one takes more than three or four parameters | A type that holds the related values |
| Several functions must keep the same state consistent, such as a balance and its history | A class that owns this state |
| The same condition on a kind comes up in several places | An interface, with one implementation for each kind |
| The code calls an outside service, such as a payment service, that a test or a second provider has to replace | An interface at this border, even with one implementation |
| Variants share real code, and each can stand in for the base | A base class |

Anywhere else, one implementation needs no interface. An option or a setting needs two values that somebody really
uses, or a task that asks for it.

**Before you divide a grown function or file,** read `references/worked-example.md`. It shows grown code, the same code
well divided, and which structure was left out on purpose.

## Solve structural problems with their usual remedy

Use this table for new code and in a refactoring. The numbers are rough guides that say when to look, not limits.

| Problem | Usual remedy |
| -- | -- |
| A function has more than about 50 lines | Give each of its jobs a function. Keep one unavoidable sequence, such as a long switch, in one piece |
| Conditions are nested more than about four levels deep | Return early, or extract a function |
| A function calls named steps, but also builds a query inline | Move the detail into a step, so that the function stays at one level of abstraction |
| A function changes state and also answers a question | Write two functions, so that a caller can ask without causing an effect |
| A boolean parameter switches between two different jobs | Write two functions. Pass other options by name where the language allows it |
| Code reaches for shared mutable global state | Pass the dependency in |
| A special case stands in code that has nothing to do with it, such as a check for one customer in a general flow | Move the rule into the module that owns it, or let the caller pass the value |
| Shared code holds logic for one feature | Move it into the feature, and keep only the general part shared |

## Use types and new values to prevent mistakes

- **Make illegal states unrepresentable:** use an enum or a small type of its own, not a bare string, for a value
  with limits.
- In a typed language, annotate public signatures. Accept the most general type that works, and return a concrete
  one. Justify each escape, such as `any` or an unchecked cast, in a comment.
- Keep everything private that no other module needs.
- Return new values instead of changing the input or shared state. Where changing in place is the idiom or saves a
  large copy, keep the change local, and document it.

## Name things so that a newcomer understands them

| What | Pattern | Example |
| -- | -- | -- |
| Function with an effect | Verb and thing | `write_fee_letters`, not `process` |
| Function that returns a value | The value, or a verb and what it finds | `late_fee_cents`, `find_loan_by_id`, not `get` |
| Boolean | A positive claim | `is_ready`, `has_error`, `can_submit`, not `is_not_ready` |
| Number with a unit | The unit at the end, if the type does not show it | `timeout_seconds` |
| Type | The one thing that it stands for | `Loan`, not `LoanData` or `LoanManager` |
| File or module | Its subject | `dates`, `money`, not `utils` |

Use the casing of the language. Write words out, except abbreviations that everybody knows, such as `url` or `id`.

**Compare each new name with its neighbors** in the same file, folder, or list of options. If the names alone do not
tell a newcomer which one they need, as with `report` and `report_new`, put the difference into the name:
`monthly_report` and `yearly_report`.

Give each concept one name, and each name one meaning, in code, record keys, file names, and documentation. If a
word that your task builds on means two things, rename one side, with every reader of it. Leave a public name as it
is, and report the problem.

## Write comments that say why

Write clear code and names first. If a better name would remove the need for a comment, rename instead. Use a
comment for what the code cannot show: a reason, a constraint, an algorithm choice, a workaround, or a unit. For the
line `due = due + timedelta(days=1)`, compare:

- **Bad, because it repeats the code:** `# Add one day to the due date.`
- **Good, because it gives the reason:** `# The desk opens at noon, so a return the next morning is still on time.`

These rules hold for every comment:

- Keep it to the one or two sentences that carry the reason.
- The doc-comment of a public function is a contract for callers who will not read the implementation. Write in it
  what the signature cannot say, such as units, valid ranges, side effects, errors, and ownership.
- Describe the code as it stands. Leave out its history, plans, commented-out code, and dividers. If a function needs
  numbered step comments, extract the steps.
- Mark unfinished work with `TODO:`, and name the condition that ends it.
- Leave out what goes stale unnoticed, such as line numbers, the current value of a setting, or a list of other
  files. Where a type, an assertion, or an import can express a dependency, use that.

**If the task is to clean up the comments of an old file,** first read and follow `references/comments.md`. It has
the steps, more examples, and the labels for hazards.

## Keep related code together

Organize by feature or domain, not by technical type, and let the tests mirror the source. The layout of the project
or its framework wins.

- **Shared code** stands at the lowest level that covers all its users. With one user, it stays in that file. When
  several files of one feature use it, it belongs to that feature. When several features use it, move it up to the
  level that holds them all, and delete the copies. A feature never takes a helper from inside another feature, and
  shared code never imports from its users.
- **A boundary between two files is clear** when each needs only a few public names from the other. Parts that need
  each other's private details belong together.
- **Layout of the text** is the job of the project's formatter. Format only the lines that you change, because a
  reformatted file buries the real change in the diff.

### Long files

The length says when to look, and the responsibilities say where to split. A fix inside an existing function does
not count as adding code.

- **More than about 400 lines, or your change would take the file past that:** before you add code, name the
  responsibilities in the file, including that of the new code. If there is more than one, put the new code into a
  module of its own, or split the file.
- **More than about 800 lines:** split the file, unless it is really one unit, such as a generated file, test data,
  or a long table.
- **The split is bigger than the task,** because it would move more lines than the task adds or changes: put the new
  code into a module of its own, and let the old file only call it. Propose the split in your reply.
- **You wrote the file in this task:** the split is part of the task, so do it yourself.

Split between parts that work on different data or change for different reasons. The old public names and import
paths still work afterwards. Test files follow the same rules.

## Guard the input, and test what fails silently

Put the protection into the code, at the place where data comes in from outside: a request, a command line, a file,
a setting, the answer of a service, or a call to a public API. A guard there refuses the input with a clear message
(fail fast), or handles the case, such as an empty list. Use a schema if one is available. Parse the data into a type
that the rest of the code trusts, so that inner functions do not check it again. A test does not replace a guard.

For each new input, think of empty, missing, wrong, and very large values, and of those right at a limit. How likely
a case is, and what it would cost, decides what you write:

| The case | What you write |
| -- | -- |
| Happens in normal use, such as an empty list, or somebody can cause it, such as text in a number field | A guard, and a test if the list below asks for one |
| Hardly ever happens, but costs a lot, such as lost data or a wrong payment | The same |
| Hardly ever happens and costs little, such as a full disk that stops an export with a clear error | No guard, and a test only if the list below asks for one. Leave an existing guard alone |
| Cannot happen, because a type, a parser, or a check at the entry rules it out on every path | Nothing, or an assertion if no type can express it |

Never check outside data with an assertion, because a runtime flag can switch assertions off.

Write a test for:

- a bug that you reproduced, unless a type or a parser now makes it impossible on every path
- a failure that would pass silently and cost something, such as a wrong total. For a guard, that means one test for
  each rule that keeps dangerous input out, not one for each bad value
- a path that nothing else runs before release, such as the upgrade of an old database
- what the user or the project's test policy asks for

Before you write a test, name the defect that would make it fail. Test behavior, not the implementation. Do not test
what a library does, or what another test already guards.

Make the code correct for every valid input, not only for the cases in the tests. If a test expects something wrong,
say so, and do not bend the code to pass it.

## Let every error reach somebody

- Follow each error to the place where somebody sees it. Never drop one, or turn a failed step into an empty or
  default value, because that looks like success to the caller.
- If an optional value is absent, use its documented default. If a value is wrong or a key is unknown, stop, and name
  the key and the expected form.
- When you raise an error again, add the context that the caller lacks.
- A command-line tool writes a clear message to stderr and exits nonzero. A service or an app tells its user what
  they can do, and logs the technical detail.
- If a stop between two steps, or a second run at the same time, would leave wrong data, such as a payment without
  its order, put the steps into one transaction or behind a lock.
- Log structured records with a level, the component, the values needed to trace one run, and a UTC time in ISO 8601.
- Keep secrets out of every message and log.

## Keep settings, secrets, and private details out of the code

- Name every literal that is not obvious, such as a number, a path, or a URL. Use one constant for one fact, and two
  for equal values that belong to unrelated decisions.
- Read values that differ between environments from the configuration, and secrets from the environment or a secret
  store. A one-off script can keep everything except secrets as constants at the top.
- Treat the settings of a product as an interface: document each one with its default, and check them on load.
- If each rename or new entry forces an edit of a tool's code, move the list into data, such as a configuration file.
- Code that is meant to be general holds nothing from one person's machine, clients, or projects, including in its
  examples, tests, and comments. Search your change for such paths, hosts, accounts, and names.

## Change existing code without surprises

- **Scope:** Change only what the task asks for. Fix something else only if it is plainly broken, the correct
  behavior is settled, and the fix is small and easy to undo. Otherwise, report it. A difference from these defaults
  alone is no reason to change working code.
- **Existing guarantees:** Keep what people rely on, such as a build, a release, or a public name. A newly required
  input, file, or step breaks it, so keep the old way working, or ask first.
- **Callers:** When a signature or the meaning of a result changes, open every caller, because the same signature can
  now return another unit, order, or empty value. Also update other implementations, migrations, stored formats,
  defaults, and documentation.
- **Refactoring** changes structure, not behavior, and the existing tests pass unchanged. It has to leave less to
  keep in mind. If the reader still has to know as many branches, modes, and layers, it only moved the complexity.
  Then remove a branch or a layer, or keep the old form. If a small effect on behavior remains, tell the user.
- **Optimization** changes speed, not behavior. Measure before and after.
- **Separate commits:** Never mix refactoring, optimization, and new behavior in one commit.
- **Dead code:** Delete what your change leaves unused, including the old way beside the new one. First search the
  whole repository for it, including tests, scripts, and hidden and ignored files. Text search is enough, and a
  language server can help. Leave a public API alone, because its callers can live elsewhere.
- **Generated files:** Change the source, and generate the file again. Edit only a generated migration by hand, and
  read each line of it.

## Check what you call and what you add

- Look up that each function, option, and setting that you call exists and behaves as you assume. Look in the
  project's code, or in the dependency's documentation or source at the version that the project pins.
- Add a dependency only if the project, the standard library, and the installed packages lack what you need. Name it
  in your reply.
- Pass values to SQL and shell commands as parameters. Never join them into the text.

**Before you copy or adapt code, configuration, or text from another project,** read and follow
`references/copied-code.md`, because the license decides whether and how you may use it.

## Avoid common causes of slow code

Look for these in your change. Optimize anything else only after a measurement:

- a database or network call inside a loop, where one batched call would do
- a loop or a query that can grow without a limit, or a query that fetches more fields than it uses
- a blocking call on an asynchronous or hot path
- independent asynchronous calls that run one after another
- expensive work or large allocations repeated in a loop, or a quadratic algorithm on data that can grow

## Check your work before you finish

1. Read your diff. For each new layer, interface, option, and setting, name the sign that called for it. Remove each
   one without a sign, each branch without which the result stays the same, and anything left over, such as an unused
   function.
2. If a file that you added code to now has more than about 400 lines, follow "Long files".
3. Correct each comment and document that your change made wrong.
4. Run the project's own checks: tests, linter, type checker, build, and secrets scan, as far as it has them. Fix
   what your change broke. If a check still fails or cannot run, do not silence it. Name it in your reply, with the
   reason.
