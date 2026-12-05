"""Structural checks for a skill's ATTRIBUTIONS.md against the scheme in skill-forge's provenance reference.

The scheme keeps the file a list of sources: a header naming the author and license, first-party and
third-party source sections whose entries each carry Source, License, and Version bullets, and an optional
upstream license notice. The checks catch the shapes a work ledger takes, such as extra sections and file
checksums; whether the prose narrates past work stays a review judgment."""

import re
from pathlib import Path

import attrs

from skill_checks.catalog import SkillSource
from skill_checks.fences import unfenced_lines
from skill_checks.paths import display_path

ATTRIBUTIONS_FILE = "ATTRIBUTIONS.md"
FIRST_PARTY = "First-party Sources"
THIRD_PARTY = "Third-party Sources"
NOTICE = "Upstream License Notice"
SECTION_ORDER = (FIRST_PARTY, THIRD_PARTY, NOTICE)
SOURCE_SECTIONS = frozenset({FIRST_PARTY, THIRD_PARTY})
ENTRY_FIELDS = ("Source", "License", "Version")

HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.*?)[ \t]*$")
FIELD_RE = re.compile(r"^- (Author|Source|License|Version):[ \t]*(.*)$")
LICENSE_VALUE_RE = re.compile(r"^`([^`]+)`$")
LICENSE_TOKEN_RE = re.compile(r"\(|\)|[A-Za-z0-9][A-Za-z0-9.+-]*")
LICENSE_OPERATORS = frozenset({"AND", "OR", "WITH"})
SHA256_RE = re.compile(r"\b[0-9a-fA-F]{64}\b")


@attrs.frozen
class AttributionFinding:
    """One way an ATTRIBUTIONS.md departs from the scheme."""

    path: Path
    line: int
    message: str


@attrs.frozen
class AttributionReport:
    """Complete deterministic attributions-check result."""

    checked: int
    findings: tuple[AttributionFinding, ...]


@attrs.define
class _Entry:
    heading_line: int
    fields: dict[str, tuple[int, str]] = attrs.field(factory=dict)


def check_attributions(sources: tuple[SkillSource, ...]) -> AttributionReport:
    """Check every skill that ships an ATTRIBUTIONS.md; a skill without one is not checked."""
    findings: list[AttributionFinding] = []
    checked = 0
    for source in sources:
        path = source.directory / ATTRIBUTIONS_FILE
        if not path.is_file():
            continue
        checked += 1
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            findings.append(AttributionFinding(path, 0, f"cannot read: {error}"))
            continue
        findings.extend(check_attribution_text(path, text))
    return AttributionReport(checked, tuple(findings))


@attrs.define
class _Scan:
    """What one pass over a file's unfenced lines has found and where it stands."""

    path: Path
    findings: list[AttributionFinding] = attrs.field(factory=list)
    header: dict[str, tuple[int, str]] = attrs.field(factory=dict)
    section: str | None = None
    seen_sections: list[str] = attrs.field(factory=list)
    entries: list[_Entry] = attrs.field(factory=list)
    entry: _Entry | None = None

    def fail(self, line: int, message: str) -> None:
        self.findings.append(AttributionFinding(self.path, line, message))


def check_attribution_text(path: Path, text: str) -> list[AttributionFinding]:
    """Return every departure from the scheme in one file's text."""
    scan = _Scan(path)
    lines = unfenced_lines(text)
    if not lines or lines[0] != (1, "# Attributions"):
        scan.fail(1, "the first line must be '# Attributions'")

    for number, line in lines[1:]:
        if SHA256_RE.search(line):
            scan.fail(number, "a SHA-256 checksum; file hashes do not belong in attributions")
        heading = HEADING_RE.match(line)
        if heading is not None:
            _read_heading(scan, number, len(heading.group(1)), heading.group(2))
            continue
        field = FIELD_RE.match(line)
        if field is not None:
            _read_field(scan, number, field.group(1), field.group(2))

    _check_header_and_entries(scan)
    return scan.findings


def _read_heading(scan: _Scan, number: int, level: int, title: str) -> None:
    if level == 1:
        scan.fail(number, "a second level-one heading")
    elif level == 2:
        scan.entry = None
        scan.section = title
        _read_section_heading(scan, number, title)
    elif level == 3 and scan.section in SOURCE_SECTIONS:
        scan.entry = _Entry(number)
        scan.entries.append(scan.entry)
    elif scan.section in SOURCE_SECTIONS:
        scan.fail(number, "a heading below the source-entry level")
    else:
        scan.fail(number, f"a level-{level} heading outside a source section")


def _read_section_heading(scan: _Scan, number: int, title: str) -> None:
    if title not in SECTION_ORDER:
        scan.fail(number, f"section '{title}' is not one of: {', '.join(SECTION_ORDER)}")
    elif title in scan.seen_sections:
        scan.fail(number, f"section '{title}' appears twice")
    else:
        if scan.seen_sections and SECTION_ORDER.index(title) < SECTION_ORDER.index(scan.seen_sections[-1]):
            scan.fail(number, f"section '{title}' is out of order; use {', '.join(SECTION_ORDER)}")
        scan.seen_sections.append(title)


def _read_field(scan: _Scan, number: int, name: str, value: str) -> None:
    if scan.section is None:
        target = scan.header
    elif scan.entry is not None:
        target = scan.entry.fields
    else:
        return
    if name not in target:
        target[name] = (number, value)


def _check_header_and_entries(scan: _Scan) -> None:
    for name in ("Author", "License"):
        if name not in scan.header:
            scan.fail(1, f"the header lacks '- {name}:'")
    if "License" in scan.header:
        scan.findings.extend(_license_findings(scan.path, *scan.header["License"]))

    for item in scan.entries:
        for name in ENTRY_FIELDS:
            if name not in item.fields:
                scan.fail(item.heading_line, f"the entry lacks '- {name}:'")
        if "License" in item.fields:
            scan.findings.extend(_license_findings(scan.path, *item.fields["License"]))

    if not any(title in SOURCE_SECTIONS for title in scan.seen_sections):
        scan.fail(1, f"no '{FIRST_PARTY}' or '{THIRD_PARTY}' section")


def _license_findings(path: Path, line: int, value: str) -> list[AttributionFinding]:
    match = LICENSE_VALUE_RE.match(value.strip())
    if match is None:
        return [AttributionFinding(path, line, "a license must be one SPDX expression in backticks")]
    expression = match.group(1)
    leftover = LICENSE_TOKEN_RE.sub("", expression).strip()
    tokens = LICENSE_TOKEN_RE.findall(expression)
    identifiers = [token for token in tokens if token not in LICENSE_OPERATORS and token not in "()"]
    if leftover or not identifiers:
        return [AttributionFinding(path, line, f"'{expression}' is not an SPDX license expression")]
    return []


def format_attribution_report(report: AttributionReport, repo_root: Path) -> str:
    """Render one line per finding, then the totals."""
    lines = [
        f"FAIL  {display_path(finding.path, repo_root)}:{finding.line}: {finding.message}"
        for finding in report.findings
    ]
    failed = len({finding.path for finding in report.findings})
    lines.append("")
    lines.append(f"{report.checked} checked, {failed} failed")
    return "\n".join(lines) + "\n"
