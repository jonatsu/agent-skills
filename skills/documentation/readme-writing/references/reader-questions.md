# The Reader Questions

Rules for what a README says and in what order. A stranger who has not yet decided to care judges the page in about ten
seconds.

## Contents

- [The Five Questions](#the-five-questions)
- [Answer Question 1 in the First Five Lines](#answer-question-1-in-the-first-five-lines)
- [Position the Project](#position-the-project)
- [Show It Working Before Asking for Anything](#show-it-working-before-asking-for-anything)
- [State Status and Limits](#state-status-and-limits)
- [Cut Hard](#cut-hard)
- [Humor Is Allowed, in Exactly One Place](#humor-is-allowed-in-exactly-one-place)

## The Five Questions

A stranger works through these questions in order and leaves at the first one that goes unanswered.

1. **What is this?** One sentence, concrete and literal. They should be able to repeat it to a colleague.
2. **Is it for me?** Who it serves, what problem it solves, and, the part most READMEs skip, what it does not do and who
   should use something else.
3. **Does it actually work?** Evidence before claims: output, a screenshot, a real example with a real result.
4. **How do I start?** The shortest path from nothing to a working result.
5. **Where do I go next?** Pointers onward. Where readers will get stuck, order the pointers by how fast they resolve:
   in-tool help, a diagnostic command, the FAQ, issue search, then a human. "See the docs" is the weakest version.

Order sections by these questions, not by convention. Any candidate section maps to one of the five or gets cut. This
is cognitive funneling: widest and most disqualifying information first, narrowing to detail only a committed reader
reaches. Three consequences are commonly got wrong:

- **Question 3 comes before question 4.** A reader who is not yet convinced will not run your install command. Show the
  thing working, then tell them how to get it. For a library, the usage example therefore sits above the install block.
- **Question 2 requires a limit.** A front door that claims no boundary reads as marketing. A reader who finds the
  boundary after installing is angrier than one who was told. Naming the alternatives and who each suits costs nothing.
- **Where the project resembles something the reader already has, say the reader's objection out loud.** State it
  verbatim, _"But doesn't X already do this?"_, then answer it with a concrete scenario.

A released project has a sixth reader the five questions miss: the returning user, asking _what changed for me_. They
look in the README, not the changelog. Where a version boundary breaks something, keep the migration note here and link
the changelog.

## Answer Question 1 in the First Five Lines

Write the opening last, once you know what the project is, and hold it to three rules:

- **A title, then one sentence.** The sentence names what the thing is and what it is for, in the reader's vocabulary
  rather than the implementation's.
- **The point first.** Do not open on the problem domain's history, "In today's world", or the project name restated as
  a definition.
- **Words the reader already knows.** A term the reader must know to parse the first sentence has cost you the reader.
  Define or link every unusual term in it.

Test the opening by deleting everything after the first five lines. Could a stranger say what the project is and
whether it is for them? If not, the opening is not carrying its weight, whatever follows. A badge wall, a screen-sized
logo, or a sentence that only a current user can parse fails this test.

## Position the Project

Before you write the opening, draft three candidate one-liners on different axes:

- what it does mechanically;
- what problem it removes;
- what it lets you stop using.

Give each its trade-off and a recommendation. The one-liner then propagates into the repository description, the
registry page, and every link unfurl, so a vague one costs you in four places. Ask which alternatives readers already
know and what those do better. When the maintainer cannot name any, say that the README cannot yet differentiate, and
write the section from the repository's own evidence: a benchmark script, a dependency count, a supported-platform
difference, a design trade-off taken on purpose.

## Show It Working Before Asking for Anything

Concrete evidence answers question 3, and no amount of description substitutes.

- A short, real, copy-pasteable example with its actual output.
- A screenshot, terminal recording, or diagram where the result is visual, with alt text stating what it shows. Never
  let it carry a command or fact that appears nowhere in text.
- Real values, not `foo` and `bar`. Invented placeholder data reads as a project nobody has run.
- A sourced figure for any claim of popularity, speed, or adoption. Give the number and its source, or cut the claim.
  "Trusted by thousands" and "blazing fast" are claims a stranger cannot check.

Keep it minimal: strip setup that does not affect the result. One example that runs beats three that illustrate.

**Frame every code block.** Each snippet carries a sentence saying what it does and why the reader runs it now, or a
bold one-line label above it. The label form lets a skimmer read only the bold lines and still follow the sequence.

**Surface a blocking prerequisite before the reader spends effort.** Anything that can stop them (a platform
requirement, an account, a cost, a runtime version) belongs above the first instruction, not inside the setup section
where they find it half-committed. The install section covers every install route and gives a minimum runtime version
rather than an exact one. Add a verification step, such as printing the installed version, so a silent failure becomes
a visible one.

Show only output you have verified. If you cannot run the command, say so and leave the example unpadded.

## State Status and Limits

Say whether the project is experimental, actively maintained, stable and feature-frozen, or looking for maintainers, in
a line the reader finds without opening the commit history. Match it to the facts: four months of internal use is
"used internally for four months", not "production ready". Never write "production ready", "battle-tested", or a user
count you did not get from the user, because one glance at the commit history disproves it.

State the limits that decide fit: input the tool cannot read, platforms it does not support, a mode it lacks. When the
licence restricts use, such as a network-copyleft or commercial-exception licence, state that restriction in the opening
section or the status line, because it disqualifies fastest and a reader who deploys first and learns later is the
costliest. The licence itself still ends as a one-line pointer to `LICENSE`. An internal README states its owner and
on-call contact instead of a licence, and a configuration README states when it was last reviewed.

## Cut Hard

Common sections that usually answer nothing, and what to do instead:

| Section | Verdict |
| -- | -- |
| Contributing, Changelog | One-line pointer to the file. The prose belongs in `CONTRIBUTING.md` and `CHANGELOG.md`. |
| License | One line naming the licence and linking `LICENSE`. Never the text. |
| Features, as a bullet list of nouns | Fold into question 2, or show it in the example instead. |
| Roadmap, Acknowledgements, Author | Only where a reader's decision depends on it. |
| Full API reference, configuration tables | Link a docs page or generated reference. |
| CLI options, as a Markdown table | Use a fenced block mirroring real `--help` output; it cannot drift from the binary. |
| Code of conduct, security policy, support policy | Their own files, which the code host surfaces when they matter. |

Relocate overflow, never delete it: anything that outgrew a screen moves to a linked document and leaves a one-line
pointer behind. The licence file must still ship inside the repository, because an organization-level default is not
enough. A front door that links out is doing its job, and every line a reader must scan past to reach question 4 is a
cost. Length itself is not the defect. Undirected length is, and a section count that matches the project's real
concerns is fine, so a four-section README for a single-purpose project is complete.

## Humor Is Allowed, in Exactly One Place

Personality is not a cost. A joke lives in the motivating sentence before an instruction. It never lives inside a
bullet, a step, a table cell, or any sentence the reader must act on correctly. Keep every section a reader consults
under pressure dry: prerequisites, install, troubleshooting. Follow each joke with the dry specification it introduces,
which keeps the humor from costing credibility. A joke inside an instruction creates real ambiguity about whether the
step is optional, and an in-joke is safe only where the audience's shared knowledge is safe to assume.
