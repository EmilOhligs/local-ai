def isin_is_valid(isin: str) -> bool:
    if len(isin) != 12 or not isin.isascii():
        return False
    if not (isin[:2].isalpha() and isin[:2].isupper()):
        return False
    body = isin[2:11]
    if not all(c.isdigit() or (c.isalpha() and c.isupper()) for c in body):
        return False
    if not isin[11].isdigit():
        return False
    digits = "".join(str(int(c, 36)) for c in isin)
    total = 0
    for i, d in enumerate(reversed(digits)):
        n = int(d)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0
