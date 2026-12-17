"""SQLite store - used for local development and tests (zero setup)."""
import json
import sqlite3
import time
import uuid

from .config import db_path

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY, email TEXT UNIQUE, name TEXT, pw_hash TEXT, created REAL);
CREATE TABLE IF NOT EXISTS sessions(
  id TEXT PRIMARY KEY, user_id TEXT, title TEXT, idea TEXT, provider TEXT, status TEXT,
  progress TEXT, result TEXT, error TEXT, lock REAL, created REAL, updated REAL);
CREATE TABLE IF NOT EXISTS messages(
  id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, role TEXT, content TEXT, created REAL);
"""
JSON_FIELDS = ("progress", "result")


def _run(sql, args=(), one=False, many=False):
    c = sqlite3.connect(db_path(), timeout=30)
    c.row_factory = sqlite3.Row
    try:
        cur = c.execute(sql, args)
        c.commit()
        if one:
            r = cur.fetchone()
            return dict(r) if r else None
        if many:
            return [dict(r) for r in cur.fetchall()]
    finally:
        c.close()


def init():
    c = sqlite3.connect(db_path())
    c.executescript(SCHEMA)
    c.commit()
    c.close()


# ---- users (local auth only; production uses Firebase Auth) -------------------
def create_user(email, name, pw_hash):
    uid = uuid.uuid4().hex[:12]
    _run("INSERT INTO users VALUES(?,?,?,?,?)", (uid, email.lower(), name, pw_hash, time.time()))
    return uid


def get_user_by_email(email):
    return _run("SELECT * FROM users WHERE email=?", (email.lower(),), one=True)


def get_user(uid):
    return _run("SELECT id,email,name FROM users WHERE id=?", (uid,), one=True)


# ---- sessions -----------------------------------------------------------------
def _decode(row):
    if not row:
        return None
    for f in JSON_FIELDS:
        row[f] = json.loads(row[f]) if row.get(f) else None
    return row


def create_session(user_id, idea, provider, progress):
    sid = uuid.uuid4().hex[:12]
    now = time.time()
    _run("INSERT INTO sessions(id,user_id,title,idea,provider,status,progress,result,error,lock,created,updated) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
         (sid, user_id, idea[:60], idea, provider, "queued", json.dumps(progress), None, None, 0, now, now))
    return sid


def get_session(sid):
    return _decode(_run("SELECT * FROM sessions WHERE id=?", (sid,), one=True))


def update_session(sid, **fields):
    for f in JSON_FIELDS:
        if f in fields:
            fields[f] = json.dumps(fields[f], default=str)
    fields["updated"] = time.time()
    cols = ", ".join(f"{k}=?" for k in fields)
    _run(f"UPDATE sessions SET {cols} WHERE id=?", (*fields.values(), sid))


def list_sessions(user_id):
    return [_decode(r) for r in _run("SELECT * FROM sessions WHERE user_id=? ORDER BY created DESC LIMIT 50", (user_id,), many=True)]


def count_recent(user_id, since):
    return _run("SELECT COUNT(*) AS n FROM sessions WHERE user_id=? AND created>?", (user_id, since), one=True)["n"]


def delete_session(sid):
    _run("DELETE FROM messages WHERE session_id=?", (sid,))
    _run("DELETE FROM sessions WHERE id=?", (sid,))


def set_agent_progress(sid, agent, status, pct):
    s = get_session(sid)
    prog = s["progress"] or {}
    prog[agent] = {"status": status, "pct": pct}
    update_session(sid, progress=prog)


# ---- chat history ---------------------------------------------------------------
def add_message(sid, role, content):
    _run("INSERT INTO messages(session_id,role,content,created) VALUES(?,?,?,?)", (sid, role, content, time.time()))


def get_messages(sid, limit=50):
    rows = _run("SELECT role,content,created FROM messages WHERE session_id=? ORDER BY id DESC LIMIT ?", (sid, limit), many=True)
    return list(reversed(rows))
