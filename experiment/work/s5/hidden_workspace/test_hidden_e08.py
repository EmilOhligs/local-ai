from decimal import Decimal

import pytest

from vat import split_gross


@pytest.mark.parametrize("gross, rate, net, vat", [
    ("119.00", "0.19", "100.00", "19.00"),
    ("10.00", "0.19", "8.40", "1.60"),
    ("0.01", "0.19", "0.01", "0.00"),
    ("107.00", "0.07", "100.00", "7.00"),
    ("-119.00", "0.19", "-100.00", "-19.00"),
    ("50", "0", "50.00", "0.00"),
])
def test_split(gross, rate, net, vat):
    result = split_gross(Decimal(gross), Decimal(rate))
    assert result == (Decimal(net), Decimal(vat))
    assert result[0] + result[1] == Decimal(gross)


@pytest.mark.parametrize("gross, rate", [("10.00", "-0.19"), ("10.001", "0.19")])
def test_invalid(gross, rate):
    with pytest.raises(ValueError):
        split_gross(Decimal(gross), Decimal(rate))
