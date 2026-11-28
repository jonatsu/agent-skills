# Procedures

Read this before writing or reviewing a how-to guide, a runbook, any procedure a reader runs, or any document
with a note, warning, or caution. `SKILL.md` holds
the rules every how-to guide shares: one task per guide, prerequisites and recovery beside the step they affect,
and commands the reader can copy as written.

## When a Procedure Gets a How-To

When a procedure first works and someone other than its writer will repeat it, write the how-to in the same
piece of work. Give the exact commands in order, what success looks like after each one, and what to do when a
step fails. Add the guide to the set's index. The work counts as done only once the how-to exists, because a
procedure that lives only in its writer's session is lost to the next reader.

A procedure only its writer will repeat goes in the working notes of the work that ran it. When a script or a
step changes, update every guide that describes it in the same change.

## Prerequisites

Write out every prerequisite on each machine the procedure touches, or state that none is needed. Keep each
setup end to end in one findable place, so the reader never assembles it from several documents. List the
prerequisites up front, and repeat one as a note at the step it affects when the reader would otherwise miss it.

## Paths and Machines

Write each path from the repository root, so a command works when pasted there. Outside a repository, name the
base directory once and write paths from it.

Say which machine or context each command runs on, such as the build machine, the target device, or a
container. Where one file has paths on several machines, show them side by side for one traced example. Say when
an example path is arbitrary.

Frame an optional helper, such as a wrapper script or an alias, as a convenience, and make every step work
without it.

## Values and Records

Never ask the reader to type a long value, such as a hash or a key fingerprint, by hand. Have them compare two
screens, read a short prefix and suffix aloud, or check a printed or file record instead.

Every step that says to record or log something names where the record goes, such as a paper session record, a
named file, or the release record.

## Before Handover

Run each command, or its `--help` and a dry run where running it would change a real system. Then walk the guide
from top to bottom as its reader, with only what the guide and its prerequisites give you. A dry run counts as
run, and the delivery names each command that had only a dry run.

When a reader asks something the documents cannot answer, fix the documents in the same answer.

## Notes and Safety Instructions

A reader who misreads either one acts wrongly or gets hurt.

A note carries information only. An instruction, requirement, limit, tolerance, or step result belongs in the
step it governs. Verify by deleting every note: a reader must still complete the procedure correctly. Anything
that fails that test becomes a step.

Match the signal word to the risk. A warning signals a risk of injury or death. A caution signals a risk of damage to
equipment, data, or systems. Where both apply, use a warning.

Order a safety instruction in three parts: signal word, command or condition, then consequence of ignoring it. A
reader who stops after the first line must still have the instruction. Put it before the step it protects.
