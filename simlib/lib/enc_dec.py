import base64
import hashlib
from cryptography.fernet import Fernet

def enc_sha256(filename, text: str) -> bytes:
    with open(filename, "rb") as fp:
        key_bytes = hashlib.sha256(fp.read()).digest()   # 32 bytes

    fernet_key = base64.urlsafe_b64encode(key_bytes)
    f = Fernet(fernet_key)
    return f.encrypt(text.encode("utf-8"))               # ciphertext as bytes


def dec_sha256(filename, token: bytes) -> str:
    """
    filename: same file used for encryption
    token: ciphertext bytes returned by encrypt_with_file_sha256
    returns: decrypted text as a str
    """
    with open(filename, "rb") as fp:
        key_bytes = hashlib.sha256(fp.read()).digest()   # same 32 bytes

    fernet_key = base64.urlsafe_b64encode(key_bytes)
    f = Fernet(fernet_key)
    plaintext_bytes = f.decrypt(token)
    return plaintext_bytes.decode("utf-8")
