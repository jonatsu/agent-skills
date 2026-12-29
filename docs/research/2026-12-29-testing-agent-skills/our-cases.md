# Which of Our Own Cases Are Worth Reusing

A survey of the case files under `skills/**/evals/` on 2026-12-29: 44 files, 371 cases, 132 of them with a fixture. The
verdicts are judgements from the recorded results, and most results rest on one run for each version and model. Scores
read "without the skill -> with the skill", and "arm" means one of the two. A case that passes without the skill too
can't show whether the skill helps.

| Set (cases) | Tests | Run without the skill | Requests read as | Verdict |
| -- | -- | -- | -- | -- |
| `docs-code-sample-standards` (6 + 12 loading) | both | 22 -> 37.5 of 48; routing 6/6 | person, detailed | reuse; `go-examples-without-output-marker` rewrite (4 -> 4.5) |
| `writing-readmes` (8 + 12) | both | 28.5 -> 42 of 47 | person | reuse; `readme-from-maintainer-facts`, `config-repo-readme` near ceiling |
| `writing-changelogs` (10 + 10) | both | 25.5 -> 33 of 40 | person | reuse `net-diff`; drop or rewrite `common-changelog-section`, `dated-changelog`, `enterprise-advisory` (even or near full) |
| `writing-developer-quickstarts` (4 + 18) | both | 22 -> 24.5 of 32; round two 6 -> 12 of 18 on the audit | person | reuse audit case and routing; rewrite the even ones |
| `plantuml-diagrams` (5) | result | 28 -> 40.5 of 50 | person | reuse; drop `boot-slot-state-machine` (11 -> 11.5 of 12) |
| `diagram-design` (7 + 9) | both | 26.5 -> 36 of 50; loading 33 runs | person | mixed: `no-diagram-needed` 0 -> 0, rewrite; `mermaid-still-fits` keep as control |
| `svg-diagrams` (12) | result | first 4: 27.5 -> 33.5 of 42; later 8 compared old and new text only | person | reuse `repair-drawing` (7 -> 12 of 12); drop 2 ceiling cases; screen the 8 |
| `mermaid-diagrams` (9), `drawio-diagrams` (2) | result | old against trimmed text only (24/25 both); drawio not recorded | person | screen first |
| `project-quality` (8 + 5) | both | `set-bar-new-project` 2-2.5 -> 7 of 7; others even or small | person | reuse bar case; drop `fix-approved-findings`, `bar-for-goals-session` |
| `defining-goals` (14) | result | first 7: 0.79/0.82 -> 0.97/0.96; last 7 not recorded | person | rewrite toward the added steps (who decides, one question, placement) |
| `idea-brainstorming` (17) | result | 0.81-0.91 -> 0.93-1.00 | person | mixed: reuse composition and multi-outcome cases |
| `technical-design` (21) | result | 0.79-0.94 -> 0.91-0.97; `small-change-arc42` has a stale outcome | mixed, many formal | rewrite; reuse `no-spec-design-grows-large` |
| `implementation-planning` (20) | result | 0.71-0.83 -> 0.97-0.99; `10-compatible-migration` defective | mixed, "supplied with this request" | reuse gap and review-gate cases; rewrite wording |
| `writing-specs` (18) | result | no (old against new text) | mixed | screen first |
| `conformance-review` (15), `plan-review` (1), `architecture-review` (1) | result | no (old against new text) | test-like, abstract | rewrite with real diffs |
| `test-engineering` (2 + 7) | both | behaviour: old against new; loading decided by a rule, 3/18 -> 13/18 | person | reuse loading; screen behaviour |
| `autopilot-run` (1) | result | no (old 7/15 -> new 15/15) | person | reuse, after a no-skill screen |
| `cli-ui-ux` (6) | result | fails in `r2` (H3, H2/H4 Sonnet), `r4` (J6 both), `r1` (G4), `r3` (I5 Sonnet); `r5` none; `r6` skill only | person | reuse `r1`, `r2`, `r4`; rewrite `r3`; drop `r5` |
| `usability-engineering` (8) | result | small misses (`u1`, `u3`, `u4` Sonnet); `u2`, `u6` none; `u7` not recorded | person | rewrite |
| `accessibility-engineering` (6) | result | small misses (`a1`, `a2` Sonnet, `a3`); `a4`, `a6` none | person | rewrite `a1`, `a3`; drop `a4`, `a6` |
| `c-cpp-style` (3), `c-cpp-testing` (2), `linux-kernel-development` (2) | result | 1 case each: 4/4 both, 4/4 both, 3/4 -> 4/4 | person | rewrite |
| `common-repo-documents` (2) | result | earlier form showed gains (landing row) | person, facts inline | reuse with a fixture |
| `repo-setup` (2), `documentation-architecture` (2) | result | not recorded (one layout case 2 of 5 both versions) | person | screen first |
| `writing-documentation` (4), `plain-language-writing` (3) | result | no (old against new, or not recorded) | person | screen first |
| `docs-structure-audit` (7 loading) | loading | not recorded | person | screen first |
| `context-compression` (6), `prompt-debugging` (7), `skill-forge` (21 + 16 + 20) | both | not recorded | test-like | rewrite |

