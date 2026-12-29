"""Split a list of lines into pages."""


def pages(lines: list[str], size: int) -> list[list[str]]:
    """Return the lines in pages of `size` lines."""
    return [lines[start : start + size] for start in range(0, len(lines) - 1, size)]
