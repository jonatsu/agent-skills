"""Recognising a skill from what a tool call touched, and how strongly.

Shared by both readers on purpose. Each harness has its own *additional* signal — Claude
Code records an explicit `Skill` tool call, Codex records nothing — but the path signal must
be identical on both sides, or a per-harness comparison measures the detectors instead of
the behaviour.

**Three consumers need different answers from this, which is why it reports observations
rather than a name.** Coverage asks whether a skill fired and can tolerate an optimistic
count. A harness contamination check asks whether an arm loaded something forbidden, where a
concealed match is the one that invalidates the run. Between them sits lifecycle, which needs
to distinguish "no evidence" from "evidence of nothing".
"""

from __future__ import annotations

import enum
import re
from pathlib import Path

import attrs


class Operation(enum.StrEnum):
    """What the call contract says was attempted, independent of what came back.

    Recognised from the call alone: an unpaired `cat <skill>` is still a READ, because the
    contract establishes the attempt. Demoting it to REFERENCE would discard the fact that a
    read was tried, which is exactly what a contamination check needs to see.
    """

    INVOCATION = "invocation"
    READ = "read"
    REFERENCE = "reference"


class Delivery(enum.StrEnum):
    """What reached the model. **Not** the exit status.

    `head -n 0 SKILL.md` exits 0 delivering nothing, and
    `sed -n '1p;2q1' SKILL.md` exits 1 delivering a line. Exit status establishes neither
    delivery nor its absence, so the two are separate fields and a rule keyed on one must
    not be read as covering the other.
    """

    DELIVERED = "delivered"
    PARTIAL = "partial"
    NONE = "none"
    UNKNOWN = "unknown"


class Outcome(enum.StrEnum):
    """Execution status, kept apart from delivery."""

    SUCCEEDED = "succeeded"
    FAILED = "failed"
    UNKNOWN = "unknown"


class RootKind(enum.StrEnum):
    """Where a matched path resolved — the classified target, not proof bytes arrived.

    REPO_SOURCE is reported, never silently dropped. Excluding it from *coverage credit* is
    correct: reading a skill's source is working on the skill, so counting it would inflate the
    figure for the repository that holds the source. Excluding it from a
    *contamination* check would be wrong, because forbidden source delivers the instructions
    the deployed copy would.
    """

    DEPLOYED = "deployed"
    CANDIDATE_MOUNT = "candidate_mount"
    REPO_SOURCE = "repo_source"
    UNRESOLVED = "unresolved"


class Fidelity(enum.StrEnum):
    """How the outcome was established. Codex infers where Claude has a flag."""

    STRUCTURED = "structured"
    INFERRED = "inferred"


@attrs.frozen
class SkillObservation:
    """One witnessed interaction with one skill. Never more than was witnessed."""

    skill: str
    operation: Operation
    delivery: Delivery
    outcome: Outcome
    fidelity: Fidelity
    seq: int
    operand_index: int = 0
    root: str | None = None
    root_kind: RootKind = RootKind.UNRESOLVED

    @property
    def credits_coverage(self) -> bool:
        """Witnessed delivery: a recognised operation, bytes delivered, a deployed root.

        The strict reading. A reference, an unknown delivery, or a repository-source read does
        not count. Use this where a concealed match is the expensive error.
        """
        return (
            self.operation in (Operation.INVOCATION, Operation.READ)
            and self.delivery is Delivery.DELIVERED
            and self.root_kind is RootKind.DEPLOYED
        )

    @property
    def attempted_use(self) -> bool:
        """Witnessed attempt: as above, but an unknown delivery still counts. A skill was read.

        The two differ only where delivery could not be attributed, and that is not a rare
        corner. One command reading several files reports one output stream, so no operand can
        claim it. That withholds credit from many Codex reads and from none of Claude's, because
        Claude's typed read carries a single operand and Codex reaches skills through `cat`.

        **Reporting the strict count per harness therefore compares the harnesses' shells, not
        their skill use.** This property exists because coverage asks whether a skill fired at
        all, which the module docstring notes can tolerate an optimistic count. A contamination
        check cannot, and must keep using `credits_coverage`.

        `Delivery.NONE` is still excluded: a clean exit that produced no output established that
        nothing arrived, which is evidence rather than an absence of it.
        """
        return (
            self.operation in (Operation.INVOCATION, Operation.READ)
            and self.delivery is not Delivery.NONE
            and self.root_kind is RootKind.DEPLOYED
        )


@attrs.frozen
class Roots:
    """Where skills may legitimately be read from, supplied by the caller.

    **The detector never defaults a root.** With no configuration it resolves every match to
    UNRESOLVED rather than guessing, which is conservative when crediting coverage. It is
    *not* sufficient for clearing contamination, because "nothing forbidden happened" and
    "the detector was not configured" then look identical — so `configured` travels with the
    result and a consumer needing a negative verdict must check it.
    """

    deployed: tuple[str, ...] = ()
    candidate_mount: tuple[str, ...] = ()
    repo_source: tuple[str, ...] = ()

    @property
    def configured(self) -> bool:
        return bool(self.deployed or self.candidate_mount or self.repo_source)

    def classify(self, path: str) -> tuple[str | None, RootKind]:
        """Longest matching root wins, so a nested root is not shadowed by its parent."""
        best: tuple[str, RootKind] | None = None
        for kind, roots in (
            (RootKind.DEPLOYED, self.deployed),
            (RootKind.CANDIDATE_MOUNT, self.candidate_mount),
            (RootKind.REPO_SOURCE, self.repo_source),
        ):
            for root in roots:
                if path.startswith(root) and (best is None or len(root) > len(best[0])):
                    best = (root, kind)
        if best is None:
            return None, RootKind.UNRESOLVED
        return best


