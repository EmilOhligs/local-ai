from datetime import date

import pytest

from business_days import add_business_days


def test_simple():
    assert add_business_days(date(2026, 12, 7), 3) == date(2026, 12, 10)


def test_negative():
    with pytest.raises(ValueError):
        add_business_days(date(2026, 12, 7), -1)




def test_skips_weekend():
    # Friday + 1 business day is the following Monday.
    assert add_business_days(date(2026, 12, 11), 1) == date(2026, 12, 14)


def test_skips_holidays():
    holidays = frozenset({date(2026, 12, 24), date(2026, 12, 25)})
    # Wed 23 Dec + 1 -> Mon 28 Dec (24, 25 holidays, 26/27 weekend).
    assert add_business_days(date(2026, 12, 23), 1, holidays) == date(2026, 12, 28)


def test_zero_days_on_weekend_returns_start():
    assert add_business_days(date(2026, 12, 12), 0) == date(2026, 12, 12)


def test_start_on_weekend():
    # Saturday + 1 -> Monday.
    assert add_business_days(date(2026, 12, 12), 1) == date(2026, 12, 14)


def test_across_year_end():
    assert add_business_days(date(2026, 12, 30), 3) == date(2027, 1, 4)
