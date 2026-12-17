"""Firestore adapter (against an in-memory fake with the same API shape) and Firebase-token auth mode."""
import os


import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import firebase_auth, store_firestore as fs  # noqa: E402
from app.main import app  # noqa: E402


class Snap:
    def __init__(self, ref, data): self.reference, self.id, self._d, self.exists = ref, ref.id, data, data is not None
    def to_dict(self): return dict(self._d)


class Ref:
    def __init__(self, store, path): self.store, self.path, self.id = store, path, path[-1]
    def collection(self, name): return Col(self.store, self.path + (name,))
    def get(self): return Snap(self, self.store.docs.get(self.path))
    def set(self, d): self.store.docs[self.path] = dict(d)
    def update(self, d):
        cur = self.store.docs[self.path]
        for k, v in d.items():
            parts = k.split(".")
            t = cur
            for p in parts[:-1]:
                t = t.setdefault(p, {})
            t[parts[-1]] = v
    def delete(self): self.store.docs.pop(self.path, None)


class Col:
    def __init__(self, store, path, flt=(), order=None, lim=None): self.store, self.path, self.flt, self.order, self.lim = store, path, flt, order, lim
    def document(self, i): return Ref(self.store, self.path + (i,))
    def add(self, d): self.store.docs[self.path + (str(len(self.store.docs)),)] = dict(d)
    def where(self, f, op, v): return Col(self.store, self.path, self.flt + ((f, op, v),), self.order, self.lim)
    def order_by(self, f, direction=None): return Col(self.store, self.path, self.flt, (f, direction), self.lim)
    def limit(self, n): return Col(self.store, self.path, self.flt, self.order, n)
    def stream(self):
        items = [(p, d) for p, d in self.store.docs.items() if p[:-1] == self.path]
        for f, op, v in self.flt:
            items = [(p, d) for p, d in items if (d[f] == v if op == "==" else d[f] > v)]
        if self.order:
            items.sort(key=lambda x: x[1][self.order[0]], reverse=self.order[1] == "DESCENDING")
        return [Snap(Ref(self.store, p), d) for p, d in items[: self.lim]]


class FakeFirestore:
    def __init__(self): self.docs = {}
    def collection(self, n): return Col(self, (n,))


def test_firestore_store_roundtrip():
    fs.set_client(FakeFirestore())
    sid = fs.create_session("u1", "A great startup idea for shops", "mock", {"validation": {"status": "pending", "pct": 0}})
    fs.create_session("u2", "someone else's idea here", "mock", {})
    fs.set_agent_progress(sid, "validation", "done", 100)
    fs.update_session(sid, status="running", result={"idea": "x", "logs": []})
    s = fs.get_session(sid)
    assert s["id"] == sid and s["progress"]["validation"] == {"status": "done", "pct": 100} and s["status"] == "running"
    assert [x["id"] for x in fs.list_sessions("u1")] == [sid] and fs.count_recent("u1", 0) == 1
    fs.add_message(sid, "user", "hi"); fs.add_message(sid, "assistant", "hello")
    assert [m["role"] for m in fs.get_messages(sid)] == ["user", "assistant"]
    fs.delete_session(sid)
    assert fs.get_session(sid) is None and fs.get_messages(sid) == []


def test_firebase_auth_mode(monkeypatch):
    monkeypatch.setenv("AUTH_MODE", "firebase")
    monkeypatch.setattr(firebase_auth, "verify", lambda t: {"uid": "fb-" + t, "email": f"{t}@x.com", "name": t.title()} if t in ("alice", "bob") else None)
    c = TestClient(app)
    assert c.get("/api/health").json()["auth_mode"] == "firebase"
    assert c.get("/api/sessions").status_code == 401                              # no token -> must sign in
    assert c.get("/api/sessions", headers={"Authorization": "Bearer nope"}).status_code == 401
    a, b = {"Authorization": "Bearer alice"}, {"Authorization": "Bearer bob"}
    assert c.get("/api/auth/me", headers=a).json() == {"id": "fb-alice", "email": "alice@x.com", "name": "Alice"}
    sid = c.post("/api/analyze", json={"idea": "An idea long enough to pass validation"}, headers=a).json()["id"]
    assert c.get(f"/api/sessions/{sid}", headers=b).status_code == 404            # users are isolated
    assert c.get(f"/api/sessions/{sid}", headers=a).status_code == 200
    assert c.post("/api/auth/login", json={"email": "a@b.com", "password": "x"}).status_code == 404
    monkeypatch.setenv("MAX_ANALYSES_PER_DAY", "1")
    monkeypatch.setenv("GROQ_API_KEY", "test")
    assert c.post("/api/analyze", json={"idea": "Another long enough idea here", "provider": "groq"}, headers=a).status_code == 429
