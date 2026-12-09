import pytest

from iban import iban_is_valid


@pytest.mark.parametrize("iban", [
    "DE89370400440532013000",
    "DE89 3704 0044 0532 0130 00",
    "de89370400440532013000",
    "GB82 WEST 1234 5698 7654 32",
    "NO9386011117947",
])
def test_valid(iban):
    assert iban_is_valid(iban) is True


@pytest.mark.parametrize("iban", [
    "DE89370400440532013001",
    "DE88370400440532013000",
    "",
    "   ",
    "DE89",
    "NO938601111794",
    "DE89-3704-0044-0532-0130-00",
    "1289370400440532013000",
    "DEAB370400440532013000",
    "DE89370400440532013000" + "0" * 13,
    "DE8937040044053201300\u00e9",
])
def test_invalid(iban):
    assert iban_is_valid(iban) is False
