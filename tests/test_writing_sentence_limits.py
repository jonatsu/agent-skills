"""Several skills carry the same guide for the length of a sentence; this keeps the copies in step.

`plain-language-writing` holds the guide. `documentation-architecture` and `session-handoff` restate it, so that neither
depends on an agent also loading `plain-language-writing`.
"""

from __future__ import annotations

import re
import unittest

from skill_locator import skill_directory

SOURCE = ("plain-language-writing", "SKILL.md")
COPIES = (
    ("documentation-architecture", "references/writing-rules.md"),
    ("session-handoff", "SKILL.md"),
)
GUIDE = re.compile(r"About (\d+) words for an instruction and (\d+) for an explanation is a guide")


def guide_in(text: str) -> list[tuple[int, int]]:
    flat = " ".join(text.split())
    return [(int(match.group(1)), int(match.group(2))) for match in GUIDE.finditer(flat)]


def guide_of(skill: str, relative_path: str) -> list[tuple[int, int]]:
    return guide_in((skill_directory(skill) / relative_path).read_text(encoding="utf-8"))


class SentenceGuideStaysInStep(unittest.TestCase):
    def test_guide_is_found_across_a_line_break(self) -> None:
        text = "About 20 words for an\ninstruction and 25 for an explanation is a guide. A report has 300 words."
        self.assertEqual(guide_in(text), [(20, 25)])

    def test_source_states_the_guide_once(self) -> None:
        self.assertEqual(len(guide_of(*SOURCE)), 1, f"{SOURCE[0]} should state the guide exactly once")

    def test_copies_match_the_source(self) -> None:
        expected = guide_of(*SOURCE)
        for skill, relative_path in COPIES:
            with self.subTest(skill=skill, file=relative_path):
                self.assertEqual(
                    guide_of(skill, relative_path),
                    expected,
                    f"{skill}/{relative_path} drifted from {SOURCE[0]}; update every copy",
                )


if __name__ == "__main__":
    unittest.main()
