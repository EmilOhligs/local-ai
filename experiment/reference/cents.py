from decimal import ROUND_HALF_EVEN, Decimal


def round_cents(amount: Decimal) -> Decimal:
    if not isinstance(amount, Decimal):
        raise TypeError("amount must be a Decimal")
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
