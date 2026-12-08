# Work Items

Read this before writing an issue, a pull or merge request description, or a question for someone outside the
project. `plain-language-writing` owns their sentences. This file owns what each one must carry.

GitHub and GitLab render text between two `$` signs as a math formula, so `http://$CI_SERVER_HOST/api/v4` and
`$CI_API_V4_URL` written as plain text in one paragraph come out as garbled italics. Put every variable, URL, path, or
command that contains `$` in a code span or a fenced block.

## Issues

An issue explains itself to a reader who never saw the project's ledgers or designs. Say what was done or must
be done, what that changes for its users or the team, and why, in plain words. Pointing to a design section
instead of saying what it says is not enough, and a restated status line is too terse. A simple issue takes
about 40 to 70 words. State what closes it.

Give an outside source its origin and URL. Name the project's own documents in plain words, because their paths
move. Name commands and variables only where the issue is about that interface. Leave out internal keys, such as
a ledger item's ID or a section number, and say what the item or section says instead.

Use the tracker's labels where the project has them, such as a kind and an area. A commit that finishes the work
closes the issue. Close an item rather than park it, because a parked item loses its context.

## Questions for Someone Outside the Project

Write a question for someone outside the project, such as a customer or an upstream maintainer, in plain words,
with the context it needs to be answered. Leave out internal keys, paths, and meeting or visit dates. Name the
document or issue that will receive the answer.

Keep the question in the tracker or the message itself. Create a questions file or meeting notes only where the
project keeps one. Show the draft to the user before posting it.

## Pull and Merge Request Descriptions

List every change on the branch, small fixes included, grouped by area, with what changed and why. The reviewer
reads the description, not each commit body, so a summary of the headline changes hides the rest. Where the
project pastes the last commit body as the description, that body follows the same rule.

Add a section for the reviewer only when it names something concrete to check. Text published under the user's
name, such as a title, a description, or a branch name, carries no agent working rules.

When the branch changes after you have given its text, give the title, the description, and the merge commit
message again in full.
