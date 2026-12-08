def iban_is_valid(iban: str) -> bool:
    s = iban.replace(" ", "").upper()
    if not 15 <= len(s) <= 34:
        return False
    if not (s[:2].isascii() and s[:2].isalpha() and s[2:4].isdigit()):
        return False
    if not (s.isascii() and s.isalnum()):
        return False
    digits = "".join(str(int(c, 36)) for c in s[4:] + s[:4])
    return int(digits) % 97 == 1
