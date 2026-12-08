from decimal import ROUND_HALF_UP, Decimal


def monthly_payment(principal: Decimal, annual_rate: Decimal, months: int) -> Decimal:
    if principal <= 0 or annual_rate < 0 or months < 1:
        raise ValueError("invalid loan parameters")
    if annual_rate == 0:
        payment = principal / months
    else:
        r = annual_rate / 12
        payment = principal * r / (1 - (1 + r) ** -months)
    return payment.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
