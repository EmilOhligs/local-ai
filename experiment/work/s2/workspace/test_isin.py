import pytest

from isin import isin_is_valid


@pytest.mark.parametrize("isin", ["US0378331005", "DE0007164600"])
def test_valid(isin):
    assert isin_is_valid(isin) is True


@pytest.mark.parametrize("isin", ["US0378331006", "", "US037833100"])
def test_invalid(isin):
    assert isin_is_valid(isin) is False
