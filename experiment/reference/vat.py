from decimal import ROUND_HALF_UP, Decimal


def split_gross(gross: Decimal, rate: Decimal) -> tuple[Decimal, Decimal]:
    if rate < 0:
        raise ValueError("rate must not be negative")
    if gross.as_tuple().exponent < -2:
        raise ValueError("gross has more than two decimal places")
    net = (gross / (1 + rate)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return net, gross - net
