# Short list of standards for the second pass

Use this list when the skill `coding-standards` is not available. The project's rules and the skill for the file's
language win over it.

- Names say what a thing holds or does, and each concept has one name.
- A function does one job. Past roughly 50 lines or four levels of nesting, look for several.
- Each rule or fact is defined once. Similar code that may evolve apart is left alone.
- Comments say why, and do not repeat the code.
- Types rule out invalid values. A comment justifies each escape, such as an unchecked cast.
- Values that are not obvious have a name. Secrets and values of one environment come from configuration.
- Dependencies are passed in, not reached through global state.
- Tests check behavior, not the implementation.
