import pytest

from iban import iban_is_valid


@pytest.mark.parametrize("iban", ["DE89370400440532013000", "GB82WEST12345698765432"])
def test_valid(iban):
    assert iban_is_valid(iban) is True


@pytest.mark.parametrize("iban", ["DE89370400440532013001", "", "DE89"])
def test_invalid(iban):
    assert iban_is_valid(iban) is False




@pytest.mark.parametrize("iban", ["de89 3704 0044 0532 0130 00", "GB82 WEST 1234 5698 7654 32"])
def test_spaces_and_lowercase_accepted(iban):
    assert iban_is_valid(iban) is True


@pytest.mark.parametrize("iban", [
    "DE89\u00c970400440532013000",
    "DE89\u00b270400440532013000",
    "\u00c4\u00d689370400440532013000",
    "DE8937040044053201300\u0660",
])
def test_non_ascii_is_invalid_without_raising(iban):
    assert iban_is_valid(iban) is False




@pytest.mark.parametrize("iban", [
    "GB82WE\u017fT12345698765432",
    "GB82WE\ufb0612345698765432",
    "GB82 WE\u017fT 1234 5698 7654 32",
])
def test_non_ascii_letters_with_ascii_uppercase_are_invalid(iban):
    assert iban_is_valid(iban) is False
