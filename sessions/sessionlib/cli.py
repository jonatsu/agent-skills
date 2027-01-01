"""Argument parsing only. Every decision lives in the modules this calls."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

import attrs

from sessionlib import (
    candidates,
    claude,
    codex,
    coverage,
    discovery,
    extract,
    first_reads,
    metrics,
    omp,
    renames,
    skillref,
    tuning,
)
from sessionlib.events import Session
from sessionlib.private_files import make_private_dir, write_private_text

EXIT_FAILURE = 1
EXIT_USAGE = 2


def _detection_context() -> tuple[frozenset[str], skillref.Roots]:
    """The vocabulary and roots skill detection runs with, identical for every harness.

    Built in one place because a per-harness comparison is only meaningful when every harness
    was detected against the same configuration.
    """
    return (
        discovery.installed_skill_names(),
        skillref.Roots(deployed=skillref.deployed_prefixes(discovery.skill_dirs())),
    )


def _load_claude_sessions(limit: int) -> list[Session]:
    root = discovery.claude_root()
    if not root.exists:
        print(
            f"no Claude history at {root.path} (from {root.source})",
            file=sys.stderr,
        )
        return []
    skill_names, roots = _detection_context()
    files = discovery.claude_session_files(root)
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    sessions: list[Session] = []
    for path in files[:limit]:
        session = claude.read_session(path, skill_names, roots)
        if session is not None:
            sessions.append(session)
    return sessions


def _load_codex_sessions(limit: int) -> list[Session]:
    root = discovery.codex_root()
    if not root.exists:
        print(f"no Codex history at {root.path} (from {root.source})", file=sys.stderr)
        return []
    skill_names, roots = _detection_context()
    files = discovery.codex_session_files(root)
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    sessions: list[Session] = []
    considered = files[:limit]
    for path in considered:
        session = codex.read_session(path, skill_names, roots)
        if session is not None:
            sessions.append(session)
    # Subagent and guardian threads can outnumber main sessions in Codex history. Reporting the shortfall keeps a thin result from reading as a
    # thin history.
    skipped = len(considered) - len(sessions)
    if skipped:
        print(
            f"codex: {len(sessions)} of {len(considered)} newest files are main sessions "
            f"({skipped} subagent or unreadable)",
            file=sys.stderr,
        )
    return sessions


def _load_omp_sessions(limit: int) -> list[Session]:
    root = discovery.omp_root()
    if not root.exists:
        print(f"no Oh-My-Pi history at {root.path} (from {root.source})", file=sys.stderr)
        return []
    skill_names, roots = _detection_context()
    files = discovery.omp_session_files(root)
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    sessions: list[Session] = []
    for path in files[:limit]:
        session = omp.read_session(path, skill_names, roots)
        if session is not None:
            sessions.append(session)
    return sessions


def _context_sessions(harness: str) -> list[Session]:
    """Every session in one harness's history, read in context mode, subagents included."""
    if harness == "claude":
        claude_root = discovery.claude_root()
        paths = discovery.claude_transcript_files(claude_root)
        sessions = [claude.read_session(path, context=True) for path in paths]
    else:
        codex_root = discovery.codex_root()
        paths = discovery.codex_session_files(codex_root)
        sessions = [codex.read_session(path, context=True) for path in paths]
    return [session for session in sessions if session is not None]


def _aware_datetime(value: str) -> datetime:
    """An ISO 8601 time with its UTC offset; a bare date or local time would be guesswork."""
    try:
        moment = datetime.fromisoformat(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"not an ISO 8601 time: {value}") from error
    if moment.tzinfo is None:
        raise argparse.ArgumentTypeError(
            f"{value} has no UTC offset; give a time with one, as in 2026-11-18T16:20+02:00 or Z"
        )
    return moment


def _cmd_first_reads(args: argparse.Namespace) -> int:
    if args.harness == "omp":
        # `first_reads` needs rules for each harness, and none exist for omp. `all` stays
        # Claude and Codex.
        print("first-reads has no rules for omp yet; use claude, codex or all", file=sys.stderr)
        return EXIT_USAGE
    floor = first_reads.floor_at_session_start if args.as_of_session else first_reads.current_floor
    harnesses = ("claude", "codex") if args.harness == "all" else (args.harness,)
    rows: list[first_reads.FirstRead] = []
    sessions_read = 0
    for harness in harnesses:
        for session in _context_sessions(harness):
            sessions_read += 1
            root = first_reads.session_root(session, args.exclude)
            if root is None or not first_reads.started_within(session, args.since, args.until):
                continue
            rows.extend(first_reads.counted_reads(session, root, floor))
    if not sessions_read:
        print("no session was read from the history", file=sys.stderr)
        return EXIT_FAILURE
    summary = first_reads.write(rows, Path(args.out))
    print(json.dumps(summary, indent=2))
    return 0


