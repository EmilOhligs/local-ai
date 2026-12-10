import pytest

from isin import isin_is_valid


@pytest.mark.parametrize("isin", ["US0378331005", "DE0007164600"])
def test_valid(isin):
    assert isin_is_valid(isin) is True


@pytest.mark.parametrize("isin", ["US0378331006", "", "US037833100"])
def test_invalid(isin):
    assert isin_is_valid(isin) is False




@pytest.mark.parametrize("isin", ["AU0000XVGZA3", "GB0002634946", "US5949181045"])
def test_valid_with_letters_and_doubling(isin):
    assert isin_is_valid(isin) is True


@pytest.mark.parametrize("isin", [
    " US0378331005",
    "US0378331005 ",
    "us0378331005",
    "1S0378331000",
    "US037833100G",
    "US037833100\u0665",
    "US03783310055",
])
def test_invalid_format(isin):
    assert isin_is_valid(isin) is False
