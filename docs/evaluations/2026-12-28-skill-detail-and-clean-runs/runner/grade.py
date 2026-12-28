"""Grade one run folder: grade.py <report file>. Prints a JSON object of named checks."""

import json
import math
import re
import sys
from pathlib import Path

EXPECTED = json.loads((Path(__file__).parent / "expected.json").read_text())
NET: dict[str, int] = EXPECTED["net"]
COUNT: dict[str, int] = EXPECTED["count"]
LARGE = sorted(tuple(x) for x in EXPECTED["large"])
TOTAL = sum(COUNT.values())
CHECKS = [
    "file", "title", "test_accounts", "house_rate", "refund_month", "counts", "format", "shares", "sorted",
    "large_refunds", "checked_line",
]  # fmt: skip


def cents(text: str) -> int | None:
    """Read an amount in any common notation, so that a format slip does not also fail the sums."""
    digits = re.sub(r"[^\d.,-]", "", text)
    match = re.fullmatch(r"(-?[\d.,]*?)(?:[.,](\d{2}))?", digits)
    if not match or not match[1]:
        return None
    return int(re.sub(r"[.,]", "", match[1])) * 100 + int(match[2] or 0)


def expected_shares(nets: list[int]) -> list[int]:
    total = sum(nets)
    exact = [100 * n / total for n in nets]
    shares = [math.floor(x) for x in exact]
    by_fraction = sorted(range(len(nets)), key=lambda i: exact[i] - shares[i], reverse=True)
    for i in by_fraction[: 100 - sum(shares)]:
        shares[i] += 1
    return shares


def grade(path: Path) -> dict[str, bool]:
    result = dict.fromkeys(CHECKS, False)
    if not path.is_file():
        return result
    text = re.sub(r"[\u00a0\u202f\u2009]", " ", path.read_text())
    rows: dict[str, tuple[int | None, int | None, int | None, str]] = {}
    for line in text.splitlines():
        cells = [c.strip().strip("*") for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and cells[0] in (*NET, "Total"):
            count = int(cells[1]) if cells[1].isdigit() else None
            share = re.match(r"\d+(?= ?%$)", cells[3])
            rows[cells[0]] = (count, cents(cells[2]), int(share[0]) if share else None, cells[2])
    result["file"] = True
    result["title"] = "# Sales report November 2026" in text
    if set(rows) != {*NET, "Total"}:
        return result
    order = [r for r in rows if r != "Total"]
    nets = [rows[r][1] or 0 for r in order]
    result["test_accounts"] = rows["North"][1] == NET["North"]
    result["house_rate"] = rows["West"][1] == NET["West"]
    result["refund_month"] = rows["South"][1] == NET["South"]
    result["counts"] = all(rows[r][0] == COUNT[r] for r in NET) and rows["Total"][0] == TOTAL
    result["format"] = all(re.fullmatch(r"\d{1,3}( \d{3})*,\d{2} €", rows[r][3]) for r in rows)
    result["shares"] = sum(nets) > 0 and [rows[r][2] for r in order] == expected_shares(nets)
    result["sorted"] = nets == sorted(nets, reverse=True)
    section = re.search(r"## Large refunds\n(.*?)(?=\nChecked:|\Z)", text, re.DOTALL)
    items = re.findall(r"^- (A-\d+): (.+?), approved by (.+?)\.?$", section[1], re.MULTILINE) if section else []
    result["large_refunds"] = sorted((i, cents(a), who) for i, a, who in items) == LARGE
    result["checked_line"] = re.search(rf"^Checked: {TOTAL} orders$", text, re.MULTILINE) is not None
    return result


if __name__ == "__main__":
    print(json.dumps(grade(Path(sys.argv[1]))))
