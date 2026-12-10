from decimal import Decimal

import pytest

from annuity import monthly_payment


@pytest.mark.parametrize("principal, rate, months, expected", [
    ("100000", "0.06", 360, "599.55"),
    ("10000", "0.12", 12, "888.49"),
    ("12000", "0", 12, "1000.00"),
    ("1000", "0", 3, "333.33"),
    ("5000", "0.035", 1, "5014.58"),
])
def test_payment(principal, rate, months, expected):
    result = monthly_payment(Decimal(principal), Decimal(rate), months)
    assert isinstance(result, Decimal)
    assert result == Decimal(expected)
    assert result.as_tuple().exponent == -2


@pytest.mark.parametrize("principal, rate, months", [
    ("1000", "0.05", 0),
    ("0", "0.05", 12),
    ("-1", "0.05", 12),
    ("1000", "-0.01", 12),
])
def test_invalid(principal, rate, months):
    with pytest.raises(ValueError):
        monthly_payment(Decimal(principal), Decimal(rate), months)
