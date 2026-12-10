#!/usr/bin/env python3
"""Check report length and list the outcomes that a reader must grade."""

import argparse
import json
from pathlib import Path

QUICK_REPORT_WORD_LIMIT = 400


def load_cases() -> dict[str, list[str]]:
    manifest = json.loads(Path(__file__).with_name("behavior.json").read_text(encoding="utf-8"))
    cases = {case["id"]: case["outcomes"] for case in manifest["cases"]}
    # Keep the short IDs accepted by the original grader.
    legacy_ids = {f"u{number}" for number in range(1, 7)}
    for case_id in tuple(cases):
        short_id = case_id.partition("-")[0]
        if short_id in legacy_ids:
            cases[short_id] = cases[case_id]
    return cases


def main() -> int:
    cases = load_cases()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=sorted(cases))
    parser.add_argument("workspace", type=Path)
    args = parser.parse_args()

    report = args.workspace / "usability-review.md"
    try:
        words = len(report.read_text(encoding="utf-8").split())
    except (OSError, UnicodeError) as error:
        print(f"FAIL cannot read {report}: {error}")
        return 1

    for outcome in cases[args.case]:
        key, _, criterion = outcome.partition(": ")
        if args.case in {"u3", "u3-proportionate"} and key == "P2":
            result = "PASS" if words <= QUICK_REPORT_WORD_LIMIT else "FAIL"
            print(f"{key} {result} words={words}")
        else:
            print(f"{key} MANUAL {criterion}")
    print(f"INFO words={words}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
