# Idea

We keep recipes in a shared chat, in photos of cookbook pages, and on paper cards at my parents' place. Nobody can
find anything, and my parents can't use the chat history at all.

What we want:

- A small web app on the home server (a mini PC running Debian) that everyone in the family opens from a phone or a
  laptop. My parents are in their seventies and use a tablet with large text.
- Add a recipe by typing it or by pasting a link; search by ingredient or by who added it.
- A shopping list built from the recipes picked for the week.

Who works on it: me, mostly in the evenings, and my cousin, who knows Python and might add features later. Whoever
picks it up after a break of a few months should be able to get it running again without asking me.

Decided so far: Python with a small web framework, SQLite, one container on the home server. Backups go to the same
nightly job as the rest of the server.
