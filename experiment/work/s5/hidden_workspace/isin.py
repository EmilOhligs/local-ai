def isin_is_valid(isin: str) -> bool:
    isin = isin.strip()
    if len(isin) != 12 or not isin.isupper():
        return False
    
    digit_map = {chr(i): str(i - 55) for i in range(55, 91)}
    digits = ''.join(digit_map.get(c, c) for c in isin)
    
    luhn_sum = sum(int(d) for i, d in enumerate(digits[::-1], start=1)) % 10
    return luhn_sum == 0
