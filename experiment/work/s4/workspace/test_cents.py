from decimal import Decimal

import pytest

from cents import round_cents


def test_half_even():
    assert round_cents(Decimal("0.125")) == Decimal("0.12")
    assert round_cents(Decimal("0.135")) == Decimal("0.14")


def test_type_error():
    with pytest.raises(TypeError):
        round_cents(0.125)
