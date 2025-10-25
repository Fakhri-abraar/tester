import time
from Crypto.Cipher import DES
from Crypto.Util.Padding import pad, unpad
import os

class DESHandler:
    def __init__(self, key):
        """
        Initialize DES handler with a key
        Key must be exactly 8 bytes (64 bits)
        """
        self.key = key if isinstance(key, bytes) else key.encode()
        if len(self.key) != 8:
            # Truncate or pad to 8 bytes
            self.key = (self.key[:8] if len(self.key) > 8 
                       else self.key.ljust(8, b'\0'))
    
    def encrypt(self, data):
        """
        Encrypt data using DES-CBC
        Returns: (ciphertext, iv, encryption_time)
        """
        start_time = time.time()
        
        # Generate random IV (8 bytes for DES)
        iv = os.urandom(8)
        
        # Create cipher
        cipher = DES.new(self.key, DES.MODE_CBC, iv)
        
        # Pad data to block size (DES block size = 8 bytes)
        padded_data = pad(data, DES.block_size)
        
        # Encrypt
        ciphertext = cipher.encrypt(padded_data)
        
        encryption_time = time.time() - start_time
        
        return ciphertext, iv, encryption_time
    
    def decrypt(self, ciphertext, iv):
        """
        Decrypt data using DES-CBC
        Returns: (plaintext, decryption_time)
        """
        start_time = time.time()
        
        # Create cipher
        cipher = DES.new(self.key, DES.MODE_CBC, iv)
        
        # Decrypt
        padded_data = cipher.decrypt(ciphertext)
        
        # Unpad
        data = unpad(padded_data, DES.block_size)
        
        decryption_time = time.time() - start_time
        
        return data, decryption_time