"""Tests for the shared fenced-block scanner."""

from skill_checks.fences import fenced_blocks, unfenced_lines


def test_a_fence_of_the_other_character_does_not_close() -> None:
    (block,) = fenced_blocks("~~~\n```\ntext\n~~~\nafter\n")

    assert (block.opening_line, block.closing_line, block.body) == (1, 4, ("```", "text"))


def test_an_unclosed_fence_runs_to_the_last_line() -> None:
    text = "before\n```\nbody\n"

    (block,) = fenced_blocks(text)

    assert block.closing_line == 3
    assert unfenced_lines(text) == [(1, "before")]


def test_unfenced_lines_keep_their_original_numbers() -> None:
    text = "one\n```\nhidden\n```\nfive\n"

    assert unfenced_lines(text) == [(1, "one"), (5, "five")]
