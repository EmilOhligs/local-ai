import re

def isin_is_valid(isin: str) -> bool:
    if not re.fullmatch(r'[A-Z]{2}[A-Z0-9]{9}[0-9]', isin):
        return False
    
    digit_map = {chr(i): str(i - 55) for i in range(65, 91)}
    digits = ''.join(digit_map.get(c, c) for c in isin)
    
    luhn_sum = sum(int(d) for i, d in enumerate(digits[::-1], start=1)) % 10
    return luhn_sum == 0
