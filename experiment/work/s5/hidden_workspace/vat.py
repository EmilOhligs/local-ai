from decimal import Decimal, ROUND_HALF_UP

def split_gross(gross: Decimal, rate: Decimal) -> tuple[Decimal, Decimal]:
    if rate < 0:
        raise ValueError("Rate must be non-negative")
    if gross.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP) != gross:
        raise ValueError("Gross must have at most two decimal places")
    
    net = gross / (1 + rate)
    net = net.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    vat = gross - net
    
    return net, vat