def deployed_prefixes(roots: list[Path]) -> tuple[str, ...]:
    """Directory prefixes under which reading a SKILL.md means *using* the skill.

    A root inside the home directory is also matched as `~/...`, which is how a shell command
    may spell it.
    """
    home = Path.home()
    spelled = [str(root) for root in roots]
    spelled += [f"~/{root.relative_to(home)}" for root in roots if root.is_relative_to(home)]
    return tuple(f"{root}/" for root in spelled)


# Oh-My-Pi addresses an installed skill as `skill://<name>[/<file>]` and resolves it itself,
# so the operand is a harness URL rather than a path under any root.
SKILL_URL_PREFIX = "skill://"


def skill_from_url(value: str) -> str | None:
    """The skill a harness-native `skill://<name>[/<file>]` address names, or None."""
    if not value.startswith(SKILL_URL_PREFIX):
        return None
    return value[len(SKILL_URL_PREFIX) :].split("/", 1)[0] or None


SKILL_FILE = "SKILL.md"

# A skill folder directly under a root, and the start of what follows it. A leading dot is
# excluded because it marks a platform's own folder, such as Codex's `.system`.
_FOLDER_UNDER_ROOT = r"([A-Za-z0-9_][\w.-]*)/(SKILL\.md\b)?"


def _skill_from_path(path: str, skill_names: frozenset[str], root: str) -> str | None:
    """The skill a path names, given the root it sits under.

    A folder read for its SKILL.md is a skill whether or not it is still installed. Requiring
    a currently installed name dropped every Codex read of a skill that was renamed later.
    """
    name, _, rest = path[len(root) :].partition("/")
    if name in skill_names or (rest == SKILL_FILE and not name.startswith(".")):
        return name
    return None


def observe_path(
    path: str,
    skill_names: frozenset[str],
    roots: Roots,
    *,
    seq: int,
    operand_index: int = 0,
    operation: Operation = Operation.REFERENCE,
    delivery: Delivery = Delivery.UNKNOWN,
    outcome: Outcome = Outcome.UNKNOWN,
    fidelity: Fidelity = Fidelity.INFERRED,
) -> SkillObservation | None:
    """Build an observation for one already-resolved path.

    Args:
        path: The operand to classify, as the tool call recorded it.
        skill_names: Names this path may resolve to.
        roots: Where the path may legitimately sit.
        seq: Position in the stream, so an observation can be lined up with an excerpt line.
        operand_index: Position within a single call's operands, which is what orders two
            reads by one command.
        operation: What the call contract establishes was attempted.
        delivery: What reached the model. Never derived from `outcome`.
        outcome: Execution status. Never derived from `delivery`.
        fidelity: Whether the caller read the outcome from a flag or inferred it.

    Returns:
        The observation, or None when the path names no known skill or sits under no known
        root. None means *not recognised*, never *not a skill load*.
    """
    root, root_kind = roots.classify(path)
    skill = _skill_from_path(path, skill_names, root) if root else None
    if skill is None:
        return None
    return SkillObservation(
        skill=skill,
        operation=operation,
        delivery=delivery,
        outcome=outcome,
        fidelity=fidelity,
        seq=seq,
        operand_index=operand_index,
        root=root,
        root_kind=root_kind,
    )


def first_skill(arguments: str, skill_names: frozenset[str], roots: Roots) -> str | None:
    """The single name used to label a stream event, where one label is all there is room for.

    The event stream carries one `skill` per event because an excerpt line names one skill;
    the full graded set lives on the session. This is a display choice, and a consumer
    deciding anything — coverage, lifecycle, contamination — reads the observations instead.
    """
    observations = observe_arguments(arguments, skill_names, roots, seq=0)
    return observations[0].skill if observations else None


def observe_arguments(
    arguments: str,
    skill_names: frozenset[str],
    roots: Roots,
    *,
    seq: int,
) -> tuple[SkillObservation, ...]:
    """Every skill a tool call's arguments mention, as REFERENCE observations.

    **Every match is returned, not the first.** A command touching two skills used to report
    one; longest-name-first made that loss deterministic without making it correct. Under-
    reporting is tolerable for coverage and unacceptable for contamination, where the
    concealed match is the one that invalidates the run.

    Matched against tool-call arguments only, never session text. Codex injects the whole
    installed-skill catalogue into every session preamble, so matching prose would report
    every skill as used, always.
    """
    if not roots.configured:
        return ()
    found: list[SkillObservation] = []
    seen: set[str] = set()
    for root in (*roots.deployed, *roots.candidate_mount, *roots.repo_source):
        if root not in arguments:
            continue
        named = {(match[1], match[2] or "") for match in re.finditer(re.escape(root) + _FOLDER_UNDER_ROOT, arguments)}
        # Longest name first, then by name: a total order, so two runs over the same history
        # label an event with the same skill.
        for name, rest in sorted(named, key=lambda pair: (-len(pair[0]), pair)):
            if name in seen:
                continue
            observation = observe_path(f"{root}{name}/{rest}", skill_names, roots, seq=seq, operand_index=len(found))
            if observation is not None:
                seen.add(name)
                found.append(observation)
    return tuple(found)
