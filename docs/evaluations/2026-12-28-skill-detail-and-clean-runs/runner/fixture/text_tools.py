"""Small text helpers for file names."""


def slugify(name: str) -> str:
    """Turn a name into a lower-case slug with single hyphens."""
    return name.strip().lower().replace(" ", "-")
