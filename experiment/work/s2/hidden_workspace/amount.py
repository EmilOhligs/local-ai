from decimal import Decimal
import re

def parse_amount(text: str) -> Decimal:
    text = text.strip()
    if not text:
        raise ValueError("Empty string is not allowed")
    
    if text.endswith(" €"):
        text = text[:-2]
    
    if not re.fullmatch(r'-?(?:[0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+)(?:,[0-9]{2})?', text):
        raise ValueError("Invalid characters in the amount")
    
    integer_part, decimal_part = text.split(',') if ',' in text else (text, '00')
    
    if '.' in integer_part:
        parts = integer_part.split('.')
        if len(parts[0]) > 3 or any(len(part) != 3 for part in parts[1:]):
            raise ValueError("Invalid grouping of the integer part")
    
    return Decimal(f"{integer_part.replace('.', '')}.{decimal_part}")
