import random
import string

def generate_strong_password(length=12, use_upper=True, use_numbers=True, use_symbols=True):
    """Generates a strong random password based on criteria."""
    
    char_pool = string.ascii_lowercase
    if use_upper:
        char_pool += string.ascii_uppercase
    if use_numbers:
        char_pool += string.digits
    if use_symbols:
        char_pool += "!@#$%^&*()_+-=[]{}|;:,.<>?"

    if length < 4:
        length = 4  # Minimum recommended length

    # Ensure at least one character from each selected category
    password = []
    if use_upper:
        password.append(random.choice(string.ascii_uppercase))
    if use_numbers:
        password.append(random.choice(string.digits))
    if use_symbols:
        password.append(random.choice("!@#$%^&*()_+-=[]{}|;:,.<>?"))
    
    # Fill the rest
    while len(password) < length:
        password.append(random.choice(char_pool))
    
    # Shuffle to avoid predictable patterns
    random.shuffle(password)
    
    return "".join(password)
