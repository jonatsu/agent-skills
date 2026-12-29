# Testing Agent Skills and Finding Cases

How can the tests of skills show whether a skill helps, and which open material can the eval cases reuse?

- [testing-skills.md](testing-skills.md): proposed changes to the testing advice, the cases, and the runner, with the
  evidence for each, and notes on every source.
- [our-cases.md](our-cases.md): which of the cases in this repository to reuse, rewrite, or drop.
- [reusable-material.md](reusable-material.md): candidates with their licences, what was rejected, and which searches
  found nothing.

The answer in short: a case is useful only when a run without the skill misses something, so grade the step that the
skill adds. No open set of realistic requests with known good results was found. The best sources give patterns for
writing cases.

Three papers on graders are still unread and matter before a grader check is designed: arXiv 2608.27487, 2609.33295, and
2611.28706. The model providers' terms on generated text are unread too, and matter before any such text is copied.
