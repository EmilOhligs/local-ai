from decimal import Decimal
import re

def parse_amount(text: str) -> Decimal:
    text = text.strip()
    if not text:
        raise ValueError("Invalid input: empty string")

    match = re.fullmatch(r'(-?)([0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+)(?:,([0-9]{2}))?(?: €)?', text)
    if not match:
        raise ValueError("Invalid input")

    sign, integer_part, decimal_part = match.groups()
    if decimal_part is None:
        decimal_part = "00"

    return Decimal(f"{sign}{integer_part.replace('.', '')}.{decimal_part}")
