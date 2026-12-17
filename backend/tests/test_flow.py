"""End-to-end test (fake model): create -> step through 7 agents -> approval gate -> PDF -> chat -> auth."""
import os
import time


from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)
IDEA = "An AI-powered app that helps small shop owners in Pakistan manage inventory and credit (udhaar) via WhatsApp."


def drive(sid, h=None, limit=12):
    for _ in range(limit):
        s = client.post(f"/api/sessions/{sid}/step", headers=h or {}).json()
        if s["status"] in ("awaiting_approval", "completed", "failed"):
            return s
    raise AssertionError("did not finish")


def test_full_flow():
    assert client.get("/api/health").json()["status"] == "ok"
    s = client.post("/api/analyze", json={"idea": IDEA}).json()
    sid = s["id"]
    assert s["status"] == "queued" and all(p["status"] == "pending" for p in s["progress"].values())
    s = client.post(f"/api/sessions/{sid}/step").json()
    assert s["status"] == "running" and s["progress"]["validation"]["status"] == "done" and "market" not in s["result"]
    s = drive(sid)
    assert s["status"] == "awaiting_approval", s.get("error")
    r = s["result"]
    for k in ("validation", "market", "competitors", "business_model", "financials", "strategy", "pitch"):
        assert k in r
    assert r["financials"]["currency_symbol"] == "Rs" and len(r["financials"]["forecast"]) == 24
    assert r["financials"]["break_even_customers"] == 339 and 0 < r["validation"]["success_potential"] <= 100
    assert all(p["status"] == "done" for p in s["progress"].values())
    assert client.get(f"/api/sessions/{sid}/report.pdf").status_code == 409

    assert client.post(f"/api/sessions/{sid}/decision", json={"approved": False}).status_code == 422
    s = client.post(f"/api/sessions/{sid}/decision", json={"approved": False, "feedback": "Smaller funding ask"}).json()
    assert s["status"] == "running" and "pitch" not in s["result"]
    assert drive(sid)["status"] == "awaiting_approval"
    s = client.post(f"/api/sessions/{sid}/decision", json={"approved": True}).json()
    assert s["status"] == "completed" and s["result"]["report"]["investor_interest"] in ("High", "Medium", "Low")

    pdf = client.get(f"/api/sessions/{sid}/report.pdf")
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"
    assert "risk" in client.post(f"/api/sessions/{sid}/chat", json={"message": "What is my biggest risk?"}).json()["answer"].lower()
    assert len(client.get(f"/api/sessions/{sid}/messages").json()) == 2
    assert len(client.post(f"/api/sessions/{sid}/roadmap").json()["phases"]) == 4
    assert len(client.post("/api/tools/names", json={"idea": IDEA}).json()["names"]) == 6
    d = client.get("/api/dashboard").json()
    assert d["total_ideas"] >= 1 and d["success_potential"] > 0
    assert client.get("/api/compare", params={"ids": [sid]}).json()[0]["id"] == sid


def test_auth_isolation_and_lock():
    reg = client.post("/api/auth/register", json={"email": "a@b.com", "name": "Anushay", "password": "secret1"}).json()
    h = {"Authorization": "Bearer " + reg["token"]}
    assert client.post("/api/auth/login", json={"email": "a@b.com", "password": "bad"}).status_code == 401
    sid = client.post("/api/analyze", json={"idea": IDEA}, headers=h).json()["id"]
    assert client.get(f"/api/sessions/{sid}").status_code == 404
    assert client.get(f"/api/sessions/{sid}", headers=h).status_code == 200
    from app import db
    db.update_session(sid, lock=time.time())
    assert client.post(f"/api/sessions/{sid}/step", headers=h).status_code == 409
    db.update_session(sid, lock=0)
    assert drive(sid, h)["status"] == "awaiting_approval"


def test_full_langgraph_pipeline_with_interrupt():
    from app import db, engine
    from app.graph import build_graph
    sid = db.create_session("guest", IDEA, "mock", engine.fresh_progress())
    g, cfg = build_graph(), {"configurable": {"thread_id": sid}}
    g.invoke(engine.initial_state(sid, IDEA, "mock", False), cfg)
    assert g.get_state(cfg).next == ("finalize",)          # paused at the human-approval gate
    g.update_state(cfg, {"approved": True})
    g.invoke(None, cfg)
    assert g.get_state(cfg).values["report"]["success_potential"] > 0
