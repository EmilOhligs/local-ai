from decimal import Decimal
import re

def parse_amount(text: str) -> Decimal:
    text = text.strip()
    if not text:
        raise ValueError("Empty string is not allowed")
    
    if text.endswith(" €"):
        text = text[:-2]
    
    if not re.fullmatch(r'(-?)([0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+)(?:,([0-9]{2}))?', text):
        raise ValueError("Invalid format")
    
    sign, integer_part, decimal_part = re.match(r'(-?)([0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+)(?:,([0-9]{2}))?', text).groups()
    
    integer_part = integer_part.replace(".", "")
    
    return Decimal(sign + integer_part + ('.' + decimal_part if decimal_part else ''))
