import re
from string import ascii_uppercase

def iban_is_valid(iban: str) -> bool:
    # Remove spaces
    iban = iban.replace(" ", "")
    
    # Check if all characters are ASCII
    if not iban.isascii():
        return False
    
    # Convert to uppercase
    iban = iban.upper()
    
    # Check length
    if not (15 <= len(iban) <= 34):
        return False
    
    # Check if all characters are valid
    if not re.fullmatch(r'[A-Z]{2}[0-9]{2}[A-Z0-9]+', iban):
        return False
    
    # Perform the MOD 97-10 check
    def letter_to_digit(char):
        if char in ascii_uppercase:
            return ord(char) - ord('A') + 10
        elif char.isdigit():
            return int(char)
        else:
            return None
    
    digits = ''.join(str(letter_to_digit(char)) for char in iban[4:] + iban[:4])
    return int(digits) % 97 == 1
