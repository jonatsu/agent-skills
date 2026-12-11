# Changelog

All notable changes to this project are documented in this file. The format follows Keep a Changelog, and the project
follows Semantic Versioning.

## [Unreleased]

### Added

- `GET /reports/{id}/csv` returns a report as CSV.

## [2.6.0] - 2026-11-12

### Added

- JSON export now includes report metadata.

### Deprecated

- The XML export endpoint, `GET /reports/{id}/xml`, is deprecated. Use the JSON or CSV export instead.

## [2.5.1] - 2026-10-03

### Fixed

- Date filters now respect the account's time zone.
