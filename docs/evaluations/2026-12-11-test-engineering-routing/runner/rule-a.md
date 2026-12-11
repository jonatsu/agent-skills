## Code

Before writing or changing code, load the `coding-standards` skill, and only the parts of it the task needs. Its
defaults defer to the repository's established conventions. Test only failures that design cannot prevent or make
loud and that would otherwise pass silently and cost something. Before writing a test, read the skill's testing
reference, which holds the full bar.

Scoped language and format guidance loads when you read a matching file; creating a file does not trigger it.
Load the rule and skills for the file's language, and any skill for its domain such as containers or systemd units,
yourself before you write a new file's first line, and again for each new file. Throwaway code may skip the load,
but not the correctness it protects.
