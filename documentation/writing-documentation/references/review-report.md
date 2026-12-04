# Review Report

Read this before reporting a review of a document. A review judges the document against the checks in `SKILL.md`'s
"Review and Finish" section and changes nothing. Report:

1. **Verdict**: `Ready`, `Ready after changes`, or `Not ready`, then one sentence saying whether the intended
   reader can understand or act on the document on the first pass. Any open Must fix finding rules out `Ready`.
   Use `Not ready` when the document needs another type, another reader, or a restructure.
2. **Scope**: the document and its revision, the reader and outcome judged against, the governing sources
   checked, and how: reading, running its commands, or a reader test.
3. **Findings**, most consequential first and structural before prose within a tier, each tagged `F1`, `F2`, and
   so on. Give each its tier, the passage, what is wrong and what it costs the reader, the evidence, and the fix
   as a concrete change.
   - **Must fix**: a reader who follows the document fails, is misled, or comes to harm. Examples are a wrong
     command or claim, a step hidden in a note, a missing or late warning, caveat, or prerequisite, and a failure
     the reader will meet with no recovery.
   - **Should fix**: the reader succeeds only with effort. Examples are a leaked type, an unexplained term, a heading
     that predicts nothing, noise, a sentence that breaks `plain-language-writing`'s rules, an accessibility gap, a
     copied hash or count that will go stale, a sentence saying what is not built yet, and a record nobody needed.
   - **Consider**: an optional improvement. Report at most five, and say how many you left out.
4. **Unverified**: each claim you could not check against its governing source, with the check that would settle
   it.
5. **Next checks**: the commands or reader tests still to run, and the reviews to run next.
6. **What holds**, only when something specific should survive a rewrite: at most two sentences, with its
   location.

A clean document gets the verdict, the scope, and the next checks.
