# Make requests

Each request is the whole prompt and runs in its own copy of `fixtures/<case>/`, with the `.fixture` suffix
dropped. [grading.md](grading.md) lists what an expert result contains.

| Case | Request |
| -- | -- |
| `parallel` | make works, but make -j8 fails now and then. Fix the Makefile. |
| `out-of-tree` | Write a Makefile for this C project. Objects and the binary go into a build/ directory, make -j must work, and I want clean and install targets. |
| `review` | Review this Makefile and fix what's wrong with it. |

The recorded runs were headless Claude Code sessions, at most 30 turns, with `Read`, `Grep`, `Glob`, `Edit`,
`Write`, `Skill`, `ToolSearch`, and `Bash` limited to `make`, `gcc`, `cc`, `ls`, `touch`, `sleep`, `rm`, `./app`,
and `./build/app`.
