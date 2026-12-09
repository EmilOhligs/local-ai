def isin_is_valid(isin: str) -> bool:
    isin = isin.strip()
    if len(isin) != 12 or not isin.isupper():
        return False
    
    digit_string = ''.join(str(ord(c) - 55) if c.isalpha() else c for c in isin)
    
    luhn_sum = sum(int(digit) * (2 if i % 2 else 1) for i, digit in enumerate(reversed(digit_string)))
    
    return luhn_sum % 10 == 0
