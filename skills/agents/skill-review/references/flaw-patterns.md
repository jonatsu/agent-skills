# Flaw patterns

These are common ways in which a skill leads an agent to a mistake. All examples are made up. "Fine" names what looks
similar but needs no change.

A pattern is a place to look, not a finding. It becomes a finding only if an agent would do something wrong, or if it
costs something. The questions in `SKILL.md` and these patterns are not complete, so also report any other mistake that
you can prove.

For example, this remark is no finding: "The section 'Odds and ends' should have a more serious title." The skill names
that section by its exact title where it is needed, so no agent goes wrong.

**Contents:** 1. Words and conditions; 2. Order and structure; 3. Decisions and actions; 4. Needs, facts, and
checks; 5. Description, scope, and length; 6. Flaws that a change creates.

## 1. Words and conditions

### A word that points to nothing clear

- **Look for:** "it", "this", "the file", "above", or "the list", where more than one thing fits, or none.
- **Bad:** "Compare the label with the catalogue. If it is wrong, correct it."
- **Good:** "Compare the label with the catalogue. If the label is wrong, correct the label."
- **Mistake:** the agent edits the catalogue.
- **Fine:** "it", if only one thing in the sentence before can be meant.

### Two names for one thing, or one name for two things

- **Look for:** near-synonyms that change between paragraphs, and placeholders that look like real names.
- **Bad:** "Weigh the parcel. Print the slip for the shipment, and run `track NUMBER`."
- **Good:** "Weigh the parcel. Print the label for the parcel, and run `track <parcel_number>`."
- **Mistake:** the agent looks for a second object, or types the word `NUMBER`.

### A condition that the agent cannot see

- **Look for:** "if needed", "if appropriate", "large", "complex", and conditions that are always true.
- **Bad:** "Resize the photo if it is too big."
- **Good:** "If the photo is wider than 1,600 pixels, resize it to that width."
- **Mistake:** each run draws the line somewhere else.
- **Fine:** a judgement that the agent is meant to make, if the text says what a good result looks like.

### One condition for two cases

- **Look for:** "if you find nothing". Does the next action fit both "there is none" and "I could not look"?
- **Bad:** "If the search shows no booking for the room, book it."
- **Good:** "If the calendar shows the room as free at that time, book the room. If it shows a booking, tell the user.
  If the calendar does not answer, book nothing, and report that."
- **Mistake:** a failed search, or one for the wrong day, counts as proof, and the room is booked twice.

### A hidden rule

- **Look for:** a condition in the middle of a long sentence, an exception far from its rule, and a rule that only a
  fact hints at.
- **Bad:** "The glossary has the approved terms. Translate the text."
- **Good:** "Translate the text with the terms from `glossary.csv`. If a term is missing there, ask the user."
- **Mistake:** the agent reads a remark, not a rule, and makes up its own terms.

### A heading, question, or table row that misleads when it stands alone

- **Look for:** "never" or "always" in a heading, a heading that does not say what its section covers, and a question
  that the agent cannot answer.
- **Bad:** the heading "Never edit a transcript", above rules for correcting names in transcripts.
- **Good:** the heading "What to correct in a transcript".
- **Mistake:** the agent follows the heading, and leaves the wrong names in.

## 2. Order and structure

### The agent learns of a file too late

- **Look for:** each file that the skill names. How far does the agent get before it learns of the file? Does the text
  say "read", and when?
- **Bad:** step 2 is "Mix the glaze". The last line of the skill is "See `references/lead-free.md` for tableware."
- **Good:** before step 2: "If the piece is for food or drink, read `references/lead-free.md`."
- **Mistake:** the work is done before the agent finds the rule, or it never opens the file.

### A rule that most tasks need, in a file that few tasks open

