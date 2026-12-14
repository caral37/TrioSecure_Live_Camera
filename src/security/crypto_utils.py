import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# Generate or load a persistent key
KEY_FILE = "security.key"

def get_key():
    """Returns the encryption key, generating one if it doesn't exist."""
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as f:
            return f.read()
    else:
        # For demonstration: Generate a random key
        # In production, this should be derived from a master password/secret
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
        return key

def encrypt_data(data: bytes) -> bytes:
    """Encrypts byte data using AES (Fernet)."""
    f = Fernet(get_key())
    return f.encrypt(data)

def decrypt_data(encrypted_data: bytes) -> bytes:
    """Decrypts byte data using AES (Fernet)."""
    f = Fernet(get_key())
    return f.decrypt(encrypted_data)

def hash_string(text: str) -> str:
    """Hashes a string (e.g. for deterministic lookups of sensitive fields)."""
    digest = hashes.Hash(hashes.SHA256())
    digest.update(text.encode())
    return base64.b64encode(digest.finalize()).decode()
