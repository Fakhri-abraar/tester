import time
from Crypto.Cipher import ARC4

class RC4Handler:
    def __init__(self, key):
        """
        Initialize RC4 handler with a key
        Key can be 40-2048 bits (5-256 bytes)
        """
        self.key = key if isinstance(key, bytes) else key.encode()
    
    def encrypt(self, data):
        """
        Encrypt data using RC4 (stream cipher, no IV needed)
        Returns: (ciphertext, None, encryption_time)
        """
        start_time = time.time()
        
        # Create cipher
        cipher = ARC4.new(self.key)
        
        # Encrypt
        ciphertext = cipher.encrypt(data)
        
        encryption_time = time.time() - start_time
        
        # RC4 doesn't use IV, return None
        return ciphertext, None, encryption_time
    
    def decrypt(self, ciphertext):
        """
        Decrypt data using RC4
        Returns: (plaintext, decryption_time)
        """
        start_time = time.time()
        
        # Create cipher (RC4 encryption and decryption are the same operation)
        cipher = ARC4.new(self.key)
        
        # Decrypt
        data = cipher.decrypt(ciphertext)
        
        decryption_time = time.time() - start_time
        
        return data, decryption_time