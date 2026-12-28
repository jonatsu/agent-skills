# Audit Checks

The checks behind a critique, and the cold-reader test that proves whether the README works. Judge the README as it
stands before you propose a rewrite. Attach the evidence that decided each check: a line number, a quoted sentence, or
the output of a command you ran. A check with no evidence is an opinion, and the user may reject it.

## Contents

- [Declare the Audience](#declare-the-audience)
- [Must Fix Checks](#must-fix-checks)
- [Should Fix Checks](#should-fix-checks)
- [The Cold-Reader Test](#the-cold-reader-test)
- [Example Report](#example-report)

## Declare the Audience

Name the audience in the report's Scope: a solo developer who decides alone, a company where someone else approves the
licence and the security posture, a new teammate, or future you. Several checks resolve differently by audience, and a
critique with no declared audience cannot be checked by anyone else. The optimization for one audience can degrade
another: a hobbyist bounces off a wall of compliance badges, and a procurement reader distrusts a page with no
security or support pointer.

## Must Fix Checks

Each is pass or fail. A failure means the README is not fit to publish, whatever the rest says.

- **Identity in the first lines.** The project name and one sentence saying what it is come before anything a reader
  must scroll past, and every unusual term in it is defined or linked. Fail when the first thing under the title is a
  badge wall, a screen-sized logo, or a sentence only a current user can parse.
- **The first command runs.** Run the documented install command and the first usage example exactly as written, in a
  clean environment. Fail on an undocumented prerequisite, a command that errors, or output that contradicts the README.
  This check catches the most real damage, because a reader who hits a broken install leaves and files no issue. When
  you cannot run commands, report it under Unverified and never as passed.
- **Every claim is verifiable.** Check each command, flag, default, variable, key, endpoint, symbol, path, version
  requirement, and behavioural verb against its source of truth. Fail on a flag the parser lacks, a signature that does
  not match, or a performance, compatibility, or scale claim with no benchmark, CI matrix, or changelog entry behind it.
  Report the count of unverifiable claims on its own line, because maintainers dispute it most often.
- **Status is honest.** A reader can tell whether the project is experimental, maintained, frozen, or seeking a new
  maintainer. For an internal repository this is the owner and on-call contact, and for a configuration directory the
  last-reviewed date. Fail when the README implies more stability than the project has.
- **The licence is reachable and restrictions are visible.** For a public project, the README names the licence and
  links `LICENSE`. Fail when a reader must guess, and fail harder when the licence restricts use and the restriction
  surfaces only at the bottom. A project with no licence file and no intent to publish needs no licence line.
- **No placeholder or invented fact remains.** The audit script lists leftover `{{PLACEHOLDER}}`, `TODO`, and similar
  text. An invented contact, command, or number is a Must fix whether or not it is a placeholder.

## Should Fix Checks

- **Differentiation and limits.** The README says why to choose this over the obvious alternative, in the project's own
  words and without disparaging anyone, and says what it does not do. A concrete axis (a benchmark, a dependency
  count, a platform difference, a trade-off taken on purpose) beats "simple and fast".
- **Time to a copyable command.** A command the reader can paste appears within roughly the first screen. No code
  block at all is a failure.
- **A runnable example with its output.** The example is real code a reader could execute, and it shows the output or
  the effect. A bare list of function signatures is reference material, not usage. An example that also exists as a
  file in the repository is stronger.
- **Funnel order.** Sections run from the one that disqualifies fastest to the one only a committed reader needs:
  identity, differentiation, usage, install, detail, background. A reader can stop at any point without having missed
  something that would have changed the decision.
- **Badge discipline.** Each badge is an assessment signal that answers a reader question, with at most five.
- **Nothing critical trapped in an image.** Every image has alt text, and no command or decision-relevant fact exists
  only in a screenshot or animation.
- **Links resolve everywhere.** Relative links resolve from the README's directory on the default branch, and the page
  still reads correctly on the registry page. The audit script finds broken relative links, but only a look at the
  registry render settles that target.
- **Overflow lives elsewhere.** Reference material, tutorials, configuration tables, and community files are linked,
  not inlined. A section count well above what the project's concerns need is a question to answer, not a verdict.
- **One rendered README.** The audit script names a shadowed copy.

## The Cold-Reader Test

The checks are a proxy for the outcome, and this test measures the outcome. Give the README to a reader who has never
seen the project, such as a person if the user can find one, or otherwise a fresh agent session with no repository
context. Allow 60 seconds from the top, with no scrolling past the first screen more than once. Ask five questions:

1. What is this?
2. Why would I use it instead of the alternative I already know?
3. Does it fit my language, platform, and licence constraints?
4. What is the first command I would run?
5. Is this project alive?

The README passes when all five answers are right. The window, the questions, and the bar are this skill's own working
defaults, not a published protocol, so move them with the user for a stated reason and record the reason. Report which
questions failed. Each failure points at a check: a wrong answer to question 1 points at the identity check, to
question 2 at differentiation, to question 3 at the limits and the licence, to question 4 at time to a copyable command,
and to question 5 at status. Report an unrun test under Next checks.

A structural README scorer or the code host's community-standards view is a hygiene baseline. It measures form, not
whether a reader was persuaded, so a high score is compatible with a README nobody understands.

## Example Report

```text
Verdict: Not ready. A visitor cannot tell whether the install works or why to pick this over the tool they have.
Scope: README.md at <commit>, judged against the CLI template for a solo-developer audience, by reading, the audit
  script, and no install run (no shell). Sections: Intro (Q1), Install (Q4), Features (none), License (Q2).
F1 Must fix, Install: the documented command needs Node 20 and says nothing about the version. Evidence: package.json
  "engines". Fix: add the requirement above the command and a verification step.
F2 Must fix, Features: "handles 10k req/s" has no benchmark in the repository. Fix: cut it or link the script.
F3 Should fix, Features: restates the intro and answers no question. Fix: replace it with a "why this over X" paragraph.
Unverified: the install command (no shell here). Check: run it in a clean container and paste the output.
Next checks: the cold-reader test; documentation-architecture's truth audit of the docs set.
```
