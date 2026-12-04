import pytest
from shelfscan.isbn import normalize


def test_isbn13_with_hyphens():
    assert normalize("978-0-13-468599-1") == "9780134685991"


def test_isbn10_converts():
    assert normalize("0134685997") == "9780134685991"


def test_bad_check_digit():
    with pytest.raises(ValueError):
        normalize("978-0-13-468599-2")