- **Look for:** limits, approvals, and rare traps in `references/`.
- **Bad:** only `references/history.md` says that prices are stored in cents.
- **Good:** `SKILL.md` says it at the step that reads the prices.
- **Mistake:** the agent does not know that it lacks the rule, so it reports prices that are 100 times too high.
- **Fine:** detail in a reference file, if the task itself shows the agent that it needs the file.

### Two cases mixed, or one case scattered

- **Look for:** "for A do this, for B do that" again and again, and rules for one case in several sections.
- **Bad:** each step on seedlings has half a sentence for the greenhouse and half a sentence for the open field.
- **Good:** a part for both, a part for the greenhouse, and a part for the open field.
- **Mistake:** the agent mixes the cases, or finds one rule and takes it for the only one.

### Two places that disagree

- **Look for:** the same number, name, or rule in two places, including examples and scripts. Compare them word by word.
- **Bad:** `SKILL.md` says to keep recordings for 30 days, and `references/storage.md` says 90 days.
- **Good:** the number stands in one place.
- **Mistake:** the agent follows the one that it read.
- **Fine:** a short reminder at a risky step that says the same.

### A loop that resets something

- **Look for:** a step that sends the agent back to an earlier step. What does that step save, count, or create again?
- **Bad:** "Repeat from step 1", where step 1 saves the original text as `before.txt`.
- **Good:** "Repeat from step 2, and keep the first `before.txt`."
- **Mistake:** the second round overwrites the original.

## 3. Decisions and actions

### Nobody is named as the one who decides

- **Look for:** "decide", "choose", or "or ask", without who decides, and a question that comes after the first change.
- **Bad:** "Close the old ticket or merge it into the new one."
- **Good:** "Before you change a ticket, ask the user whether to close the old one or merge it."
- **Mistake:** a careful agent asks each time, and a bold one never does. A late question leaves the work half done.

### Needless questions, or a missing one

- **Look for:** what the skill does with a clear request and with an unclear one.
- **Bad:** "Before you start, ask the user for the format, the audience, and the length."
- **Good:** "Write one page for customers, unless the user says otherwise. Ask only if you cannot tell which product is
  meant."
- **Mistake:** the user gets questions in place of a draft, or a good answer to the wrong job.

### Defaults and limits that look the same

- **Look for:** rules that do not show which ones may bend. In a limit, look for "always" or "never" and a reason.
- **Bad:** "Use blue headings. Remove patient names."
- **Good:** "Use blue headings by default. Always remove patient names, because the report leaves the clinic."
- **Mistake:** the agent refuses another color, or treats the names as a matter of style.
- **Fine:** a short skill with only fixed steps.

### A "never" without a next step, or among other instructions

- **Look for:** each "never" and "do not". Does the agent learn what to do instead? Does the rule stand at the step that
  it protects, or between instructions on something else?
- **Bad:** "Never open the kiln above 100 degrees."
- **Good:** "Never open the kiln above 100 degrees, because the glaze cracks. Wait, and read the display again."
- **Mistake:** the agent knows what is forbidden, and has to guess how to go on.
- **Fine:** a "never", if the sentences around it already show what to do.

### Pressure, or a request for thoughts

- **Look for:** capitals, urgency, "no exceptions", and a section or field in which the agent writes out its reasoning.
- **Bad:** "CRITICAL: ALWAYS fill in a `<thinking>` section before you name a plant."
- **Good:** "Name the plant, and give the two features in the photo that show it."
- **Mistake:** some models apply the rule where it does not belong, and some refuse the task.
- **Fine:** such words in a quoted bad example.

### An approval or safety rule after the action, or none

- **Look for:** each step that sends, deletes, pays, installs, publishes, or commits. Read only up to that step. What
  does the agent know by then?
- **Bad:** "4. Cancel the orders. 5. Orders that are already packed must not be cancelled."
- **Good:** "4. Leave out orders that are already packed. Show the user the others, and cancel them only if the user
  agrees."
- **Mistake:** the harm is done before the agent reads the rule.
- **Fine:** no question before a step that is easy to undo and part of what the user asked for.

