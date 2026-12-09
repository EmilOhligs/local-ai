from decimal import Decimal

def parse_amount(text: str) -> Decimal:
    text = text.strip()
    if not text:
        raise ValueError("Empty string is not allowed")
    
    if text.endswith(" €"):
        text = text[:-2]
    
    if "," not in text:
        if "." in text:
            raise ValueError("Dot as decimal separator is not allowed")
        return Decimal(text)
    
    integer_part, decimal_part = text.split(",", 1)
    
    if len(decimal_part) != 2:
        raise ValueError("Decimal part must have exactly two digits")
    
    if "." in integer_part:
        if len(integer_part.split(".")) != 2:
            raise ValueError("Wrong grouping in integer part")
        integer_part = integer_part.replace(".", "")
    
    if not integer_part.isdigit():
        raise ValueError("Integer part must be digits")
    
    if not decimal_part.isdigit():
        raise ValueError("Decimal part must be digits")
    
    return Decimal(f"{integer_part}.{decimal_part}")
