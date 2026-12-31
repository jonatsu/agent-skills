---
name: accessibility-engineering
description: Design, build, evaluate, review, and fix interfaces for accessibility against WCAG 2.2, by default at Level AA, for web content and native apps, with EN 301 549 for non-web software, documents, and hardware such as kiosks. Use when designing or building a page, app, component, or device so it is accessible from the start; when checking whether one meets WCAG or accessibility requirements; when fixing barriers for keyboard, screen reader, or cognitive and learning disability users; or when preparing an accessibility statement or planning accessibility testing. Use usability-engineering for general ease of use and cli-ux-design for command-line tools.
license: MIT
metadata:
  author: Joonas Onatsu
---

# Accessibility Engineering

Make interfaces usable by disabled people, and judge them against the requirements that define that. Judge web
content and native apps against the Web Content Accessibility Guidelines (WCAG) 2.2. Judge other software,
documents, and hardware against EN 301 549. The default target is WCAG 2.2 Level AA, which means every Level A
and AA success criterion. Use Level AAA only when the user names it, because W3C does not recommend AAA as a
general policy.

## Which Guidance Applies

When a skill exists for the medium, load it as well, because its conventions are more specific. For a
command-line tool, load `cli-ux-design`. Its conventions include colour that never carries meaning alone, output
that works without a terminal, and no animation in a pipe. General ease of use belongs to `usability-engineering`.

When the user names a law or a contract, check which WCAG version and level it cites before you judge. When the subject
is not a web page, such as a native app, a document, or a device, read
[references/standards.md](references/standards.md) for how EN 301 549 applies WCAG beyond the web. It also holds the
versions the main regulations cite.

When the users include people with cognitive or learning disabilities, or the user asks about them, read
[references/cognitive.md](references/cognitive.md). Most of its guidance goes beyond Level AA, so report a
missing pattern as a recommendation, not a failure.

## Fit the Evaluation to the Request