### An action that can happen twice

- **Look for:** a retry after an error or a timeout. Does the agent first look up what happened?
- **Bad:** "If the refund call times out, try again."
- **Good:** "If the refund call times out, look up the refund by its order number. Send it again only if the service
  shows that the first one failed. If you cannot tell, stop and report."
- **Mistake:** the customer gets the refund twice.

### Cleanup that is missing or goes too far

- **Look for:** each temporary file, copy, and setting. Who removes it, and does the text say which ones?
- **Bad:** "At the end, empty the `exports/` folder."
- **Good:** "At the end, remove the files that you made in `exports/`."
- **Mistake:** files of the user are gone.

## 4. Needs, facts, and checks

### A need that is not declared

- **Look for:** each command, package, variable, path, account, and service, including those in scripts. Also look for
  placeholders and fields that only one agent knows, in a skill that names no agent.
- **Bad:** a skill for general use says "Run `tidemap render`", and nothing says what `tidemap` is.
- **Good:** the skill lists `tidemap` near the top, checks for it before that step, recommends one way to install it,
  and makes the agent ask the user if it is missing.
- **Mistake:** the skill works only for its author.
- **Fine:** a common tool such as `git`, or a tool of the repository in a skill made for that repository.

### A command or fact that is wrong

- **Look for:** options, defaults, names, and versions. Look them up, because your memory can have the same mistake.
- **Bad:** "Run `sort -n -u parts.txt` to sort the parts by number and keep every line."
- **Good:** "Run `sort -n parts.txt` to sort the parts by number and keep every line."
- **Mistake:** `-u` keeps only one line for each number, and no message says so.

### An example that breaks the rules of the skill

- **Look for:** each example, as if an agent copied it word for word.
- **Bad:** the rule asks for dates such as `2026-05-04`, and the example has "May 4th".
- **Good:** the example has `2026-05-04`.
- **Mistake:** the agent follows the example and not the rule.

### A command that shows less than its rule needs

- **Look for:** a command that finds something out. Does its output hold everything that the rule asks about?
- **Bad:** "Check that no sensor failed this week: `tail -n 20 sensors.log`."
- **Good:** "Check that no sensor failed this week: read all lines of `sensors.log` from the last seven days."
- **Mistake:** the agent believes that it looked, and misses the failure.

### A check that cannot fail, or that changes something

- **Look for:** "make sure that it is good", a check that the author of the work does from memory, and a claim that
  counts as proof. Could the check itself install, create, or change something?
- **Bad:** "Read the assembly guide as a beginner would, and confirm that it is clear."
- **Good:** "Ask the user for a trial: someone who has not seen the guide builds the shelf with only the guide and the
  parts. Note the first step at which they stop. If nobody can try it, report the guide as untested."
- **Mistake:** the author knows the steps, so the check always passes, and the agent reports the guide as tested.

### Evidence that does not prove the result

- **Look for:** each test and comparison. Does a claim in a reply count as proof? Is a missing signal taken as an
  answer, although nobody saw the signal work in that situation? Do two compared runs differ in more than the thing
  tested?
- **Bad:** "If the freezer alarm is silent, record the temperature as safe."
- **Good:** "Read the thermometer, and record the temperature. If you cannot read it, record it as unknown."
- **Mistake:** a broken alarm counts as proof, and spoiled food is recorded as safe.
- **Fine:** a signal that was seen to work in the same situation before the skill relies on it.

### One project's way as the general way

- **Look for:** in a skill for general use, the names, folders, and habits of one team, and notes on how the text was
  made. In a project-specific skill, look for the name of the repository in the first lines.
- **Bad:** a general skill for release posts says "Post it in #harbor-news on Thursday."
- **Good:** "Ask the user where and when to post it."
- **Mistake:** the agent does in one project what is right only in another.

## 5. Description, scope, and length

