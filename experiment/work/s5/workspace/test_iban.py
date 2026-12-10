import pytest

from iban import iban_is_valid


@pytest.mark.parametrize("iban", ["DE89370400440532013000", "GB82WEST12345698765432"])
def test_valid(iban):
    assert iban_is_valid(iban) is True


@pytest.mark.parametrize("iban", ["DE89370400440532013001", "", "DE89"])
def test_invalid(iban):
    assert iban_is_valid(iban) is False




@pytest.mark.parametrize("iban", ["de89 3704 0044 0532 0130 00", " DE89 3704 0044 0532 0130 00 "])
def test_spaces_and_lowercase(iban):
    assert iban_is_valid(iban) is True


@pytest.mark.parametrize("iban", ["DECZ370400440532013000", "1215370400440532013000"])
def test_format_checked_before_mod97(iban):
    # Both pass MOD 97-10, but country must be two letters and check digits two digits.
    assert iban_is_valid(iban) is False


@pytest.mark.parametrize("iban", [
    "DE89-3704-0044-0532-0130-00",
    "DE89370400440532013000!",
    "DE89\t370400440532013000",
    "DE89370400440532013\u00c400",
    "DE8937040044053201300\u00b2",
])
def test_invalid_characters_return_false(iban):
    assert iban_is_valid(iban) is False


def test_too_long():
    assert iban_is_valid("DE89" + "0" * 31) is False




@pytest.mark.parametrize("iban", ["GB82we\u017ft12345698765432", "GB82WE\ufb0612345698765432"])
def test_non_ascii_letters_that_uppercase_to_ascii(iban):
    assert iban_is_valid(iban) is False
