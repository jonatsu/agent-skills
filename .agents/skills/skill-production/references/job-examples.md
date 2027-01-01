# Examples of agreeing on the job of a skill

Three ways to get from an idea to a job that the user agrees to. The skills and people in them are made up. Take over
how the texts are built and how the talk went, not their subjects, sentences, or number of points.

They show only the part about the job. The example in `SKILL.md` shows a whole proposal, with what a yes also covers.

| If the user | See |
| -- | -- |
| has an idea, and the skill has a few terms that are easy to mix up | Example 1 |
| corrects your proposal, or the skill covers two kinds of requests | Example 2 |
| thinks in tasks, or begins a list | Example 3 |

In all three, the user's own words are the core. The agent adds little, and says what it added.

## Example 1: a short text that was enough to start

The user wanted to replace an old skill for risk lists, because its lists were long and nobody used them. The agent read
the old skill and proposed this. The user agreed without a change:

> Write a skill that helps an agent and its user find out what could go wrong with a plan, and decide what to do about
> it.
>
> - A risk says what could happen, and what it would cost. It has not happened yet.
> - A countermeasure says who does what, and by when, so that a risk becomes less likely or less costly.
> - It works for different kinds of plans, such as a move, an event, or a software release.
> - It covers new plans, and old risk lists that are out of date.
> - The user decides which risks to accept. The agent asks for what is missing, and never invents how likely a risk is.
> - Somebody who was not there can tell whether a countermeasure was carried out.
>
> It does not make the plan itself, or solve problems that are already there.

**Why it works:** The two main terms stand side by side, each with what sets it apart. It says who decides, and names a
check that an outsider can do. It says nothing about steps, files, or the form of the list.

**What was still missing** came out when the first version was read and tried:

| What was wrong | What would have shown it earlier |
| -- | -- |
| The old skill also named early warning signs for each risk. The new one did not, and nobody had told the user | A list of every job of the old skill, with what becomes of each |
| Nothing said that the list is saved, or where | The question where the result goes |
| "Never invents how likely a risk is" was too strict. The lists came back with blanks | What stays allowed beside the "never": the agent may suggest an estimate, if it marks it and gives a reason |

Each gap took one more sentence in the job. Do not make your proposal long to rule out every gap. The user has to be
able to read it once and say "yes, that is it".

## Example 2: a proposal that the user corrects

The user wanted a skill for translations. The agent showed a complete proposal, and named one open point with its
recommendation: leave out contracts, because a mistake in one is costly. The user agreed to that, and changed two
things:

| The user said | What the agent changed |
| -- | -- |
| "Is 'glossary' the right word? We call it something else." | It looked up what the project calls it, and wrote "term list" everywhere |
| "Checking a translation that somebody else made works almost the same way. Say so." | It added the second kind of request, and how each kind ends |

Then it showed the whole text again, not only the changed lines, and the user agreed:

> Write a skill that helps an agent translate a text so that it reads as if it had been written in the new language.
>
> - It covers two kinds of requests: a new translation, and a check of one that exists. Both are held against the
>   original in the same way.
> - The difference is what comes out. A new translation ends with the text, and a list of the places where the agent was
>   not sure. A check ends with the mistakes that it found, and changes the text only if the user asks for that.
> - A term list says which word the project uses for a thing. It goes before the agent's own taste.
> - The translation says what the original says, no more and no less. If the original has two meanings, the agent asks.
> - Somebody who knows only the new language understands the text without the original.
>
> It does not translate contracts, or improve the original.

**Why it works:** The user corrected something concrete instead of answering a row of questions. The text says what the
two kinds share, and where they part.

## Example 3: a list of tasks that the user began

The user wrote: "Let's make a short list of what the skill should do. I'll start, and you tell me what to change, add,
or drop."

> - update the libraries of a project
> - tell if an update could break something
> - check if a library is still maintained

The agent kept all three, made each one sharper, and marked its own additions:

> - Update the libraries of a project, one at a time, so that a failure shows which update caused it.
> - Tell before an update whether it could break something, from the release notes and from how the project uses the
>   library.
> - Check whether a library is still maintained, and name a replacement if it is not.
> - *Added:* Put updates that close a security hole first.
> - *Added:* Explain why an update has to wait, and what would have to change first.
>
> One question: may the skill change files, or only recommend updates? I recommend that it may change them on a branch
> of its own.

The user answered: "Good additions. Yes, on a branch." The five tasks were the agreed job.

**Why it works:** The user's list stays recognizable, so that they can check it at a glance. The one question is about
something that only the user can allow.

**What was still missing:** whether the project needs a library at all. The skill carefully updated one that nothing
used any more. So for a list of tasks, also ask whether there is a case where the right result is to do none of them.
