import re

def iban_is_valid(iban: str) -> bool:
    iban = iban.replace(" ", "").upper()
    if not iban.isascii():
        return False
    if not re.fullmatch(r'[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}', iban):
        return False
    iban = iban[4:] + iban[:4]
    iban = ''.join(str(ord(c) - 55) if c.isalpha() else c for c in iban)
    return int(iban) % 97 == 1
