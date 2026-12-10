from datetime import date

import pytest

from business_days import add_business_days


def test_simple():
    assert add_business_days(date(2026, 12, 7), 3) == date(2026, 12, 10)


def test_negative():
    with pytest.raises(ValueError):
        add_business_days(date(2026, 12, 7), -1)




def test_skips_weekend():
    assert add_business_days(date(2026, 12, 11), 1) == date(2026, 12, 14)


def test_skips_holiday():
    assert add_business_days(date(2026, 12, 7), 1, frozenset({date(2026, 12, 8)})) == date(2026, 12, 9)


def test_zero_on_weekend_returns_start():
    assert add_business_days(date(2026, 12, 12), 0) == date(2026, 12, 12)


def test_start_on_weekend():
    assert add_business_days(date(2026, 12, 12), 1) == date(2026, 12, 14)


def test_across_year_end():
    holidays = frozenset({date(2026, 12, 25), date(2027, 1, 1)})
    assert add_business_days(date(2026, 12, 24), 3, holidays) == date(2026, 12, 30)