def load_sessions(harness: str, limit: int) -> list[Session]:
    """Load per harness, then interleave by taking `limit` from each rather than in total.

    A global newest-N would let whichever harness was used most recently crowd the other out
    entirely, and a per-harness comparison needs every side present to mean anything.
    """
    sessions: list[Session] = []
    if harness in ("claude", "all"):
        sessions.extend(_load_claude_sessions(limit))
    if harness in ("codex", "all"):
        sessions.extend(_load_codex_sessions(limit))
    if harness in ("omp", "all"):
        sessions.extend(_load_omp_sessions(limit))
    return sessions


def _cmd_extract(args: argparse.Namespace) -> int:
    sessions = load_sessions(args.harness, args.limit)
    if not sessions:
        print("no sessions read; nothing to extract", file=sys.stderr)
        return EXIT_FAILURE

    config = extract.ExtractConfig(
        window=args.window,
        repeat_threshold=args.repeat_threshold,
        budget_bytes=args.budget_bytes,
    )
    documents = [extract.session_document(session, discovery.repo_of(session.cwd), config) for session in sessions]
    index_path = extract.write(documents, Path(args.out).expanduser(), config)

    total = 0
    for document in documents:
        extraction = document["extraction"]
        if isinstance(extraction, dict):
            total += int(extraction["excerpt_bytes"])
    print(f"{len(documents)} sessions extracted to {index_path.parent}")
    print(f"excerpt bytes: {total} total, {total // len(documents)} mean")
    return 0


def _skill_renames(repository: Path) -> dict[str, str]:
    """Former skill names and their current ones, warning when the history cannot supply them."""
    try:
        history = renames.from_history(repository)
    except renames.HistoryUnavailableError as error:
        print(
            f"skill renames not followed, so a renamed skill counts as two: {error}\n"
            "name the repository that holds the skills with --skills-repo",
            file=sys.stderr,
        )
        history = {}
    return renames.resolve({**history, **renames.listed()})


def _cmd_coverage(args: argparse.Namespace) -> int:
    installed = discovery.owned_skill_names()
    sessions = load_sessions(args.harness, args.limit)
    if not sessions:
        print("no sessions read; nothing to report", file=sys.stderr)
        return EXIT_FAILURE

    report = coverage.build(
        [(s, discovery.repo_of(s.cwd)) for s in sessions],
        installed,
        discovery.installed_skill_mtimes(),
        _skill_renames(args.skills_repo),
    )
    if args.output == "json":
        print(json.dumps(attrs.asdict(report), indent=2))
        return 0

    scanned = report.sessions_scanned
    with_any = sum(report.sessions_with_any_skill.values())
    print(f"{scanned} sessions scanned, {len(installed)} skills installed")
    print(f"{with_any} sessions used at least one skill ({with_any / scanned:.0%})")
    for harness, count in sorted(report.sessions_by_harness.items()):
        used = report.sessions_with_any_skill.get(harness, 0)
        print(f"  {harness}: {used}/{count} ({used / count:.0%})")

    print(f"\nfired ({len(report.used)}):")
    for use in report.used:
        harnesses = " ".join(f"{h}={n}" for h, n in sorted(use.by_harness.items()))
        flag = "" if use.installed else "  [not installed]"
        former = f"  (was {', '.join(use.former_names)})" if use.former_names else ""
        print(f"  {use.sessions:>4}  {use.name:<34} {harnesses}{flag}{former}")

    floor = args.opportunity_floor
    unused = report.genuinely_unused(floor)
    unexercised = report.unexercised(floor)

    print(f"\nsilent, with {floor}+ sessions since it last changed ({len(unused)}):")
    for entry in unused:
        print(f"  {entry.opportunities:>4}  {entry.name}")

    print(f"\nsilent, but rewritten too recently to tell ({len(unexercised)}):")
    for entry in unexercised:
        print(f"  {entry.opportunities:>4}  {entry.name}")

    if report.fired_but_not_installed:
        print(f"\nfired but not in the installed set ({len(report.fired_but_not_installed)}):")
        for name in report.fired_but_not_installed:
            print(f"        {name}")

    print("\nby repo:")
    for repo_entry in report.by_repo:
        print(
            f"  {repo_entry.sessions_with_skill:>4}/{repo_entry.sessions:<4} "
            f"({repo_entry.share:>4.0%})  {repo_entry.repo}"
        )

    print(
        "\nSilence has at least three causes and this report separates only one of them.\n"
        "Recency it can measure: a skill rewritten after every scanned session had no\n"
        "chance. Topic mismatch it cannot: a Nix skill sees no opportunity in two hundred\n"
        "sessions spent in an unrelated repository, and those sessions still count as\n"
        "opportunities above. Nor can it see a skill deliberately reserved for explicit\n"
        "invocation. Reading the silence as a description defect needs a judge; this\n"
        "counts, and does not diagnose."
    )
    return 0


