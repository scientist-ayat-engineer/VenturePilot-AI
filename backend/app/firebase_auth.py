"""Verify Firebase ID tokens sent by the browser (Email/Password and Google sign-in) using Google's public keys."""
import logging

from . import firebase_app

log = logging.getLogger("venturepilot.auth")


def verify(token: str):
    """Return normalised claims {uid, email, name} or None when the token is invalid / expired."""
    try:
        from google.auth.transport import requests as greq
        from google.oauth2 import id_token
        c = id_token.verify_firebase_token(token, greq.Request(), audience=firebase_app.project_id())
        if not c:
            return None
        return {"uid": c.get("user_id") or c["sub"], "email": c.get("email", ""), "name": c.get("name", "")}
    except Exception as e:
        log.info("Firebase token rejected: %s", type(e).__name__)
        return None
