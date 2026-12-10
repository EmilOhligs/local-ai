from decimal import Decimal

import pytest

from vat import split_gross


def test_standard():
    assert split_gross(Decimal("119.00"), Decimal("0.19")) == (Decimal("100.00"), Decimal("19.00"))


def test_negative_rate():
    with pytest.raises(ValueError):
        split_gross(Decimal("10.00"), Decimal("-0.19"))
