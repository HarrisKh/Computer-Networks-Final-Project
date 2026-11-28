import os
from cryptography.fernet import Fernet

_key = os.getenv("FERNET_KEY")
_fernet = Fernet(_key.encode())


def encrypt_phone(plain_text: str) -> str:
    return _fernet.encrypt(plain_text.encode()).decode()


def decrypt_phone(cipher_text: str) -> str:
    return _fernet.decrypt(cipher_text.encode()).decode()