from decimal import Decimal
import re

def parse_amount(text: str) -> Decimal:
    text = text.strip()
    if not text:
        raise ValueError("Empty string is not allowed")
    
    if text.endswith(" €"):
        text = text[:-2]
    
    match = re.fullmatch(r'(-?)([0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+)(?:,([0-9]{2}))?', text)
    if not match:
        raise ValueError("Invalid format")
    
    sign, integer_part, decimal_part = match.groups()
    if decimal_part is None:
        decimal_part = "00"
    
    number_str = f"{sign}{integer_part.replace('.', '')}.{decimal_part}"
    return Decimal(number_str)
