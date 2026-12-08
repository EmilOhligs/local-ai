from datetime import date

import pytest

from german_date import parse_german_date


@pytest.mark.parametrize("text, expected", [
    ("01.02.2026", date(2026, 2, 1)),
    ("1.2.2026", date(2026, 2, 1)),
    (" 31.12.2026 ", date(2026, 12, 31)),
    ("29.02.2024", date(2024, 2, 29)),
])
def test_valid(text, expected):
    assert parse_german_date(text) == expected


@pytest.mark.parametrize("text", [
    "2026-02-01", "31.04.2026", "29.02.2026", "01.02.26", "01/02/2026",
    "01.02.2026 Uhr", "", "001.02.2026", "0.02.2026", "01.13.2026", "1.2.20266",
])
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_german_date(text)
