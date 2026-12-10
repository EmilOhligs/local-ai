import re

def isin_is_valid(isin: str) -> bool:
    if not re.fullmatch(r'[A-Z]{2}[A-Z0-9]{9}[0-9]', isin):
        return False
    
    digit_string = ''.join(str(ord(c) - 55) if c.isalpha() else c for c in isin)
    
    luhn_sum = sum(int(digit) * (2 if i % 2 else 1) for i, digit in enumerate(reversed(digit_string)))
    if luhn_sum % 10 != 0:
        return False
    
    return True
