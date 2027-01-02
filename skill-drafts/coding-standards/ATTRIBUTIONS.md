# Attributions

- Author: Joonas Onatsu
- License: `MIT`

## Third-party Sources

### Addy Osmani: agent-skills

- Source: <https://github.com/addyosmani/agent-skills>, the skill `code-review-and-quality`
- License: `MIT`
- Version: `abeb209c43eb9fff62ab078d48c16d8d11d6257c`

The skill supplied three ideas in `SKILL.md`: a refactoring that only moves complexity is no improvement, a special case
does not belong in code that has nothing to do with it, and each structural problem is named with its usual remedy.
Nothing was copied.

### nguyenhuuca: assessment

- Source: <https://github.com/nguyenhuuca/assessment>, `docs/claude/rules/code-quality.md`
- License: `LicenseRef-No-License`
- Version: `9a34e179849504db74bfc4015ff36fe20125c1c4`

The repository declares no license, so all rights remain with its author. The rule file supplied the selection of SOLID,
performance, and pre-commit items, and the separation of refactoring from optimization in `SKILL.md`. Nothing was
copied.

### vitalykovalgit: Sencilla

- Source: <https://github.com/vitalykovalgit/Sencilla>, `promts/claude/rules/self-explanatory-code-commenting.md`
- License: `LicenseRef-No-License`
- Version: `5bed4a03a28becbbef86efe2790fa9483f18685d`

The repository README names MIT but ships no license file, so no license is established. The rule file supplied the
structure of paired good and bad comment examples, the annotation vocabulary, and the comment anti-patterns in
`references/comments.md`. Nothing was copied.

### steeef: dotfiles

- Source: <https://github.com/steeef/dotfiles>, `nix/home/claude/rules/comments.md`
- License: `LicenseRef-No-License`
- Version: `9e05ad1a4811b9d7730a6bfe96cca92a1d7b494d`

The repository declares no license, so all rights remain with its author. The rule file supplied the guidance to keep
comments short in `SKILL.md`, and the cleanup of old files in `references/comments.md`. Nothing was copied.

### Sam McDavid: dotfiles

- Source: <https://github.com/samcdavid/dotfiles>, `claude/rules/comment-style.md`
- License: `LicenseRef-No-License`
- Version: `d5474888639bfcabd45cf2362b2e91fc1890cad7`

The repository declares no license, so all rights remain with its author. The rule file supplied the why-versus-how
framing and the rule to rename instead of commenting. Nothing was copied.

### Affaan Mustafa: ECC

- Source: <https://github.com/affaan-m/ECC>, `skills/coding-standards/SKILL.md`
- License: `MIT`
- Version: `d29cf651c795869f733669c33e3d33dfd8307d10`

The skill supplied the subjects of the formatting guidance, the rule on escapes from the type system, the warning
against premature optimization, and two items of the performance list: asynchronous calls that run one after another,
and fetching more than is used. Nothing was copied.

### Miqdad Badjuber: antislop `antislop-code` skill

- Source: <https://github.com/miqdadbadjuber/anti-slop>, `skills/antislop-code/`
- License: `MIT`
- Version: `44b3547ed6d6f21eed777271602da113efc53c94`

The skill supplied four ideas for the comment rules: a doc-comment says only what the signature cannot, keeping a
comment and its length are separate tests, a label survives only with a checkable fact, and numbered step comments
point to functions waiting to be extracted. Nothing was copied.

### FerroxLabs: wayland `clean-code` skill

- Source: <https://github.com/FerroxLabs/wayland>,
  `src/process/resources/skills-library/bodies/skills/software-engineering/clean-code/SKILL.md`
- License: `AGPL-3.0-or-later`
- Version: `4c030c7b01c241df7b6e3535635a970f10d781af`

The repository's `package.json` declares the licence, and the file's frontmatter claims Apache-2.0. The skill supplied
four ideas: positive booleans, replacing noise words, one level of abstraction per function, and separating commands
from queries. Nothing was copied.

### Alexis King: Parse, don't validate

- Source: <https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/>
- License: `LicenseRef-No-License`
- Version: 2019-11-05

The post declares no license, so all rights remain with its author. It supplied the rule to parse input where it enters
the program into types that the rest of the code trusts. Nothing was copied.

### Jim Shore: Fail Fast

- Source: <https://martinfowler.com/ieeeSoftware/failFast.pdf>
- License: `LicenseRef-Proprietary`
- Version: IEEE Software, vol. 21, no. 5, 2004

The article is copyrighted by IEEE. It supplied the rule to refuse bad input at once with a clear message, and the line
between such loud checks and tests. Nothing was copied.

### Oracle: Programming With Assertions

- Source: <https://docs.oracle.com/javase/8/docs/technotes/guides/language/assert.html>
- License: `LicenseRef-Proprietary`
- Version: Java SE 8

The guide is copyrighted by Oracle. It supplied the rule to keep assertions for states that the code itself rules out,
and never to check outside data with them, because assertions can be disabled. Nothing was copied.

### Titus Winters, Tom Manshreck, and Hyrum Wright: Software Engineering at Google

- Source: <https://abseil.io/resources/swe-book>, chapter 12, "Unit Testing"
- License: `CC-BY-NC-ND-4.0`
- Version: first edition, O'Reilly, 2020

The chapter supplied the rule that a bug fix includes the test case that was missing. It formerly supplied the rule to
test behavior; the current skill carries none of that rule. Nothing was copied.

### Kent Beck: answer on how much to test

- Source: <https://stackoverflow.com/a/153565>
- License: `CC-BY-SA-2.5`
- Version: 2008-09-30

The answer formerly supplied the aim of testing for confidence rather than coverage; the current skill carries none of
it. Nothing was copied.

### Kent Beck: Canon TDD

- Source: <https://tidyfirst.substack.com/p/canon-tdd>
- License: `LicenseRef-No-License`
- Version: 2023-12-11

The post declares no license, so all rights remain with its author. It formerly supplied the point that writing a test
first decides when a test is written, not whether it is worth writing; the current skill carries none of it. Nothing was
copied.

### Koen Claessen and John Hughes: QuickCheck

- Source: <https://www.cs.tufts.edu/~nr/cs257/archive/john-hughes/quick.pdf>
- License: `LicenseRef-Proprietary`
- Version: ICFP 2000

The paper is copyrighted by ACM. It formerly supplied property-based testing, in which generated inputs are checked
against a stated property; the current skill carries none of it. Nothing was copied.
