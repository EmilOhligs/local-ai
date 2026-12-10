from datetime import date

import pytest

from german_date import parse_german_date


def test_valid():
    assert parse_german_date("01.02.2026") == date(2026, 2, 1)


@pytest.mark.parametrize("text", ["2026-02-01", "31.04.2026"])
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_german_date(text)




@pytest.mark.parametrize("text", ["1.2.2026", "01.02.2026", "  1.02.2026  ", "01.2.2026"])
def test_valid_variants(text):
    assert parse_german_date(text) == date(2026, 2, 1)


def test_leap_day():
    assert parse_german_date("29.02.2024") == date(2024, 2, 29)


@pytest.mark.parametrize("text", [
    "", "29.02.2026", "32.01.2026", "01.13.2026", "00.01.2026",
    "01.02.26", "01.02.02026", "001.02.2026", "01/02/2026", "01-02-2026",
    "01.02.2026 x", "am 01.02.2026", "1.2.2026.", "\u0661.2.2026",
])
def test_more_invalid(text):
    with pytest.raises(ValueError):
        parse_german_date(text)
