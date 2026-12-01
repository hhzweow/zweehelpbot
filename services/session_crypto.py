from cryptography.fernet import Fernet, InvalidToken

class SessionCipher:
    def __init__(self, key: str):
        if not key: raise ValueError('SESSION_ENCRYPTION_KEY sozlanmagan')
        self._fernet = Fernet(key.encode())
    def encrypt(self, session: str) -> str:
        return self._fernet.encrypt(session.encode()).decode()
    def decrypt(self, value: str) -> str:
        try: return self._fernet.decrypt(value.encode()).decode()
        except InvalidToken as exc: raise ValueError('Session shifrlash kaliti mos emas') from exc