### A description that is too wide or too narrow

- **Look for:** each kind of request that the body handles. Which words of the description lead to it? Which other
  requests do they let in?
- **Bad:** "Helps with plants."
- **Good:** "Plans the watering of indoor plants. Use when setting up a watering plan, or when a plant looks dry or
  rots."
- **Mistake:** the skill stays out when it is needed, or loads for a question about a garden fence.

### A name that does not fit the job

- **Look for:** the name alone, and then the job in the description and the body. Did the job grow or change after the
  skill got its name? Is the name so general that it fits many jobs?
- **Bad:** `resize-photos`, for a skill that also writes captions and publishes the gallery. `photo-helper`, for one
  that only resizes.
- **Good:** `publish-photo-gallery` for the first, and `resize-photos` for the second.
- **Mistake:** an agent that sees only names does not choose the skill for captions. Or it loads the skill to resize one
  photo, and gets steps that publish.
- **Fine:** a short name that leaves out details, if its main job is clear and nothing in it is wrong.

### A promise that the body does not keep

- **Look for:** each job in the description, and its steps in the body.
- **Bad:** the description says "Creates and corrects subtitles", and the body only creates them.
- **Good:** the body has steps for corrections, or the description leaves them out.
- **Mistake:** the skill loads, and the agent makes up the missing half.

### An opening that sets the wrong goal

- **Look for:** the first lines of the body. Do they forbid or demand something that a sensible request needs?
- **Bad:** "Make every summary five sentences long", in a skill that also handles reports of 100 pages.
- **Good:** "Make the summary as long as the user asks. If they name no length, write five sentences."
- **Mistake:** the agent works against the request.

### A body that is too long

- **Look for:** the length of the body, which is the text below the frontmatter. Do not count the frontmatter or other
  files. Section "Rank the findings and choose the verdict" in `SKILL.md` says when it is a finding.
- **How to count:** use the number for the body from `skill-validator validate structure <skill_dir>` if that tool is
  installed. Otherwise, divide the characters by four. That is an estimate, and it can be too high or too low. Call it
  an estimate in the report.
- **What can go or move:** go through every section. Look for repetition, wordy sentences, explanations that an example
  makes unnecessary, what an instruction already implies, and examples that show the same thing twice. Text that only
  few requests need can move to a reference file if the agent will notice that it needs the file. Do not count the
  only copy of a condition, a limit, an exception, or a reason that is not obvious, because an agent goes wrong
  without it.
- **Bad:** a skill for parcels repeats the same weight limits in the steps for each of twelve countries.
- **Good:** the limits stand once, in a table before the steps.
- **Mistake:** the text costs tokens in each run, and in a long session an agent can lose the last steps.

## 6. Flaws that a change creates

Read this part when you compare versions, and before you propose new wording. Compare the old text with the new one:

- **A lost condition:** "Refund the ticket if the show was cancelled" became "Refund the ticket". Every condition,
  limit, exception, and surprising reason must still be there, except one that was itself the mistake.
- **A changed meaning:** "Ask before you email a customer" became "Ask before you email". Now the agent also asks before
  each message to a colleague.
- **A lost anchor:** "the list below" was clear until the list moved to another file.
- **A moved rule that nobody finds:** the text is in `references/`, and `SKILL.md` does not say when to read it.
- **A new name in only some places:** "visitor" became "guest" in `SKILL.md`, but not in the reference files.
- **A repair that hurts another case:** a question that helps with unclear requests now also stops the clear ones.
- **A new need:** the shorter command uses a tool that the skill does not declare.
- **Growth:** each addition is good, but the skill is now too long. "Rank the findings and choose the verdict" in
  `SKILL.md` has the numbers. If your new wording takes a body above the number of tokens there, or makes one longer
  that is already above it, say what can go in return, or that nothing can.
- **Fine:** a dropped sentence that only says the opposite of a rule, or that an example already shows.
