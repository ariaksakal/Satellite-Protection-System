import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

class AESCipher:
    def __init__(self):
        # AES-256 ile anahtar oluşturma
        self.key = os.urandom(32)
        print(f"[CRYPTO] AES-256 Key Generated: {self.key.hex()[:10]}... (hidden)")

    def encrypt(self, plaintext):
        """
        Encrypts the message using AES-256 (GCM Mode).
        GCM mode provides both confidentiality and integrity checks.
        """
        # Her şifreleme için benzersiz bir IV üretio
        iv = os.urandom(12) 
        
        encryptor = Cipher(
            algorithms.AES(self.key),
            modes.GCM(iv),
            backend=default_backend()
        ).encryptor()

        ciphertext = encryptor.update(plaintext.encode()) + encryptor.finalize()
        
        # IV ve Tag 
        return iv, ciphertext, encryptor.tag

    def decrypt(self, iv, ciphertext, tag):
        """
        Decrypts the message. If the tag doesn't match, it means data was tampered!
        """
        decryptor = Cipher(
            algorithms.AES(self.key),
            modes.GCM(iv, tag),
            backend=default_backend()
        ).decryptor()

        try:
            return decryptor.update(ciphertext) + decryptor.finalize()
        except Exception as e:
            print("[CRYPTO-ERROR] Decryption Failed! Data Integrity Compromised.")
            return None