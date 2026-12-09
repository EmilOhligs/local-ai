from decimal import Decimal

import pytest

from annuity import monthly_payment


def test_standard():
    assert monthly_payment(Decimal("100000"), Decimal("0.06"), 360) == Decimal("599.55")


def test_invalid():
    with pytest.raises(ValueError):
        monthly_payment(Decimal("1000"), Decimal("0.05"), 0)
