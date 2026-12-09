def iban_is_valid(iban: str) -> bool:
    # Remove spaces and convert to uppercase
    iban = iban.replace(" ", "").upper()
    
    # Check length
    if not (15 <= len(iban) <= 34):
        return False
    
    # Check if all characters are valid
    if not iban[:2].isalpha() or not iban[2:4].isdigit() or not iban[4:].isalnum():
        return False
    
    # Perform the MOD 97-10 check
    def letter_to_digit(char):
        if char.isdigit():
            return int(char)
        else:
            return ord(char) - ord('A') + 10
    
    digits = ''.join(str(letter_to_digit(char)) for char in iban[4:] + iban[:4])
    return int(digits) % 97 == 1
