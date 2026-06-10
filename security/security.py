# security/security.py
import hashlib, os, hmac,time

class Security:
    def hash_password(self, password: str) -> str:
        salt = os.urandom(16)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)
        return salt.hex() + ":" + dk.hex()

    def verify_password(self, password: str, stored: str) -> bool:
        if ":" not in stored:
            legacy_hash = hashlib.sha256(password.encode()).hexdigest()
            return hmac.compare_digest(legacy_hash, stored)

        salt_hex, dk_hex = stored.split(":")
        dk2 = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 100_000)
        return hmac.compare_digest(dk2.hex(), dk_hex)

    def throttle(self, key: str, window=5, max_attempts=5):
        # sketch for login rate-limiting hook
        pass
