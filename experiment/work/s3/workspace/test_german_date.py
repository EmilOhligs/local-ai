from datetime import date

import pytest

from german_date import parse_german_date


def test_valid():
    assert parse_german_date("01.02.2026") == date(2026, 2, 1)


@pytest.mark.parametrize("text", ["2026-02-01", "31.04.2026"])
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_german_date(text)




@pytest.mark.parametrize("text, expected", [
    ("1.2.2026", date(2026, 2, 1)),
    ("  01.02.2026  ", date(2026, 2, 1)),
    ("29.02.2028", date(2028, 2, 29)),
    ("31.12.2026", date(2026, 12, 31)),
])
def test_valid_more(text, expected):
    assert parse_german_date(text) == expected


@pytest.mark.parametrize("text", [
    "29.02.2026", "01.02.26", "01/02/2026", "01-02-2026", "01.02.2026 extra",
    "001.02.2026", "01.02.02026", "", "20260201", "\u0661.02.2026",
])
def test_invalid_more(text):
    with pytest.raises(ValueError):
        parse_german_date(text)
