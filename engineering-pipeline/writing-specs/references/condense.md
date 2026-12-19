# Condense an Oversized Spec

Condense a spec so its readers can read all of it and a reviewer can check all of it, without changing what it
commits to unless the owner approves that change.

1. Group the requirements into families by the outcome they protect, and write one requirement per family that states
   that outcome. Keep a member as its own requirement only where
   [Write Requirements the Detail Derives From](../SKILL.md#write-requirements-the-detail-derives-from) says a case
   earns one.
2. Rewrite each requirement that prescribes a method as the outcome the method serves, unless the method is itself
   the contract.
3. In a split spec, move an area-specific requirement into the child that owns the area, and name it in the
   overview's routing table.
4. Keep each surviving requirement's identifier, retire the identifiers it absorbed, and never recycle one. Cite
   identifiers by list, not by range.
5. Assign priorities after merging, and split any merged requirement whose parts carry different priorities.
6. Check that nothing was lost or added: trace every accepted requirement and acceptance case forward to where the
   condensed spec now yields it, or to its proposed removal, and every condensed requirement and acceptance case back
   to the accepted text it comes from. Keep the trace as a working note for you and the reviewers, not part of what
   the owner reads. For the owner, list only what changes: each addition, loss, and change in trigger, outcome,
   exception, permission, or priority. When nothing changes, say so in one line.
7. Find every citation of a retired or moved identifier or anchor in other specs, designs, plans, tests, and documents.
   Prepare each dependent update to land with the owner's acceptance, or list it for its owner to reconcile. Until
   then, citations keep pointing at the accepted version.

Present the condensed spec with its list of changes, the prepared or listed dependent updates, and the proposed Must
list. Done when the trace accounts for every accepted requirement and acceptance case in both directions, every
retired or moved identifier's citations are prepared or listed, and the condensed spec passes the
[Spec Quality Checklist](../SKILL.md#spec-quality-checklist).
