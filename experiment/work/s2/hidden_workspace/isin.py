def isin_is_valid(isin: str) -> bool:
    isin = isin.strip()
    if len(isin) != 12 or not isin.isupper():
        return False
    
    letter_to_digit = {chr(i): str(i - 55) for i in range(65, 91)}
    digits = ''.join(letter_to_digit.get(c, c) for c in isin)
    
    luhn_sum = sum(int(digit) * (2 if (i % 2 == len(digits) % 2) else 1) for i, digit in enumerate(digits))
    return luhn_sum % 10 == 0
