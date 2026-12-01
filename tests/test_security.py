import unittest
from cryptography.fernet import Fernet
from services.session_crypto import SessionCipher

class SessionCipherTests(unittest.TestCase):
    def test_round_trip(self):
        cipher=SessionCipher(Fernet.generate_key().decode())
        original='fake-telegram-session-for-unit-test'
        self.assertEqual(cipher.decrypt(cipher.encrypt(original)),original)
    def test_wrong_key_rejected(self):
        a=SessionCipher(Fernet.generate_key().decode())
        b=SessionCipher(Fernet.generate_key().decode())
        with self.assertRaises(ValueError): b.decrypt(a.encrypt('session'))
    def test_missing_key_rejected(self):
        with self.assertRaises(ValueError): SessionCipher('')

if __name__=='__main__': unittest.main()
