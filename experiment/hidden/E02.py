import pytest

from isin import isin_is_valid


@pytest.mark.parametrize("isin", [
    "US0378331005",
    "DE0007164600",
    "GB0002634946",
    "AU0000XVGZA3",
    "US5949181045",
])
def test_valid(isin):
    assert isin_is_valid(isin) is True


@pytest.mark.parametrize("isin", [
    "US0378331006",
    "AU0000XVGZA4",
    "us0378331005",
    "AU0000xVGZA3",
    " US0378331005",
    "US0378331005 ",
    "US037833100",
    "US03783310055",
    "1S0378331005",
    "US037833100A",
    "US03783-1005",
    "",
])
def test_invalid(isin):
    assert isin_is_valid(isin) is False
