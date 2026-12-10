from decimal import Decimal
import re

def parse_amount(text: str) -> Decimal:
    text = text.strip()
    if not text:
        raise ValueError("Empty string is not allowed")
    
    match = re.fullmatch(r'(-?)([0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+)(?:,([0-9]{2}))?(?: €)?', text)
    if not match:
        raise ValueError("Invalid format")
    
    sign, integer_part, decimal_part = match.groups()
    integer_part = integer_part.replace(".", "")
    decimals = decimal_part if decimal_part else ""
    
    return Decimal(sign + integer_part + ('.' + decimals if decimals else ''))
