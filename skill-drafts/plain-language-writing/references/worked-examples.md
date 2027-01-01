# Worked examples for longer texts

The first two examples show an edit, one that regroups a page and one that keeps the order of an argument. The three
texts after them are good from the start, and each has a different shape. All content is made up. Copy the way of
working, not the headings, the length, or the order, because those come from what each reader needs.

**Contents:** A page with better sections, An argument that keeps its order, Three good texts with different shapes.

## A page with better sections

This help page is for people who want to send a report regularly. Before:

```markdown
# Scheduled reports

## General

Reports are sent as PDF files. You need the role "Editor" to create a schedule. The times of a schedule are in the
time zone of your profile.

## Creating a schedule

Open the report, choose "Schedule", and pick the days and the time. A schedule stops after three failed deliveries.
Add the addresses of the receivers.

## Notes

If a schedule has stopped, open it and choose "Resume". If you change the time zone of your profile, existing schedules
keep the old one. Files over 20 MB are not sent. People outside your organization can receive a report only if an
administrator has allowed their domain. For a large file, the receivers get a link instead, which works for 30 days.
```

After:

```markdown
# Scheduled reports

## Create a schedule

You need the role "Editor" to create a schedule. Open the report, choose "Schedule", and pick the days and the time. The
times are in the time zone of your profile. If you change that time zone later, existing schedules keep the old one.

Then add the addresses of the receivers. People outside your organization can receive a report only if an administrator
has allowed their domain.

## What the receivers get

Reports are sent as PDF files. Files over 20 MB are not sent. The receivers get a link instead, which works for 30 days.

## Restart a schedule that has stopped

A schedule stops after three failed deliveries. To start it again, open it and choose "Resume".
```

"General" and "Notes" held points for three different purposes, so a reader had to search all sections for each of them.
Now each section serves one purpose, and its heading names it. The role stands before the first step, because a reader
without it cannot start. The two sentences about the time zone are together again, and so are the two about the file
size and the two about a stopped schedule.

The edit changed few sentences. It changed links, such as "that time zone" and "start it again", because those sentences
have new neighbours. A comparison with the old page shows that all eleven points are still there.

## An argument that keeps its order

This is part of a letter to a town council. Before:

```text
The last bus leaves the station at 22:40. It should be noted that the arrival of the last train is at 22:55. The
utilization of taxis by around thirty people on a weekday evening is the consequence. The introduction of a departure
at 23:05 would be a solution to this. A calculation by the bus company shows additional costs of 18,000 euros a year.
The council's spending on the station car park last year was 24,000 euros.
```

After:

```text
The last bus leaves the station at 22:40, but the last train arrives at 22:55. So around thirty people take a taxi on
a weekday evening. A bus at 23:05 would solve this. The bus company has calculated that it would cost an extra 18,000
euros a year. Last year, the council spent 24,000 euros on the station car park.
```

The order stayed, because each step needs the one before it. With the cost at the start, the reader would learn a price
before they know what it is for. The edit took out the run-up, turned nouns into verbs with somebody who acts, and
named two relations with "but" and "so".

The last sentence hints that the council can afford the bus. The letter does not say so, and the edit did not add it.
The agent tells the user instead: "The comparison with the car park is only implied. Do you want to state it?"

## Three good texts with different shapes

### A message that needs an answer

```text
Hello Noor,

The new chairs will arrive on 14 March, a week later than planned. That is two days after the opening, so we need other
seats for that evening.

The school next door can lend us 60 folding chairs. They cost nothing, but we would have to collect them ourselves on
the 11th. Shall I reserve them? The school needs an answer by Thursday.

Best wishes,
Sam
```

The first paragraph gives the news and what follows from it. The second holds everything that Noor needs for the
decision: the offer, its limit, the question, and the deadline. No heading or list would make this easier.

### An explanation of how something works

```text
The meter app saves each reading on the phone before it sends it. So you can keep working in a cellar without a signal,
and the app sends the readings when the phone is online again. Until then, it shows them in grey.

Sometimes two people read the same meter while one of them is offline. The server then uses the later reading and marks
the meter for a check. It does not delete the earlier one, because only the customer can say which of the two is right.
```

Each paragraph takes one situation, and its first sentence shows which. The subject is nearly always the app or the
server, which does something. In the second paragraph, the limit follows the rule at once: what the server does, and
then what it does not do.

### A short instruction with a list

```text
Lend out the projector only as a complete set, because borrowers cannot come back for a missing cable in the evening.
Check that the bag holds:

- the projector
- the power cable
- the HDMI cable
- the remote control with its batteries

Then write the name of the borrower and the return date into the lending book. A loan lasts three days. The office can
allow a longer one.
```

The four things in the bag are separate items that somebody ticks off, so they are a list. The reason and the rule about
longer loans depend on the sentences around them, so they stay in sentences.
