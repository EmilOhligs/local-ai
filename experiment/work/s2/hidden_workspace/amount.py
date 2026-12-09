from decimal import Decimal

def parse_amount(text: str) -> Decimal:
    text = text.strip()
    if not text:
        raise ValueError("Empty string is not allowed")
    
    if text.endswith(" €"):
        text = text[:-2]
    
    if not text.replace('.', '', 1).replace(',', '', 1).isdigit():
        raise ValueError("Invalid characters in the amount")
    
    if ',' in text:
        integer_part, decimal_part = text.split(',')
        if len(decimal_part) != 2:
            raise ValueError("Decimal part must have exactly two digits")
    else:
        integer_part, decimal_part = text, '00'
    
    if '.' in integer_part:
        parts = integer_part.split('.')
        if len(parts[0]) > 3 or any(len(part) != 3 for part in parts[1:]):
            raise ValueError("Invalid grouping of the integer part")
    
    return Decimal(f"{integer_part.replace('.', '')}.{decimal_part}")
