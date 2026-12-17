"""Step engine: runs ONE agent per call and persists the shared state, so it works on serverless (Vercel) and locally."""
import logging
import time

from . import db
from .agents import AGENT_KEYS, LABELS, finalize
from .graph import step_graph

log = logging.getLogger("venturepilot.engine")
LOCK_SECONDS = 70


class Busy(Exception):
    pass


def fresh_progress():
    return {k: {"status": "pending", "pct": 0} for k in AGENT_KEYS}


def initial_state(sid, idea, provider, use_web):
    return {"session_id": sid, "idea": idea, "provider": provider, "use_web": use_web, "logs": []}


def next_agent(state):
    return next((k for k in AGENT_KEYS if k not in state), None)


def run_step(sid):
    """Run the next pending agent. Idempotent: returns the session unchanged when waiting for approval / completed."""
    s = db.get_session(sid)
    if s["status"] in ("awaiting_approval", "completed"):
        return s
    if s.get("lock") and time.time() - s["lock"] < LOCK_SECONDS:
        raise Busy("An agent is already running for this project")
    state = s["result"] or initial_state(sid, s["idea"], s["provider"], True)
    agent = next_agent(state)
    if agent is None:  # everything done but status not updated yet
        db.update_session(sid, status="awaiting_approval", lock=0)
        return db.get_session(sid)
    db.update_session(sid, status="running", lock=time.time(), error=None)
    try:
        out = step_graph(agent).invoke(state)
    except Exception as e:
        log.exception("[%s] step %s failed", sid, agent)
        db.update_session(sid, status="failed", lock=0, error=f"{LABELS[agent]}: {str(e)[:300]}")
        return db.get_session(sid)
    done = next_agent(out) is None
    db.update_session(sid, result=out, lock=0, status="awaiting_approval" if done else "running")
    return db.get_session(sid)


def decide(sid, approved, feedback=""):
    s = db.get_session(sid)
    state = s["result"]
    if approved:
        state.update(finalize(state))
        state["approved"] = True
        db.update_session(sid, result=state, status="completed", lock=0)
    else:  # re-run only the pitch agent with the founder's feedback
        state.pop("pitch", None)
        state["feedback"] = feedback
        state["approved"] = False
        db.set_agent_progress(sid, "pitch", "pending", 0)
        db.update_session(sid, result=state, status="running", lock=0)
    return db.get_session(sid)
