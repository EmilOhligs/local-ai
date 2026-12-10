from decimal import Decimal

import pytest

from annuity import monthly_payment


def test_standard():
    assert monthly_payment(Decimal("100000"), Decimal("0.06"), 360) == Decimal("599.55")


def test_invalid():
    with pytest.raises(ValueError):
        monthly_payment(Decimal("1000"), Decimal("0.05"), 0)




def test_zero_rate_rounded_to_cents():
    result = monthly_payment(Decimal("1000"), Decimal("0"), 3)
    assert result == Decimal("333.33")
    assert str(result) == "333.33"


def test_zero_rate_has_two_decimals():
    assert str(monthly_payment(Decimal("1200"), Decimal("0"), 12)) == "100.00"


def test_one_month():
    assert monthly_payment(Decimal("1000"), Decimal("0.12"), 1) == Decimal("1010.00")


@pytest.mark.parametrize("principal, rate, months", [
    (Decimal("0"), Decimal("0.05"), 12),
    (Decimal("-1"), Decimal("0.05"), 12),
    (Decimal("1000"), Decimal("-0.01"), 12),
    (Decimal("1000"), Decimal("0.05"), -1),
])
def test_invalid_more(principal, rate, months):
    with pytest.raises(ValueError):
        monthly_payment(principal, rate, months)
