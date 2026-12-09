import re
from string import ascii_uppercase, digits

def iban_is_valid(iban: str) -> bool:
    # Remove spaces and convert to uppercase
    iban = iban.replace(" ", "").upper()
    
    # Check length
    if not (15 <= len(iban) <= 34):
        return False
    
    # Check if all characters are valid
    if not re.fullmatch(r'[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}', iban, re.ASCII):
        return False
    
    # ISO 7064 MOD 97-10 check
    def letter_to_digit(char):
        return str(ord(char) - ord('A') + 10)
    
    # Move the first four characters to the end
    iban = iban[4:] + iban[:4]
    
    # Replace each letter by two digits
    iban = ''.join(letter_to_digit(char) if char.isalpha() else char for char in iban)
    
    # Calculate modulo 97
    return int(iban) % 97 == 1
