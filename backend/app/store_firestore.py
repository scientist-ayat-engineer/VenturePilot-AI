"""Firestore store (Firebase) - used in production. Same interface as store_sqlite.
Collections: sessions/{id} with a messages subcollection. Rules deny all direct client access; only this backend (Admin SDK) reads/writes."""
import time
import uuid

_client = None
SESSIONS = "sessions"


def client():
    global _client
    if _client is None:
        from google.cloud import firestore
        from . import firebase_app
        _client = firestore.Client(project=firebase_app.project_id(), credentials=firebase_app.credentials())
    return _client


def set_client(c):  # used by tests to inject a fake
    global _client
    _client = c


def init():
    pass


def _doc(sid):
    return client().collection(SESSIONS).document(sid)


def _with_id(snap):
    if not snap.exists:
        return None
    d = snap.to_dict()
    d["id"] = snap.id
    return d


def create_session(user_id, idea, provider, progress):
    sid = uuid.uuid4().hex[:12]
    now = time.time()
    _doc(sid).set({"user_id": user_id, "title": idea[:60], "idea": idea, "provider": provider, "status": "queued",
                   "progress": progress, "result": None, "error": None, "lock": 0, "created": now, "updated": now})
    return sid


def get_session(sid):
    return _with_id(_doc(sid).get())


def update_session(sid, **fields):
    fields["updated"] = time.time()
    _doc(sid).update(fields)


def list_sessions(user_id):
    q = client().collection(SESSIONS).where("user_id", "==", user_id).order_by("created", direction="DESCENDING").limit(50)
    return [_with_id(s) for s in q.stream()]


def count_recent(user_id, since):
    return sum(1 for s in client().collection(SESSIONS).where("user_id", "==", user_id).where("created", ">", since).stream())


def delete_session(sid):
    for m in _doc(sid).collection("messages").stream():
        m.reference.delete()
    _doc(sid).delete()


def set_agent_progress(sid, agent, status, pct):
    _doc(sid).update({f"progress.{agent}": {"status": status, "pct": pct}, "updated": time.time()})


def add_message(sid, role, content):
    _doc(sid).collection("messages").add({"role": role, "content": content, "created": time.time()})


def get_messages(sid, limit=50):
    q = _doc(sid).collection("messages").order_by("created").limit(limit)
    return [{"role": d["role"], "content": d["content"], "created": d["created"]} for d in (s.to_dict() for s in q.stream())]


# users live in Firebase Auth; these exist only to satisfy the interface
def create_user(*a, **k):
    raise NotImplementedError("Users are managed by Firebase Auth")


get_user_by_email = get_user = create_user
