"""Google credentials from the Firebase service-account JSON (FIREBASE_SERVICE_ACCOUNT env var: raw JSON or base64).
Uses lightweight google-auth / google-cloud-firestore (not the heavy firebase-admin) so the Vercel bundle stays small."""
import base64
import json
import os

_info = None


def service_account_info() -> dict:
    global _info
    if _info is None:
        raw = os.environ["FIREBASE_SERVICE_ACCOUNT"].strip()
        if not raw.startswith("{"):
            raw = base64.b64decode(raw).decode()
        _info = json.loads(raw)
    return _info


def project_id() -> str:
    return service_account_info()["project_id"]


def credentials():
    from google.oauth2 import service_account
    return service_account.Credentials.from_service_account_info(service_account_info())
