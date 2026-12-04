# shelfscan

Catalogue your book collection by scanning ISBN barcodes, then export the list to share it or back it up.

## Install

```sh
pip install .
```

## Usage

```sh
shelfscan add 978-0-13-468599-1      # look up the book and add it
shelfscan list                       # show the collection
shelfscan export --format json > books.json
shelfscan export --format csv > books.csv
```

The catalogue lives in `~/.shelfscan.db`.

## Development

Run the tests with `pytest tests/unit`.