An evaluation takes one of two depths. Design, review, and fix work keep to their own scope, set in
[Modes](#modes).

- **Quick check.** The user asks for a brief look, such as a quick or rough check, or names one component. Report the
  verdict, the barriers you find, and the next checks that would confirm them, in under 300 words. A quick check never
  supports a conformance claim, so say so.
- **Full evaluation.** Every other evaluation request. Cover every criterion at the target level for the pages, screens,
  or processes in scope, sampled and scoped by the WCAG-EM method in
  [references/conformance.md](references/conformance.md#full-evaluation-wcag-em-20), which also says when the evaluation
  is done. Use the full report shape.

## Rules for Every Mode

### Claim Conformance Only From a Full Evaluation

Conformance belongs to full pages and complete processes, never to a component or a code reading. A page
conforms only when it meets all five WCAG conformance requirements. A checkout or sign-up flow conforms only
when every page in it does. For a document or software, the unit is the whole document or the whole program.
Reading the source, or a clean automated scan, cannot show conformance, because many criteria need human
judgement and testing with assistive technology.

- When you find a failure, state that the page does not conform at the target level. List the failures.
- When you find none, say what you checked and what still needs checking. Never write "conforms" or
  "compliant" on that evidence.
- WCAG allows a statement of partial conformance only for third-party content the author does not control,
  or for languages without accessibility support. A page with its own failures does not partially conform; it
  does not conform.

[references/conformance.md](references/conformance.md) holds the five requirements, what a claim must contain,
and the method for a full evaluation.

### Read Each Criterion Exactly

Judge a finding by the criterion's normative text, at its stated level. The Understanding and Techniques
documents are informative: a technique is one way to pass, and a failure example is not an automatic fail.
Cite each finding by number, name, and level, such as "1.4.3 Contrast (Minimum), AA". Where a case is
borderline, say so and give both readings. Check thresholds and new criteria in
[references/wcag-22.md](references/wcag-22.md) before you cite them, because several are commonly misquoted.

### Measure Contrast

Compute every contrast ratio before you state or rely on one. Grey pairs look stronger than they measure, so a
ratio judged by eye is a guess.
Run the bundled script from the project root, where `<skill-dir>` is this skill's folder.

```sh
python3 "<skill-dir>/scripts/contrast.py" FOREGROUND BACKGROUND [BACKGROUND ...]
```

For text over an image or a gradient, pass each colour the text crosses as another background; the worst ratio
decides. The script composites a translucent foreground and prints a verdict for each threshold. Without Python,
apply the formula in [references/wcag-22.md](references/wcag-22.md).

### Fix With Native Elements First

Use the native element with the needed role and keyboard behaviour, such as `button`, `a href`, `input`,
`select`, or `details`. Add ARIA only where no native element exists, and then supply every behaviour the role
promises. An ARIA role changes what assistive technology announces, not how the control works. A link goes
somewhere and a button does something, so an action such as signing out is a button. Keep every focusable
element exposed to assistive technology: never put `aria-hidden="true"` or `role="presentation"` on one. Site
navigation is a disclosure, a button that shows a list of links, not an ARIA `menu`.

### Name the Tests That Confirm It

Reading code and running scanners predicts barriers; testing confirms them. Every report, including a quick
check and a fix, names the tests still needed:

- keyboard only, with focus visible at every step;
- a screen reader with its usual browser, such as NVDA or JAWS with Chrome, and VoiceOver with Safari;
- zoom to 200 percent, and reflow at 320 CSS pixels wide;
- testing with disabled users, for any interface the public uses.

Name only the tests that apply to the medium. [references/testing.md](references/testing.md) holds the manual
checks, what automated tools can and cannot find, and how to involve users.

## Modes

- **Design**: before the interface exists, or while it is built. Work through these steps in order, and record
  how the design meets each at the target level:

  1. **Ways of use.** Sight, hearing, touch, speech, a keyboard, a switch, or a screen reader.
  2. **Structure.** Native elements first, as [Fix With Native Elements First](#fix-with-native-elements-first)
     says, then headings, a page title, and the page language (1.3.1, 2.4.2, 2.4.6, 3.1.1, 4.1.2). Navigation,
     the names of repeated components, and the help mechanism keep their order, wording, and place across pages
     (3.2.3, 3.2.4, 3.2.6).
  3. **Operation.** Every function works by keyboard, in a logical focus order. Focus stays visible and
     uncovered. Dragging has a single-pointer alternative, and targets are at least 24 by 24 CSS pixels
     (2.1.1, 2.4.3, 2.4.7, 2.4.11, 2.5.7, 2.5.8). When content changes, move focus to where the user acts next.
     Move it into a dialog when it opens, and back to its trigger when it closes. Move it to the new heading
     after a route or step change, and to the error summary after a failed submission. Announce content that
     arrives without the user's action through a status message instead.
  4. **Presentation.** Text contrast is at least 4.5:1, or 3:1 for large text and for controls. Colour is never
     the only cue, and the layout reflows at 320 CSS pixels (1.4.1, 1.4.3, 1.4.10, 1.4.11). Check contrast and
     focus in every theme the interface ships, such as light, dark, and high contrast.
  5. **Input and errors.** Each label is visible and matches the accessible name, and a field that collects the
     user's own data carries its `autocomplete` purpose. Errors are named in text with a suggestion. A legal,
     financial, or data-changing submission can be reversed, checked, or confirmed. Nothing asks for data twice,
     and sign-in needs no memory test (1.3.5, 2.5.3, 3.3.1, 3.3.2, 3.3.3, 3.3.4, 3.3.7, 3.3.8).
  6. **Media and change.** Images and media have text alternatives, captions, and audio description. Status
     messages are announced, and time limits and motion stay under the user's control (1.1.1, 1.2.2, 1.2.5,
     2.2.1, 2.2.2, 4.1.3). Honour the platform's reduced-motion setting for animation an interaction triggers;
     below AAA, report its absence as a recommendation, not a failure.
  7. **Test plan**, from [Name the Tests That Confirm It](#name-the-tests-that-confirm-it).

  For hardware or other non-web software, map each step to its EN 301 549 clause with
  [references/standards.md](references/standards.md). The design is done when every step holds a decision, or
  an open question with a recommendation.

- **Evaluate**: an existing page, app, document, or device. Work at the depth set in [Fit the Evaluation to the
  Request](#fit-the-evaluation-to-the-request), and report in the shape below.

- **Review**: a proposed or recent change. Check what changed and what it touches, at the target level, and
  that no barrier came back. Report in the shape below.

- **Fix**: change the code by the rules above. The fix is done when each change has its criterion checked as far as the
  code and the bundled script allow (a contrast run for colours, a focus-order read for markup), and the report lists
  what that check could not confirm, the barriers that remain, and the tests.

## Rate Severity by Consequence

Rate each finding by who it blocks and how badly, and state that consequence in words:

| Severity | Meaning |
| -- | -- |
| Blocker | Some users cannot complete the task at all |
| Major | The task is possible only with great effort or outside help |
| Minor | The task works, with avoidable difficulty |

The criterion's level states the requirement, and the severity states its consequence; report both. Use words,
not a score, a grade, or a percentage of criteria met, because those claim a measurement nobody made.

## Report Shape

An evaluation or a review reports in these parts:

1. **Verdict**: `Ready`, `Ready after changes`, or `Not ready`, then one sentence in WCAG's terms, such as "does
   not conform to WCAG 2.2 AA; fix F1 first". One failure at the target level makes the sentence "does not
   conform". Without a full evaluation, the sentence says what was checked, never "conforms".
2. **Scope**: the target version and level, what you examined, and how: source reading, a scan, or testing.
3. **Findings**, tagged `F1`, `F2`, and so on, ordered by tier, then by severity. Give each one in six parts:
   - where it occurs;
   - who it blocks, and how;
   - the criterion by number, name, and level;
   - the severity, with its consequence;
   - the tier;
   - a concrete fix.
4. **Unverified**: barriers that reading or a scan suggests but cannot confirm, each with the test that would.
5. **Next checks**: the tests from [Name the Tests That Confirm It](#name-the-tests-that-confirm-it), then the
   reviews to run next.
6. **What holds**, only when a specific accessible pattern should survive a revision: at most two sentences, with
   its location.

Give each finding a tier. A failure of a criterion at the target level is **Must fix**, whatever its severity, because
the interface cannot conform while it stands. A barrier outside the target level is **Should fix** when it is a blocker
or major, and **Consider** when it is minor; report at most five Consider findings, and say how many you left out. The
verdict is `Ready` only when no Must fix finding is open, `Ready after changes` when the listed fixes need no redesign,
and `Not ready` when they do. When the report is saved in the repository, put it in
`<reviews-folder>/YYYY-MM-DD-<subject>.md`, where `<reviews-folder>` is the repository's own home for reviews
(`docs/reviews/` when it has none), never with research notes.

## Attributions

See [ATTRIBUTIONS.md](ATTRIBUTIONS.md) for the sources this skill is based on.
