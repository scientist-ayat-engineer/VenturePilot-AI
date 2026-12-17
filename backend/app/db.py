"""Storage facade: Firestore in production (Firebase), SQLite locally. Chosen by config.store_kind()."""
from . import config

if config.store_kind() == "firestore":
    from .store_firestore import *  # noqa: F401,F403
else:
    from .store_sqlite import *  # noqa: F401,F403