def _cmd_candidates(args: argparse.Namespace) -> int:
    """Write one labelling sheet per skill, plus an index of what to answer."""
    sessions = load_sessions("all", args.limit)
    if not sessions:
        print("no sessions read; nothing to offer", file=sys.stderr)
        return EXIT_FAILURE

    pairs = [(s, discovery.repo_of(s.cwd)) for s in sessions]
    out_dir = Path(args.out).expanduser()
    make_private_dir(out_dir)
    former_names = _skill_renames(args.skills_repo)

    sheet: list[dict[str, object]] = []
    for skill in args.skill:
        # A session where the skill already fired is not a question worth asking.
        eligible = [(s, r) for s, r in pairs if not candidates.already_fired(s, skill, former_names)]
        picked = candidates.rank(skill, eligible, limit=args.per_skill)
        for candidate in picked:
            sheet.append(
                {
                    **attrs.asdict(candidate),
                    # Left blank on purpose: this file is the thing a human edits.
                    "label": "",
                    "note": "",
                }
            )
        print(f"{skill:<30} {len(picked)} candidate(s) from {len(eligible)} eligible sessions")

    path = out_dir / "labels.json"
    write_private_text(path, json.dumps(sheet, indent=2) + "\n")
    print(f"\n{len(sheet)} candidates written to {path}")
    print('label each with "should-have-fired", "correctly-quiet", or "cant-tell"')
    return 0


def _cmd_measure(args: argparse.Namespace) -> int:
    sessions = _load_claude_sessions(args.limit)
    if not sessions:
        print("no sessions read; nothing to measure", file=sys.stderr)
        return EXIT_FAILURE

    points = tuning.sweep(
        sessions,
        windows=[int(w) for w in args.windows.split(",")],
        thresholds=[int(t) for t in args.thresholds.split(",")],
    )
    if args.output == "json":
        print(json.dumps([attrs.asdict(p) for p in points], indent=2))
        return 0

    print(f"corpus: {len(sessions)} sessions")
    header = f"{'win':>4} {'thr':>4} {'median':>10} {'p90':>10} {'kept':>7} {'gaps':>6} {'anchors':>8}"
    print(header)
    for point in points:
        print(
            f"{point.window:>4} {point.repeat_threshold:>4} "
            f"{point.median_excerpt_bytes:>10} {point.p90_excerpt_bytes:>10} "
            f"{point.median_kept_share:>7.3f} {point.median_gaps:>6} {point.median_anchors:>8}"
        )
    return 0


def _cmd_stats(args: argparse.Namespace) -> int:
    sessions = _load_claude_sessions(args.limit)
    if not sessions:
        return EXIT_FAILURE
    for session in sessions:
        computed = metrics.compute(session)
        print(f"{session.session_id}  fidelity={computed.error_fidelity}")
        for metric_id in computed.ids():
            print(f"  {metric_id} = {computed.get(metric_id)}")
    return 0


def _add_format_arguments(command: argparse.ArgumentParser) -> None:
    """Add `--output text|json` and `--json`, its house spelling; the two set one value."""
    command.add_argument(
        "--output",
        choices=("text", "json"),
        default="text",
        help="report format: text, or json for scripts (default text)",
    )
    command.add_argument(
        "--json",
        action="store_const",
        const="json",
        dest="output",
        default=argparse.SUPPRESS,
        help="same as --output json",
    )


