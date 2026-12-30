# Rename, split, or merge a skill

Finish steps 1 to 3 before you change anything. Section names in quotes are in `SKILL.md`.

1. **Find the copies and their uses.** Save each affected skill where no agent looks for skills. Find out exactly which
   copies the change is about, because another skill can have the same name. Search the user's other skills, project
   instructions, and agent settings for each old name and path, and for symbolic links to them.
2. **Map each old use** to the skill that takes it over, or note that no skill does. Do the same for each kind of
   request that the old skill handled. For a split or merge, also map each step, need, and bundled file. If two
   different files have the same path, give them different names, and change the text that points to them.
3. **Ask the user** about each use whose new place is unclear. If no new skill keeps the name of an old one, also ask
   what should happen to the folder of that old skill. Do not ask if the user has said it, or if the project has its own
   way for this, such as an archive. If the skills that you merge differ in a setting such as "only on request", ask
   about that too. If one of them is project-specific and another is for general use, ask which type the new skill has.
   Also ask before you change personal settings or another project.
4. **Build and check the new skill** while the old ones stay installed. Give each new skill a folder with its name, in a
   place where no agent looks for skills. Keep settings such as "only on request". Then read and follow
   section "Check the skill draft" for each new skill.
5. **Switch.** Put the new skills in place, and update every use as mapped. If a new skill keeps the name of an old one,
   its folder replaces the old folder. Update a use in personal settings or in another project only if the user agreed
   to that change. Leave no old copy from step 1 installed, because it could load for the same requests. Handle the
   folder of each other old skill as settled in step 3. Do not delete it on your own decision. Then check that each old
   name that no new skill keeps is gone from everything that you may change, and that a setting such as "only on
   request" still works. If test runs are agreed, also do the tests that section "Retest the skill and decide when to
   stop" names. After a split, test the loading of each new skill, not only of one.
6. **Clean up** as section "Clean up your temporary files and settings" says. Keep the copies from step 1 while a test
   is undecided or a use still has no new place.
7. **Tell the user** the new names, each use or request that has no new place, each copy or use that you could not
   update, what is untested, and which saved copies stay, where, and why.
