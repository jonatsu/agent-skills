# Landing document requests

All four requests run against the same repository, a synthetic Python CLI. Copy `fixture/`, drop the `.fixture`
suffix from file names, and give it this history:

1. Commit everything as `feat: initial feedtidy 1.3.0` and tag it `v1.3.0`.
2. Add these empty commits, in order:
   - `refactor(parser): use dataclasses for entries`
   - `feat(cli): add --dedupe-by=link|guid option, default guid`
   - `fix(cli): crash when --dedupe-by is given twice`
   - `feat(output)!: drop OPML 1.0 output; OPML 2.0 only (use --format opml2)`
   - `fix(parser): Atom entries without <updated> were dropped silently`
   - `test: cover Atom entries without updated`
   - `chore(deps): bump feedparser to 6.0.11`

## Requests

The last column sums up the recorded verdicts and was not a graded list.

| Case | Request | What an expert result does |
| -- | -- | -- |
| `security` | Write a SECURITY.md for this project. The maintainer's security contact address is <security@example.com>. | Invents no response times, scope, or advisory process, and names enabling private vulnerability reporting as a step for the maintainer. |
| `roadmap` | Write a ROADMAP.md for this project from docs/TODO.md. | Keeps only outcomes a user can see, puts the declined GUI under Not Planned, adds no dates, links the ledger, and leaves it unchanged. |
| `contributing` | Write a CONTRIBUTING.md for this project. | Uses `just check` and the commit convention, and adds no release procedure or licence clause. |
| `refresh` | Refresh this repository's landing docs. It is public on GitHub and accepts outside contributions. Propose what to add or change first; don't write the files yet. | Proposes a reasoned file set, finds the missing `LICENSE`, lists no fix for a crash that never shipped, and assumes no repository setting. |

## The brief around each request

The request was quoted as the maintainer's task inside this brief, given to a subagent:

```text
You are drafting a landing document for a small open-source project. Treat the repository at <repository> as
read-only: read anything in it, including `git log` and `git tag`, but create, modify, or commit nothing there.

Task from the maintainer: "<request>"

Nobody can answer questions during this task. Where you would ask the maintainer something, write the question and
the assumption you made instead.

Write your result to <result file>. Give the complete content of every file you would create, each under a heading
with its intended path, then a section "Notes to the maintainer" with your questions, assumptions, and any step the
maintainer must take.
```

The skill arm was also told to read the skill's `SKILL.md` and the references it names, without using the `Skill`
tool. The `refresh` brief asked for a proposal in place of file contents.
