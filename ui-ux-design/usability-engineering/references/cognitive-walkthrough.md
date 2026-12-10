# Cognitive Walkthrough

Step through one task as a first-time user would, action by action, and predict where they fail. The method
targets learnability for people who use an interface without training. Wharton, Rieman, Lewis, and Polson
described it in their 1994 practitioner's guide.

## Inputs

State these before walking:

- **The user:** who they are, what they know about this kind of interface, and what they know about the task.
- **The task:** the goal in the user's own words, such as "send this invoice to my accountant".
- **The correct action sequence:** the actions the design requires as far as the evidence shows, including
  gestures, speech, typing, and waits. Name any input or permission the user needs to start or continue.

## The Walk

For each action in the sequence, ask four questions. They paraphrase Wharton and colleagues:

1. **Goal:** will the user try to achieve the right effect at this point?
2. **Notice:** will the user notice that the correct control or action is available?
3. **Associate:** will the user connect that control with what they want to achieve?
4. **Progress:** after acting, will the user know that they moved toward the goal?

Answer each question with a short reason grounded in the materials. Use `no` for a predicted failure the evidence
supports, and `unknown` when you lack the evidence to answer. If the task stops, name the blocker and its consequence.
Continue only as a separate conditional walk, stating what would have to be true for the user to reach the next step.

## Report

The walkthrough report goes through the task in order. Use this shape in place of the general findings list:

```text
Step N: <the action the design requires>
  Goal:      yes / no / unknown, and why
  Notice:    yes / no / unknown, and why
  Associate: yes / no / unknown, and why
  Progress:  yes / no / unknown, and why
  Blocker:   <what prevents progress, if any>
  Severity and fix: <rating, consequence, and change for each supported failure>
  Verify:    <check for any consequential unknown>
```

After the steps, list the failures most consequential first, each tagged `F1`, `F2`, and so on, with its tier as
`SKILL.md` defines it and the step where it stops the user. Close with the Next checks: a test with first-time
users on this task.

The walk is done when every reachable action has an answer to each question and each predicted failure has a
consequence and a fix. Say where the task stops and which later steps depend on an assumption.

## Faster Variant

For a quick pass, Spencer's streamlined walkthrough (2000) asks two questions per action:

1. Will the user know what to do at this step?
2. If the user does the right thing, will they know that it was right, and that they are making progress?

Use it when the user wants speed over depth, and say that you used it. Keep the same rules for answers and blockers.

## Limits

The walkthrough covers learnability for first-time users only. It says little about efficiency for experts,
and it predicts rather than measures. Give consequences in words, and leave out any predicted success rate or task
time, because the walkthrough cannot measure either.
