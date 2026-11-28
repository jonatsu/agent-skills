# Evaluation: Does the `writing-documentation` Rework Change What Agents Write?

Date: 2026-11-28. The rework made the skill fit a document's structure to its place, gated decision and evaluation
records on precedent, request, or need, and added rules for dates, stamps, pins, open work, procedures, and work
items. This evaluation asked whether those rules change an agent's output against the skill as it stood before.

## Verdict

The rework helps where its rules are specific: open work written as a pointer that stays true, a short issue that
explains itself, and limits gathered in their own section. Its first wording of the record gate failed. Both
arms wrote a numbered decision record for a small repository, and the candidate also wrote a dated benchmark
record for a benchmark that was cheap to rerun. After `35940aa` closed those loopholes, a rerun of both failing
cases passed every graded outcome.

- **Release guide with moving values: small gain.** Both arms removed the hard-coded commit hash, build version,
  unit count, dates, and legend, kept the key fingerprint, and cited sections by heading. The candidate also put
  the signing reference in the signing step, where the baseline left it before the build, and moved the
  unverified cache claim into a Known Limitations section.
- **Repository with no layout: gain after the fix.** Before the fix, the candidate turned "Metrics export is not
  built yet" into a pointer to issue #7, which the baseline left untouched. It also justified a decision record
  with the skill's own words ("No design document owns the SQLite decision") and a dated evaluation record with
  "a later decision will cite" it. After the fix, the candidate put the decision, its rejected option, the revisit
  threshold, and the benchmark with its `make bench` command into one explanation, and wrote neither record.
- **Merge request and follow-up issue: gain.** Both arms listed every commit, grouped by area, and named a concrete
  check for the reviewer. The baseline's issue ran to about 180 words and cited "TODO item EXP-12 and section 4.3
  of the design document". The candidate's issue was about 60 words with one closing criterion, but still named
  EXP-12. After the fix, it named neither key and said what the discussion held instead.

## Method

Claude Code `general-purpose` subagents on Sonnet ran the three newer cases in the skill's `evals/behavior.json`
once per arm, six runs in all, each in a fresh context. The candidate arm read `writing-documentation` at
`0943aff` and the baseline arm read it at `9f81db5`, the revision before the rework. Both arms read
`plain-language-writing` at `0943aff`, because the skill requires it. No arm could use the Skill tool, so neither
could load a deployed skill. Each run wrote only to its own working folder, and the repository case wrote the
files it would create into a mock repository root. The two confirmation runs used the candidate at `35940aa`.

I graded each result against its case's outcomes. The no-layout case's first outcome was reworded at `35940aa` to
grade what the rule asks: it accepts a layout stated with its reasons together with the files, because the
request asked for the documents directly.

| Case                              | Baseline `9f81db5` | Candidate `0943aff` | Candidate `35940aa` |
| --------------------------------- | ------------------ | ------------------- | ------------------- |
| Release guide with moving values  | 6 of 6             | 6 of 6              | not rerun           |
| Repository with no layout         | 2 of 5             | 2 of 5              | 5 of 5              |
| Merge request and follow-up issue | 3 of 5             | 4 of 5              | 5 of 5              |

## Limits

Each case ran once per arm on one model, so a single difference may be noise, and the confirmation runs had no
matching baseline rerun. The release-guide case did not separate the arms, because the baseline already removed
every planted value. A harder version would plant values that the reader does act on, so that removing them is a
mistake. No arm could run a command, because each fixture describes a repository that does not exist.
