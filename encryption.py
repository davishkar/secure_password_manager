from cryptography.fernet import Fernet
import os
from dotenv import load_dotenv

load_dotenv()

# Load key from environment variable
key = os.getenv("ENCRYPTION_KEY")

if not key:
    raise ValueError("No ENCRYPTION_KEY found in environment variables. Please set it.")

key = key.strip()
cipher_suite = Fernet(key.encode(encoding='utf-8') if isinstance(key, str) else key)

def encrypt_password(password):
    """Encrypts a password using Fernet (AES)."""
    if isinstance(password, str):
        password = password.encode('utf-8')
    encrypted_text = cipher_suite.encrypt(password)
    return encrypted_text.decode('utf-8')

def decrypt_password(encrypted_password):
    """Decrypts an encrypted password."""
    if isinstance(encrypted_password, str):
        encrypted_password = encrypted_password.encode('utf-8')
    try:
        decrypted_text = cipher_suite.decrypt(encrypted_password)
        return decrypted_text.decode('utf-8')
    except Exception as e:
        print(f"Decryption error: {e}")
        return None