def _add_skills_repo_argument(command: argparse.ArgumentParser) -> None:
    command.add_argument(
        "--skills-repo",
        type=Path,
        default=Path(),
        metavar="DIR",
        help="Git checkout that holds the skills; its history shows renames (default: here)",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sessions",
        description="Extract structured evidence from local agent session history.",
        epilog="exit codes: 0 done, 1 no session was read from the history, 2 the invocation was wrong.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    measure = sub.add_parser("measure", help="sweep selection parameters over real sessions")
    measure.add_argument("--limit", type=int, default=40, help="newest N sessions (default 40)")
    measure.add_argument("--windows", default="0,1,2,3", help="comma-separated window sizes")
    measure.add_argument("--thresholds", default="2,3,4,6", help="comma-separated repeat thresholds")
    _add_format_arguments(measure)
    measure.set_defaults(func=_cmd_measure)

    stats = sub.add_parser("stats", help="print whole-session metrics")
    stats.add_argument("--limit", type=int, default=1, help="newest N sessions (default 1)")
    stats.set_defaults(func=_cmd_stats)

    extract_cmd = sub.add_parser("extract", help="write metrics and excerpts for judging")
    extract_cmd.add_argument("--out", "--output-dir", dest="out", required=True, help="output directory")
    extract_cmd.add_argument(
        "--harness", choices=("claude", "codex", "omp", "all"), default="all", help="which history"
    )
    extract_cmd.add_argument("--limit", type=int, default=20, help="newest N sessions per harness (default 20)")
    extract_cmd.add_argument("--window", type=int, default=extract.DEFAULT_WINDOW)
    extract_cmd.add_argument("--repeat-threshold", type=int, default=extract.DEFAULT_REPEAT_THRESHOLD)
    extract_cmd.add_argument(
        "--budget-bytes",
        type=int,
        default=extract.DEFAULT_BUDGET_BYTES,
        help=f"per-session excerpt target; 0 disables (default {extract.DEFAULT_BUDGET_BYTES})",
    )
    extract_cmd.set_defaults(func=_cmd_extract)

    cover = sub.add_parser("coverage", help="which installed skills actually fire")
    cover.add_argument("--harness", choices=("claude", "codex", "omp", "all"), default="all", help="which history")
    cover.add_argument("--limit", type=int, default=10_000, help="newest N sessions per harness (default: all)")
    cover.add_argument(
        "--opportunity-floor",
        type=int,
        default=20,
        help="sessions since a skill last changed before silence means anything (default 20)",
    )
    _add_skills_repo_argument(cover)
    _add_format_arguments(cover)
    cover.set_defaults(func=_cmd_coverage)

    cand = sub.add_parser("candidates", help="sessions worth asking a human about, per skill")
    cand.add_argument("--out", "--output-dir", dest="out", required=True, help="output directory")
    cand.add_argument("--skill", action="append", required=True, help="skill to build candidates for; repeatable")
    cand.add_argument("--per-skill", type=int, default=3, help="sessions per skill (default 3)")
    cand.add_argument("--limit", type=int, default=10_000, help="newest N sessions per harness (default: all)")
    _add_skills_repo_argument(cand)
    cand.set_defaults(func=_cmd_candidates)

    reads = sub.add_parser(
        "first-reads",
        help="where each Markdown document's path was visible before its first read",
        description=(
            "Write one row per in-repository Markdown read to OUT/first-reads.jsonl and the"
            " per-harness totals to OUT/totals.json, and print the totals."
        ),
    )
    reads.add_argument("--out", "--output-dir", dest="out", required=True, help="output directory")
    reads.add_argument("--harness", choices=("claude", "codex", "omp", "all"), default="all", help="which history")
    reads.add_argument(
        "--since",
        type=_aware_datetime,
        help="sessions started at or after, as ISO 8601 with offset",
    )
    reads.add_argument("--until", type=_aware_datetime, help="sessions started before, as ISO 8601 with offset")
    reads.add_argument(
        "--exclude",
        action="append",
        default=[],
        metavar="FRAGMENT",
        help="skip sessions whose directory contains FRAGMENT; repeatable",
    )
    reads.add_argument(
        "--as-of-session",
        action="store_true",
        help="compare with the instruction file committed when each session started",
    )
    reads.set_defaults(func=_cmd_first_reads)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result: int = args.func(args)
    return result


if __name__ == "__main__":
    sys.exit(main())
