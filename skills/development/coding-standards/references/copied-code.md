# How to reuse code from another project

Use this before you copy or adapt code, configuration, or text from a project with another owner.

## Find the license

Read the license that applies to what you take, at the revision that you take it from. Look in this order:

1. the license header of the file itself
2. the project's declarations for single files, such as `REUSE.toml`
3. the license file of the project, which holds the text

What a hosting service shows, such as the output of `gh repo view`, is not enough, because it can miss or misreport a
license that is spread over several files.

Follow the terms of that license for notices and redistribution. If they forbid the intended use, or there is no
license, write an independent version instead.

## Decide whether your code is derived from the original

It is derived if any of these is true:

- A contiguous run of the original survives apart from renaming.
- It keeps the original's steps, their order, and their decomposition, even in another language.
- Identifiers, comments, error strings, or magic constants carry over.
- It is the original's text, copied and then edited, rather than rewritten.

## Keep the notices of derived code

Derived code stays under the original's terms. Carry its copyright and license notice in the form that the license
requires, and follow the repository's convention for third-party code, such as a header comment or a notices file.

Say in the notice and the commit message how much you rewrote. A claim of independent writing misstates which license
governs the code.

If it is unclear whether code is derived, or where its notice belongs, ask the user before you commit it.
