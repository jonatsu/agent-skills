# Short list of standards for the second pass

Use this list when the skill `coding-standards` is not available. The project's rules and the skill for the file's
language win over it.

- Names say what a thing holds or does, and each concept has one name.
- A newcomer can tell a name from its neighbors, such as `monthly_report` and `yearly_report`, not `report` and
  `report_new`.
- Related code stands together. Shared code stands at the lowest level that covers all its users, in a file named for
  its subject.
- A file past roughly 400 lines has one responsibility. Past roughly 800, it needs a split, unless it is one unit, such
  as generated code.
- General code holds nothing from one person's machine, clients, or projects.
- A function does one job. Past roughly 50 lines or four levels of nesting, look for several.
- Each rule or fact is defined once. Similar code that may evolve apart is left alone.
- Comments say why, and do not repeat the code.
- Types rule out invalid values. A comment justifies each escape, such as an unchecked cast.
- Values that are not obvious have a name. Secrets and values of one environment come from configuration.
- Dependencies are passed in, not reached through global state.
- Tests check behavior, not the implementation.
