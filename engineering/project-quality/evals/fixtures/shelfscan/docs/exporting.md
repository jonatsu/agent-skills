# Exporting the Catalogue

`shelfscan export` writes the whole catalogue to standard output. Choose the format with `--format`:

- `csv`, one row per book with a header row, for spreadsheets;
- `json`, an array of objects with `isbn`, `title`, `authors`, and `year`, for other tools.

Redirect the output to a file to keep it: `shelfscan export --format json > books.json`.
