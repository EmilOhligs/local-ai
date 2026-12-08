from decimal import Decimal, ROUND_HALF_EVEN

def round_cents(amount: Decimal) -> Decimal:
    if not isinstance(amount, Decimal):
        raise TypeError("Input must be a Decimal")
    return amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_EVEN)
