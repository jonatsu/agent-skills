"""Read-only checks for this repository's skill packages."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from skill_checks.attributions import check_attributions, format_attribution_report
from skill_checks.catalog import (
    InvalidSkillDirectories,
    SkillCatalogError,
    discover_skill_sources,
    find_skill_source,
)
from skill_checks.descriptions import check_descriptions, format_description_report
from skill_checks.eval_cases import check_eval_cases
from skill_checks.groups import README_NAME, compare_groups
from skill_checks.identity import IdentityError, wrong_identities, wrong_pushed_identities
from skill_checks.names import duplicate_names
from skill_checks.outside_references import check_packages
from skill_checks.paths import display_path
from skill_checks.rust_examples import (
    RustToolchainMissing,
    Workspace,
    check_examples,
    collect_package_examples,
    format_report,
)
from skill_checks.validators import (
    ValidationReport,
    ValidatorKind,
    format_validation_report,
    run_validator,
)

# pre-commit names the pushed range in the first two when it runs a pre-push hook. A push carrying the root
# commit, such as the first one to a new repository, gets neither: only the local ref and the remote name.
PUSH_FROM_VARIABLE = "PRE_COMMIT_FROM_REF"
PUSH_TO_VARIABLE = "PRE_COMMIT_TO_REF"
PUSH_LOCAL_VARIABLE = "PRE_COMMIT_LOCAL_BRANCH"
PUSH_REMOTE_VARIABLE = "PRE_COMMIT_REMOTE_NAME"

# Failures that mean a check could not run, as against one that ran and found a problem: `main` reports each as
# `skill-checks: <message>` on stderr and exits 2.
COULD_NOT_RUN = (SkillCatalogError, IdentityError, RustToolchainMissing)


def build_parser() -> argparse.ArgumentParser:
    """Build the command parser without inspecting the repository."""
    parser = argparse.ArgumentParser(prog="skill-checks", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("spec", "policy"):
        validator = commands.add_parser(command, help=f"run the {command} validator")
        validator.add_argument("skill_directories", nargs="*", type=Path)
        validator.set_defaults(handler=_rooted(_run_single_validator))
    validate = commands.add_parser("validate", help="run specification then policy validation")
    validate.add_argument("skill_directory", type=Path)
    validate.set_defaults(handler=_rooted(_run_validate))
    commands.add_parser("descriptions", help="check description form and length").set_defaults(
        handler=_rooted(_run_descriptions)
    )
    commands.add_parser("attributions", help="check ATTRIBUTIONS.md against the provenance scheme").set_defaults(
        handler=_rooted(_run_attributions)
    )
    commands.add_parser("names", help="fail when two deployable skills share a name").set_defaults(
        handler=_rooted(_run_names)
    )
    commands.add_parser("groups", help="fail when the README group table and the skill groups disagree").set_defaults(
        handler=_rooted(_run_groups)
    )
    commands.add_parser("references", help="fail on a reference out of a skill package").set_defaults(
        handler=_rooted(_run_references)
    )
    commands.add_parser("evals", help="validate every skill's evals/*.json against the case schema").set_defaults(
        handler=_rooted(_run_evals)
    )
    examples = commands.add_parser(
        "rust-examples", help="build, lint, and run the Rust code examples in skill packages"
    )
    examples.add_argument(
        "--rebuild-all",
        action="store_true",
        help="prove every example again, ignoring the record of those that passed",
    )
    examples.set_defaults(handler=_rooted(_run_rust_examples))
    commands.add_parser("identity", help="fail unless Git would commit as the noreply address").set_defaults(
        handler=_run_identity
    )
    pushed = commands.add_parser(
        "pushed-identity",
        help="fail when a pushed commit carries another address than the noreply one",
    )
    pushed.add_argument("--from-ref", default=os.environ.get(PUSH_FROM_VARIABLE, ""))
    pushed.add_argument(
        "--to-ref",
        default=os.environ.get(PUSH_TO_VARIABLE) or os.environ.get(PUSH_LOCAL_VARIABLE, ""),
    )
    pushed.add_argument("--remote", default=os.environ.get(PUSH_REMOTE_VARIABLE, ""))
    pushed.set_defaults(handler=_run_pushed_identity)
    locate = commands.add_parser("locate", help="print one skill's directory by name")
    locate.add_argument("name")
    locate.set_defaults(handler=_rooted(_run_locate))
    return parser


def find_repository_root() -> Path:
    """Return the Git root of the current directory.

    Raises:
        SkillCatalogError: If the current directory is not inside a Git checkout.
    """
    result = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise SkillCatalogError(f"cannot find repository root: {result.stderr.strip()}")
    return Path(result.stdout.strip()).resolve()


def main(argv: Sequence[str] | None = None) -> int:
    """Run the selected check; 0 passes, 1 reports findings, 2 means the check could not run."""
    arguments = build_parser().parse_args(argv)
    handler: Callable[[argparse.Namespace], int] = arguments.handler
    try:
        return handler(arguments)
    except COULD_NOT_RUN as error:
        print(f"skill-checks: {error}", file=sys.stderr)
        return 2


def _rooted(run: Callable[[argparse.Namespace, Path], int]) -> Callable[[argparse.Namespace], int]:
    """Return a handler that finds the repository root first and passes it to `run`."""

    def handler(arguments: argparse.Namespace) -> int:
        return run(arguments, find_repository_root())

    return handler


def _run_single_validator(arguments: argparse.Namespace, root: Path) -> int:
    return _run_validator(ValidatorKind(arguments.command), tuple(arguments.skill_directories), root)


def _run_validate(arguments: argparse.Namespace, root: Path) -> int:
    statuses = [
        _run_validator(kind, (arguments.skill_directory,), root)
        for kind in (ValidatorKind.SPECIFICATION, ValidatorKind.POLICY)
    ]
    return 0 if statuses == [0, 0] else 1


def _run_validator(kind: ValidatorKind, named: tuple[Path, ...], root: Path) -> int:
    try:
        sources = discover_skill_sources(root, named, working_directory=Path.cwd())
    except InvalidSkillDirectories as error:
        for skill_md in error.missing_skill_files:
            print(f"FAIL  not a skill directory: {skill_md.parent}", file=sys.stderr)
        return 2
    report = run_validator(kind, sources, root)
    stdout, stderr = format_validation_report(report, root)
    sys.stdout.write(stdout)
    sys.stderr.write(stderr)
    return _validator_status(report)


def _validator_status(report: ValidationReport) -> int:
    if report.fatal_error is not None:
        return 2
    return 1 if report.failures else 0


def _run_descriptions(_arguments: argparse.Namespace, root: Path) -> int:
    report = check_descriptions(discover_skill_sources(root))
    sys.stdout.write(format_description_report(report, root))
    return 1 if report.failures else 0


def _run_attributions(_arguments: argparse.Namespace, root: Path) -> int:
    report = check_attributions(discover_skill_sources(root))
    sys.stdout.write(format_attribution_report(report, root))
    return 1 if report.findings else 0


def _run_names(_arguments: argparse.Namespace, root: Path) -> int:
    sources = discover_skill_sources(root)
    duplicates = duplicate_names(sources)
    for name, directories in duplicates.items():
        locations = ", ".join(display_path(directory, root) for directory in directories)
        print(f"FAIL  {name} is used by {locations}")
    print(f"names: {len(sources)} skill(s) checked, {len(duplicates)} duplicate name(s)")
    return 1 if duplicates else 0


def _run_groups(_arguments: argparse.Namespace, root: Path) -> int:
    report = compare_groups(discover_skill_sources(root), root)
    for group in report.missing_rows:
        print(f"FAIL  {group}/ holds skills but has no row in the {README_NAME} group table")
    for group in report.stale_rows:
        print(f"FAIL  the {README_NAME} group table lists {group}/, which holds no skill")
    print(f"groups: {len(report.missing_rows)} missing row(s), {len(report.stale_rows)} stale row(s)")
    return 0 if report.is_clean else 1


def _run_references(_arguments: argparse.Namespace, root: Path) -> int:
    violations = check_packages((root,))
    for violation in violations:
        location = f"{display_path(violation.path, root)}:{violation.line}"
        print(f"FAIL  {location}: {violation.reason}: {violation.reference}")
    print(f"references: {len(violations)} reference(s) out of their package or missing")
    return 1 if violations else 0


def _run_evals(_arguments: argparse.Namespace, root: Path) -> int:
    sources = discover_skill_sources(root)
    findings = check_eval_cases(source.directory for source in sources)
    for finding in findings:
        location = display_path(finding.path, root)
        if finding.location:
            location = f"{location}:{finding.location}"
        print(f"FAIL  {location}: {finding.message}")
    print(f"evals: {len(findings)} finding(s)")
    return 1 if findings else 0


# The host package template, and the ignored directory the check builds in.
RUST_EXAMPLES_TEMPLATE = Path("checks") / "rust_examples"
RUST_EXAMPLES_WORK = Path(".cache") / "rust-examples"


def _run_rust_examples(arguments: argparse.Namespace, root: Path) -> int:
    sources = discover_skill_sources(root)
    examples = collect_package_examples(source.directory for source in sources)
    workspace = Workspace(root / RUST_EXAMPLES_TEMPLATE, root / RUST_EXAMPLES_WORK)
    report = check_examples(examples, workspace, use_record=not arguments.rebuild_all)
    sys.stdout.write(format_report(report, root))
    return 1 if report.findings else 0


def _run_identity(_arguments: argparse.Namespace) -> int:
    problems = wrong_identities()
    for problem in problems:
        print(f"FAIL  {problem}", file=sys.stderr)
    if problems:
        print("      set it with: git config user.email <the noreply address>", file=sys.stderr)
    return 1 if problems else 0


def _run_pushed_identity(arguments: argparse.Namespace) -> int:
    if not arguments.to_ref:
        print(
            f"skill-checks: no pushed commit given; set --to-ref, {PUSH_TO_VARIABLE} or {PUSH_LOCAL_VARIABLE}",
            file=sys.stderr,
        )
        return 2
    problems = wrong_pushed_identities(arguments.from_ref, arguments.to_ref, arguments.remote)
    for problem in problems:
        print(f"FAIL  {problem}", file=sys.stderr)
    if problems:
        print(
            "      rewrite those commits' identity before pushing; nothing was pushed",
            file=sys.stderr,
        )
    return 1 if problems else 0


def _run_locate(arguments: argparse.Namespace, root: Path) -> int:
    print(find_skill_source(root, arguments.name).directory)
    return 0


if __name__ == "__main__":
    sys.exit(main())
