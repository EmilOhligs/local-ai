from decimal import Decimal, ROUND_HALF_UP

def monthly_payment(principal: Decimal, annual_rate: Decimal, months: int) -> Decimal:
    if principal <= 0 or annual_rate < 0 or months < 1:
        raise ValueError("Invalid input values")
    
    if annual_rate == 0:
        return Decimal(principal / months).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    
    r = annual_rate / 12
    payment = principal * r / (1 - (1 + r) ** -months)
    return payment.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
