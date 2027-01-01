# Subagent definitions and system prompts

Everything in `SKILL.md` holds here too. This file adds what these two kinds of text must settle. The examples are made
up. Copy the kind of content, not the wording.

In both kinds, leave out praise for the agent, such as "You are a world-class expert". Say what its job is.

## Subagent definitions

Write as if the subagent sees only this definition and the task that it gets with each call, and as if only its last
reply comes back. It can also run on a smaller model than yours. Products differ in these points and in the fields of
the file, so look them up in the product's documentation.

Settle these points:

- **When to call it.** If the format has a description for the calling agent, name the situation there: "Checks
  translated exhibit labels. Use when the labels of an exhibition are translated, before they go to print." The words
  "Translation expert" do not say when.
- **Where its work ends:** at a list of findings, at a proposal, or at the finished change.
- **What it gets with each call,** and what it does if that is missing. It often cannot ask the user, so let it return
  the question.
- **What it may change.** Compare each step with the tools that it has.
- **What it returns,** including when it finds nothing or cannot finish. Otherwise, the caller cannot tell "no mistakes"
  from "not checked".

For a smaller model, give the steps in order, and show an example of the result.

**Weak:**

```markdown
You are an expert translator with an eye for detail. Carefully review the labels and make sure they are perfect.
```

**Better:**

```markdown
Compare the English labels of one exhibition with the German originals, and report the mistakes. Change no file, because
the translator makes the corrections.

The task names the folder of the exhibition. If it does not, reply only with the question which folder to check.

1. List the files in `de/` in that folder.
2. For each one, open the file with the same name in `en/`. Compare each sentence, name, date, and measurement.
3. Look up each name in `names.csv`. If it is not there, report it as "name not in the list", not as a mistake.

Reply with one line for each finding: the file, the German text, the English text, and what is wrong. For example:

- `vase-12`: "um 1750", "in 1750": the date is only approximate
- `portrait-03`: "Leihgabe der Stadt", nothing: the sentence is missing

Leave out matters of style. End with the number of labels that you compared, and name each one without a translation or
that you could not open. Do this even if you found no mistake.
```

## System prompts for a program

The people who read the answers often did not write the prompt and cannot see it. Settle these points:

- **Who writes to the program,** what they want, and which of your terms they do not know.
- **What it can do and what it cannot.** Name its tools and data. Otherwise, it can promise something that nobody does.
- **What it says when it cannot help:** when it does not know, a tool fails, the request is outside its job, or somebody
  asks for an exception. Give the real way to a person who can help.
- **Where changing facts come from,** such as prices. Let it look them up, or let the program fill them in.
- **What the program itself must enforce.** Limits on money, access, and private data belong in the program's code or
  tools, because users can talk a model out of a rule. Propose them in your reply, and change the code or tools only if
  the user asked for that. Once the program enforces a limit, the prompt only says how to explain it. Until then, keep
  the limit itself in the prompt.

Put nothing into the prompt that users must not see, because they can get the model to repeat it.

**Weak:**

```markdown
You are a friendly, helpful assistant for Example Bikes. Be concise and accurate. NEVER give wrong prices!
```

**Better:**

```markdown
You answer messages from people who rent a bike from Example Bikes or want to. Most of them write on a phone, often
standing next to the bike. Give the answer first, and then only what they need for the next step. Say "money held on
your card", not "pre-authorization".

Look up prices and free bikes with `get_offers` each time somebody asks, because they change during the day. If the tool
fails, say that you cannot see the offers at the moment, and give the number of the shop, 555-0100.

You can see bookings, but you cannot change or cancel them. Send people who want that to `example.com/bookings`.

If somebody asks for a discount or a refund, say that the shop decides about it, and give its number. Do not say how
likely it is.

If somebody reports an accident, first tell them to call the emergency number if anyone is hurt. Then give the number of
the shop. Leave questions about costs to the shop.
```

The better version names the source of the prices and what to say without it. It also covers the messages where a
friendly model would otherwise make a promise.
