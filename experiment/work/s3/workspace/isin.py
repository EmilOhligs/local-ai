import re

def isin_is_valid(isin: str) -> bool:
    if not re.fullmatch(r'[A-Z]{2}[A-Z0-9]{9}[0-9]', isin):
        return False
    
    digit_map = {chr(i): str(i - 55) for i in range(65, 91)}
    digits = ''.join(digit_map.get(c, c) for c in isin)
    
    luhn_sum = sum((int(digit) * (2 if i % 2 == len(digits) % 2 else 1) - 9 if int(digit) * (2 if i % 2 == len(digits) % 2 else 1) > 9 else int(digit) * (2 if i % 2 == len(digits) % 2 else 1)) for i, digit in enumerate(digits))
    if luhn_sum % 10 != 0:
        return False
    
    return True
