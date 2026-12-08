import re
from decimal import Decimal

PATTERN = re.compile(r"(-?)(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d{2}))?(?: €)?")


def parse_amount(text: str) -> Decimal:
    match = PATTERN.fullmatch(text.strip())
    if not match:
        raise ValueError(f"not an amount: {text!r}")
    sign, whole, cents = match.groups()
    return Decimal(f"{sign}{whole.replace('.', '')}.{cents or '00'}")
