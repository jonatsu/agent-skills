from tally.parse import parse_duration


def test_minutes():
    assert parse_duration("90m") == 90
