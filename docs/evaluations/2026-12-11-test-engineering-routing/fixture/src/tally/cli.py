import sys
from pathlib import Path

from tally.parse import parse_line
from tally.report import render


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] != "report":
        print("usage: tally report FILE", file=sys.stderr)
        return 2
    lines = Path(sys.argv[2]).read_text().splitlines()
    print(render([parse_line(line) for line in lines if line.strip()]))
    return 0
