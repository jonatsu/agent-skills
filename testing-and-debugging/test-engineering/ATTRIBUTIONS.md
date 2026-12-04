# Attributions

- Author: Joonas Onatsu
- License: `MIT`

## Third-party Sources

### Douglas Urrea Ocampo: test-automation-skills-agents

- Source: <https://github.com/fugazi/test-automation-skills-agents>, `references/testing-anti-patterns.md` and
  `skills/qa-manual-istqb/`
- License: `MIT`
- Version: `db514b5536e1621cded9dee3e430c9ddd72d5913`

The anti-patterns reference supplied rules on testing owned behavior, meaningful response assertions,
condition-based synchronization, contract-focused tests, and running where the suite is judged. The ISTQB skill
supplied the chartered exploratory-testing format. Nothing was copied.

### Sarath Somana: tech-skills `test-engineer` skill

- Source: <https://github.com/sarathsomana/tech-skills>, `skills/test-engineer/`
- License: `MIT`
- Version: `3595ee021eafceaff0a0e8678306721a073a1c2c`

The skill supplied the exit-status rule and bounded rerun escalation. Nothing was copied.

### 0King0P: Claude-Skills `test-engineer` skill

- Source: <https://github.com/0King0P/Claude-Skills>, `test-engineer/SKILL.md`
- License: `LicenseRef-No-License`
- Version: `9e83f7e3b3586557e44f90bde7d54c6537448cb8`

The repository declares no license, so all rights remain with its author. The skill supplied the
tautological-assertion anti-pattern. Nothing was copied.

### grasberg: sofia-workspace `test-engineer` skill

- Source: <https://github.com/grasberg/sofia-workspace>, `skills/test-engineer/SKILL.md`
- License: `LicenseRef-No-License`
- Version: `d5f9553305d1397cdec69d1e098edd43dd88fe2b`

The repository declares no license, so all rights remain with its author. The skill supplied the
tautological-assertion anti-pattern. Nothing was copied.

### kui04: nix-config `test-engineer` skill

- Source: <https://github.com/kui04/nix-config>, `users/.config/pi/skills/test-engineer/`
- License: `LicenseRef-No-License`
- Version: `e8e5396334d5c559fc82aa684d366df927224b14`

The repository declares no license, so all rights remain with its author. The skill supplied stale-expectation
triage and the framework-identification gate. Nothing was copied.

### Titus Winters, Tom Manshreck, and Hyrum Wright: Software Engineering at Google

- Source: <https://abseil.io/resources/swe-book>, chapters 11, "Testing Overview", and 12, "Unit Testing"
- License: `CC-BY-NC-ND-4.0`
- Version: first edition, O'Reilly, 2020

Chapter 11 supplied the test-size axis used in `references/test-strategy.md`. Chapter 12 supplied the rule against
one test per function. Nothing was copied.

### Jim Shore: Fail Fast

- Source: <https://martinfowler.com/ieeeSoftware/failFast.pdf>
- License: `LicenseRef-Proprietary`
- Version: IEEE Software, vol. 21, no. 5, 2004

The article is copyrighted by IEEE. It supplied failing fast at the boundary. Letting that check replace tests of
input variations is this repository's rule. Nothing was copied.

### Koen Claessen and John Hughes: QuickCheck

- Source: <https://www.cs.tufts.edu/~nr/cs257/archive/john-hughes/quick.pdf>
- License: `LicenseRef-Proprietary`
- Version: ICFP 2000

The paper is copyrighted by ACM. It supplied property-based testing: generated inputs checked against a stated
property. Preferring one such test over many examples is this repository's rule. Nothing was copied.
