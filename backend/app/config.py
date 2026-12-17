"""Central configuration. Everything is read lazily from environment variables (a `.env` file is supported)."""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()  # finds .env in backend/ or in the repository root
except ImportError:
    pass

BASE_DIR = Path(__file__).resolve().parent.parent
KB_DIR = BASE_DIR / "kb"
ON_VERCEL = bool(os.getenv("VERCEL"))
LOG_DIR = BASE_DIR / "logs"
if not ON_VERCEL:  # Vercel's filesystem is read-only; logs go to stdout there
    try:
        LOG_DIR.mkdir(exist_ok=True)
    except OSError:
        pass


def store_kind() -> str:
    """'firestore' in production (Firebase), 'sqlite' for local development."""
    forced = os.getenv("STORE", "").lower()
    if forced:
        return forced
    return "firestore" if os.getenv("FIREBASE_SERVICE_ACCOUNT") else "sqlite"


def auth_mode() -> str:
    forced = os.getenv("AUTH_MODE", "").lower()
    if forced:
        return forced
    return "firebase" if os.getenv("FIREBASE_SERVICE_ACCOUNT") else "local"


def db_path() -> str:
    return os.getenv("DB_PATH", str(BASE_DIR / "venturepilot.db"))


def secret_key() -> str:
    return os.getenv("SECRET_KEY", "change-me-in-production")


def max_analyses_per_day() -> int:
    return int(os.getenv("MAX_ANALYSES_PER_DAY", "10"))


def llm_budget_seconds() -> float:
    return float(os.getenv("LLM_BUDGET_SECONDS", "48" if ON_VERCEL else "150"))

def available_providers() -> list[str]:
    """AI providers that have an API key. ('mock' exists only for the automated tests.)"""
    out = []
    if os.getenv("OPENAI_API_KEY"):
        out.append("openai")
    if os.getenv("GROQ_API_KEY"):
        out.append("groq")
    if os.getenv("LLM_PROVIDER", "").lower() == "mock":
        out.append("mock")
    return out


def default_provider() -> str:
    """Forced via LLM_PROVIDER, else OpenAI, else Groq. Empty string when no key is configured."""
    forced = os.getenv("LLM_PROVIDER", "").lower()
    if forced:
        return forced
    for p in ("openai", "groq"):
        if p in available_providers():
            return p
    return ""


def openai_model() -> str:
    return os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def groq_model() -> str:
    return os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
