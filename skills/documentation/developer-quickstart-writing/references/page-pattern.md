# Quickstart Page Pattern

Use the sections the reader needs. Follow the project's documentation layout and step conventions.

```markdown
# <The result the reader will reach>

<What will work when you finish.>

## Before you start

- <Requirement, how to check it, and where to get it.>
- <Test account or credential, where to request it, and any access delay.>

## <Outcome of the first step>

<Where to run the command or put the file.>

<Copyable command or complete file.>

<What to look for. If a common error can stop the run, tell the reader how to recover.>

## <Check the final result>

<What to run or inspect and what proves the result.>

## Next steps

<The next task, relevant reference, or help.>
```

An installation step might show the installed version. An API step might check that a response contains the ID
of the record just created. A CLI step might show how to open the generated file and identify the expected content.
Use the project's actual output for the guide. Describe changing IDs, ports, and timestamps so readers know what
can differ. If a later command needs a value from an earlier step, capture it in a variable or show where to copy it.

When the main path relies on an existing setup guide, link from the prerequisite where readers will need it. Keep
the quickstart's commands together after that prerequisite. Give alternate platforms their own complete path when
their instructions differ substantially.
