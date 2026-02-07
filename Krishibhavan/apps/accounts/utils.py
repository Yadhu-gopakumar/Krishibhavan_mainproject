# utils.py
from cryptography.fernet import Fernet
from django.conf import settings
import base64

# You should generate a key once and put it in your .env or settings.py
# Key generation: Fernet.generate_key()
cipher_suite = Fernet(settings.ENCRYPTION_KEY.encode())

def encrypt_data(data):
    if not data: return None
    return cipher_suite.encrypt(data.encode()).decode()

def decrypt_data(encrypted_data):
    if not encrypted_data: return None
    return cipher_suite.decrypt(encrypted_data.encode()).decode()