"""Tiny dependency-free auth: PBKDF2 password hashes + HMAC-signed expiring tokens."""
import base64
import hashlib
import hmac
import json
import os
import time

from .config import secret_key


def hash_password(pw: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 120_000)
    return salt.hex() + "$" + dk.hex()


def verify_password(pw: str, stored: str) -> bool:
    salt_hex, dk_hex = stored.split("$")
    dk = hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt_hex), 120_000)
    return hmac.compare_digest(dk.hex(), dk_hex)


def make_token(user_id: str, days: int = 7) -> str:
    body = base64.urlsafe_b64encode(json.dumps({"uid": user_id, "exp": time.time() + days * 86400}).encode()).decode()
    sig = hmac.new(secret_key().encode(), body.encode(), hashlib.sha256).hexdigest()
    return f"{body}.{sig}"


def parse_token(token: str):
    try:
        body, sig = token.split(".")
        good = hmac.new(secret_key().encode(), body.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, good):
            return None
        data = json.loads(base64.urlsafe_b64decode(body))
        return data["uid"] if data["exp"] > time.time() else None
    except Exception:
        return None
