import pytest

from iban import iban_is_valid


@pytest.mark.parametrize("iban", ["DE89370400440532013000", "GB82WEST12345698765432"])
def test_valid(iban):
    assert iban_is_valid(iban) is True


@pytest.mark.parametrize("iban", ["DE89370400440532013001", "", "DE89"])
def test_invalid(iban):
    assert iban_is_valid(iban) is False




@pytest.mark.parametrize("iban", ["de89370400440532013000", "DE89 3704 0044 0532 0130 00", " GB82 WEST 1234 5698 7654 32 "])
def test_spaces_and_lower_case_accepted(iban):
    assert iban_is_valid(iban) is True


@pytest.mark.parametrize("iban", [
    "DE89370400440532013\u00b200",
    "DE89370400440532013\u00e400",
    "DE\u0668\u0669370400440532013000",
    "\u00c4E89370400440532013000",
])
def test_non_ascii_is_invalid_and_never_raises(iban):
    assert iban_is_valid(iban) is False




@pytest.mark.parametrize("iban", [
    "GB82WE\u017fT12345698765432",
    "gb82we\u017ft12345698765432",
    "GB82WE\ufb0612345698765432",
])
def test_non_ascii_that_upper_cases_to_ascii_is_invalid(iban):
    assert iban_is_valid(iban) is False
