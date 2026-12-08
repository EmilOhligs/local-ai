from datetime import date

import pytest

from german_date import parse_german_date


def test_valid():
    assert parse_german_date("01.02.2026") == date(2026, 2, 1)


@pytest.mark.parametrize("text", ["2026-02-01", "31.04.2026"])
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_german_date(text)
