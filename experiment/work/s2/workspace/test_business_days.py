from datetime import date

import pytest

from business_days import add_business_days


def test_simple():
    assert add_business_days(date(2026, 12, 7), 3) == date(2026, 12, 10)


def test_negative():
    with pytest.raises(ValueError):
        add_business_days(date(2026, 12, 7), -1)
