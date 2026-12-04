"""ISBN parsing and validation."""


def normalize(raw: str) -> str:
    """Return the ISBN-13 digits of raw, or raise ValueError."""
    digits = raw.replace("-", "").replace(" ", "")
    if len(digits) == 10:
        digits = to_isbn13(digits)
    if len(digits) != 13 or not digits.isdigit():
        raise ValueError(f"not an ISBN: {raw}")
    if check_digit13(digits[:12]) != digits[12]:
        raise ValueError(f"bad check digit: {raw}")
    return digits


def check_digit13(first12: str) -> str:
    total = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(first12))
    return str((10 - total % 10) % 10)


def to_isbn13(isbn10: str) -> str:
    core = "978" + isbn10[:9]
    return core + check_digit13(core)
