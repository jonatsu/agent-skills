# Changelog

## [3.9.2] - 2026-10-02

### Fixed

- `Session.merge()` no longer drops pending deletes.

## [3.9.0] - 2026-08-14

### Deprecated

- `Query.get()` is deprecated in favour of `Session.get()`, and will be removed in 4.0.
- The `ferrymill.ext.legacy_types` module is deprecated and will be removed in 4.0.

### Added

- `Session.get()` looks up a row by primary key.

## [3.7.0] - 2026-03-20

### Deprecated

- Passing a plain string to `filter()` is deprecated. Use `text()` instead. It will be removed in 4.0.

## [3.5.0] - 2025-11-04

### Added

- Python 3.13 support.