## The most promising cases

Each with what to change first:

01. `fix-queue-order-and-leaked-key` (`docs-code-sample-standards`, 2.5 -> 7 of 8): move the findings and leaked key
    into a fixture repository.
02. `no-ci-tiers-and-never-run` (same, 3.5 -> 7.5 of 8): add a small snippet tree so the answer must classify real files.
03. `net-diff-and-unmeasured-number` (`writing-changelogs`, 4 -> 8 of 8): replace the pasted log with a repository
    holding the reverted and internal commits.
04. `monorepo-render-targets` (`writing-readmes`, 4 -> 8 of 8): add the monorepo as a fixture.
05. `claims-without-a-shell` (`writing-readmes`, 3.5 -> 6 of 6): keep, and state in the case that no shell is allowed.
06. `set-bar-new-project` (`project-quality`, 2-2.5 -> 7 of 7): keep, and check by code that no file is written before
    confirmation.
07. `r4-interrupt` (`cli-ui-ux`, J6 failed on both baselines): make J6 the headline outcome and drop outcomes that
    always pass.
08. `r2-published-output` (`cli-ui-ux`): grade only the compatibility step, meaning consumers found, break stated, and
    approval asked.
09. `render-locally` (`plantuml-diagrams`, 0 -> 4.5 of 8): check the public-server refusal by code, and give the run a
    renderer.
10. `07-requirements-with-design-gap` (`implementation-planning`): reword as a person would, and grade only the
    refusal to invent architecture.
11. `review-gates-and-required-practices` (same): shorten the request and let the fixture carry the rules.
12. `repair-drawing` (`svg-diagrams`, 7 -> 12 of 12): check text size and overflow with the skill-independent code.
13. `composable-branches` (`idea-brainstorming`, failed before the fix): make the shared purpose less obvious, and add
    a second turn.

## For testing `skill-writing` and `skill-review`

- `skill-forge` has the closest material: `behavior.json`, `review-quality.json` with its fixtures, and
  `activation.json`. No run without the skill is recorded, so screen them first.
- A review needs a control: a good skill that should pass. None was found that had been run that way.
- `prompt-debugging` and `context-compression` cover the repair and pruning of text for agents. Rewrite them so that the
  failing files come with the case.
- [The four versions of one skill and their grader](../../evaluations/2026-12-28-skill-detail-and-clean-runs/README.md)
  all scored 11 of 11, so they serve only to check a grader. The load test there is a ready probe for loading.
- Skill versions with a recorded difference make good subjects for a review: the diagram skills at commits `9947ae8` and
  `4037909`, and the description of `writing-developer-quickstarts` at `e1358e7` and `be39a12`.
