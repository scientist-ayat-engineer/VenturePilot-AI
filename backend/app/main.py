"""FastAPI application. Runs locally (uvicorn) and on Vercel serverless (api/index.py)."""
import json
import logging
import logging.handlers
import time
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import config, db, engine, firebase_auth, llm, security
from .agents import AGENT_META
from .pdf import build_pdf
from .schemas import NameIdeas, Roadmap

# ---- logging: console always, rotating file when the filesystem is writable ----
fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
root = logging.getLogger()
root.setLevel(logging.INFO)
if not root.handlers:
    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    root.addHandler(sh)
if not config.ON_VERCEL and config.LOG_DIR.exists():
    fh = logging.handlers.RotatingFileHandler(config.LOG_DIR / "app.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    fh.setFormatter(fmt)
    root.addHandler(fh)
log = logging.getLogger("venturepilot.api")
for noisy in ("httpx", "httpcore"):  # httpx logs full URLs; never let API keys reach the logs
    logging.getLogger(noisy).setLevel(logging.WARNING)

app = FastAPI(title="VenturePilot AI - Startup Strategy Advisor", version="2.0.0",
              description="Multi-agent (LangGraph) startup strategy system: OpenAI / Groq, Firebase Auth + Firestore, human approval, RAG, PDF export.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
db.init()


# ---- auth ---------------------------------------------------------------------
def _bearer(authorization):
    return authorization[7:] if authorization and authorization.lower().startswith("bearer ") else None


def current_user(authorization: str | None = Header(None)) -> str:
    tok = _bearer(authorization)
    if config.auth_mode() == "firebase":
        claims = firebase_auth.verify(tok) if tok else None
        if not claims:
            raise HTTPException(401, "Please sign in")
        return claims["uid"]
    if tok:
        uid = security.parse_token(tok)
        if not uid:
            raise HTTPException(401, "Invalid or expired token")
        return uid
    return "guest"


def owned_session(sid: str, uid: str) -> dict:
    s = db.get_session(sid)
    if not s or s["user_id"] != uid:
        raise HTTPException(404, "Project not found")
    return s


def _summary(s: dict) -> dict:
    r = s.get("result") or {}
    rep, val, mk = r.get("report") or {}, r.get("validation") or {}, r.get("market") or {}
    return {"id": s["id"], "title": s["title"], "idea": s["idea"], "status": s["status"], "provider": s["provider"],
            "created": s["created"], "updated": s["updated"], "success_potential": rep.get("success_potential") or val.get("success_potential"),
            "market_size_usd_billion": rep.get("market_size_usd_billion") or mk.get("market_size_usd_billion")}


class AnalyzeIn(BaseModel):
    idea: str = Field(min_length=10, max_length=2000)
    provider: str | None = Field(None, description="openai or groq (default: first configured)")
    web_research: bool = True


class DecisionIn(BaseModel):
    approved: bool
    feedback: str = ""


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class RegisterIn(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    name: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=6, max_length=100)


class LoginIn(BaseModel):
    email: str
    password: str


# ---- system ---------------------------------------------------------------------
@app.get("/api/health", tags=["system"])
def health():
    return {"status": "ok", "default_provider": config.default_provider(), "providers": config.available_providers(),
            "auth_mode": config.auth_mode(), "store": config.store_kind(), "max_per_day": config.max_analyses_per_day()}


@app.get("/api/agents", tags=["system"])
def agents():
    return [{"key": k, "label": l, "description": d} for k, l, d in AGENT_META]


# ---- local auth (production uses Firebase Auth in the browser) -------------------------
def _local_only():
    if config.auth_mode() == "firebase":
        raise HTTPException(404, "Use Firebase sign-in")


@app.post("/api/auth/register", tags=["auth"])
def register(body: RegisterIn):
    _local_only()
    if db.get_user_by_email(body.email):
        raise HTTPException(409, "Email already registered")
    uid = db.create_user(body.email, body.name, security.hash_password(body.password))
    return {"token": security.make_token(uid), "user": {"id": uid, "email": body.email.lower(), "name": body.name}}


@app.post("/api/auth/login", tags=["auth"])
def login(body: LoginIn):
    _local_only()
    u = db.get_user_by_email(body.email)
    if not u or not security.verify_password(body.password, u["pw_hash"]):
        raise HTTPException(401, "Wrong email or password")
    return {"token": security.make_token(u["id"]), "user": {"id": u["id"], "email": u["email"], "name": u["name"]}}


@app.get("/api/auth/me", tags=["auth"])
def me(authorization: str | None = Header(None)):
    tok = _bearer(authorization)
    if config.auth_mode() == "firebase":
        c = firebase_auth.verify(tok) if tok else None
        if not c:
            raise HTTPException(401, "Please sign in")
        return {"id": c["uid"], "email": c.get("email", ""), "name": c.get("name") or (c.get("email", "Founder").split("@")[0])}
    uid = security.parse_token(tok) if tok else None
    return (db.get_user(uid) if uid else None) or {"id": "guest", "name": "Guest"}


# ---- analysis (client-driven steps: one agent per request) ----------------------------
@app.post("/api/analyze", tags=["analysis"], status_code=201)
def analyze(body: AnalyzeIn, uid: str = Depends(current_user)):
    provider = body.provider or config.default_provider()
    if not config.available_providers():
        raise HTTPException(503, "No AI provider is configured. Add OPENAI_API_KEY or GROQ_API_KEY to your .env file and restart the server.")
    if provider not in config.available_providers():
        raise HTTPException(400, f"Model '{provider}' is not configured. Available: {config.available_providers()}")
    if provider != "mock" and db.count_recent(uid, time.time() - 86400) >= config.max_analyses_per_day():
        raise HTTPException(429, f"Daily limit reached ({config.max_analyses_per_day()} analyses per day). Please try again tomorrow.")
    idea = body.idea.strip()
    sid = db.create_session(uid, idea, provider, engine.fresh_progress())
    db.update_session(sid, result=engine.initial_state(sid, idea, provider, body.web_research))
    log.info("session %s created (provider=%s, web=%s)", sid, provider, body.web_research)
    return db.get_session(sid)


@app.post("/api/sessions/{sid}/step", tags=["analysis"], description="Runs the next pending agent. Call repeatedly until status is awaiting_approval.")
def step(sid: str, uid: str = Depends(current_user)):
    owned_session(sid, uid)
    try:
        return engine.run_step(sid)
    except engine.Busy as e:
        raise HTTPException(409, str(e))


@app.get("/api/sessions", tags=["analysis"])
def sessions(uid: str = Depends(current_user)):
    return [_summary(s) for s in db.list_sessions(uid)]


@app.get("/api/sessions/{sid}", tags=["analysis"])
def session(sid: str, uid: str = Depends(current_user)):
    return owned_session(sid, uid)


@app.delete("/api/sessions/{sid}", tags=["analysis"])
def delete_session(sid: str, uid: str = Depends(current_user)):
    owned_session(sid, uid)
    db.delete_session(sid)
    return {"deleted": sid}


@app.post("/api/sessions/{sid}/decision", tags=["analysis"],
          description="Human approval gate. approved=true finalises the report; false re-runs the pitch agent with feedback.")
def decision(sid: str, body: DecisionIn, uid: str = Depends(current_user)):
    s = owned_session(sid, uid)
    if s["status"] != "awaiting_approval":
        raise HTTPException(409, f"Project is '{s['status']}', not awaiting approval")
    if not body.approved and not body.feedback.strip():
        raise HTTPException(422, "Please tell the pitch agent what to change (feedback)")
    return engine.decide(sid, body.approved, body.feedback.strip())


@app.get("/api/sessions/{sid}/report.pdf", tags=["export"])
def report_pdf(sid: str, uid: str = Depends(current_user)):
    s = owned_session(sid, uid)
    if s["status"] != "completed":
        raise HTTPException(409, "The PDF is generated only after you approve the analysis")
    return Response(build_pdf(s["result"]), media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="venturepilot-{sid}.pdf"'})


# ---- chat with session memory -------------------------------------------------------
@app.post("/api/sessions/{sid}/chat", tags=["chat"])
def chat(sid: str, body: ChatIn, uid: str = Depends(current_user)):
    s = owned_session(sid, uid)
    r = s.get("result") or {}
    if not r.get("pitch"):
        raise HTTPException(409, "Analysis is not ready yet")
    convo = "\n".join(f"{m['role']}: {m['content']}" for m in db.get_messages(sid, 10))
    system = ("You are VenturePilot, a candid startup advisor. Answer the founder's follow-up using ONLY the analysis below, with specific "
              "numbers. If it is not covered, say so and suggest what to analyze.\n\nANALYSIS:\n" + json.dumps(r, default=str)[:14000])
    try:
        answer = llm.chat(system, f"Conversation so far:\n{convo}\n\nfounder: {body.message}", s["provider"], question=body.message)
    except llm.LLMError as e:
        raise HTTPException(502, f"AI provider error: {e}")
    db.add_message(sid, "user", body.message)
    db.add_message(sid, "assistant", answer)
    return {"answer": answer}


@app.get("/api/sessions/{sid}/messages", tags=["chat"])
def messages(sid: str, uid: str = Depends(current_user)):
    owned_session(sid, uid)
    return db.get_messages(sid)


# ---- founder tools -------------------------------------------------------------------
@app.post("/api/sessions/{sid}/roadmap", tags=["tools"])
def roadmap(sid: str, uid: str = Depends(current_user)):
    s = owned_session(sid, uid)
    r = s.get("result") or {}
    if not r.get("pitch"):
        raise HTTPException(409, "Analysis is not ready yet")
    ctx = json.dumps({k: r.get(k) for k in ("validation", "business_model", "financials", "pitch")}, default=str)[:10000]
    try:
        return llm.generate(Roadmap, "You are a startup operator. Create a realistic 4-phase 12-month execution roadmap with concrete goals and measurable milestones.",
                            f"Idea: {s['idea']}\n{ctx}", s["provider"], idea=s["idea"]).model_dump()
    except llm.LLMError as e:
        raise HTTPException(502, f"AI provider error: {e}")


@app.post("/api/tools/names", tags=["tools"])
def names(body: AnalyzeIn, uid: str = Depends(current_user)):
    provider = body.provider or config.default_provider()
    if not provider:
        raise HTTPException(503, "No AI provider is configured. Add OPENAI_API_KEY or GROQ_API_KEY to your .env file.")
    try:
        return llm.generate(NameIdeas, "You are a branding expert. Suggest 6 memorable, pronounceable startup names with taglines for the founder's market.",
                            f"Startup idea: {body.idea}", provider, idea=body.idea).model_dump()
    except llm.LLMError as e:
        raise HTTPException(502, f"AI provider error: {e}")


@app.get("/api/compare", tags=["tools"])
def compare(ids: list[str] = Query(...), uid: str = Depends(current_user)):
    out = []
    for sid in ids[:4]:
        s = owned_session(sid, uid)
        r = s.get("result") or {}
        f, v, m = r.get("financials") or {}, r.get("validation") or {}, r.get("market") or {}
        out.append({"id": sid, "idea": s["idea"], "success_potential": v.get("success_potential"), "scores": v.get("scores"),
                    "market_size_usd_billion": m.get("market_size_usd_billion"), "break_even_month": f.get("break_even_month"),
                    "funding_needed": f.get("funding_needed"), "year1_revenue": f.get("year1_revenue"), "currency_symbol": f.get("currency_symbol", "$")})
    return out


@app.get("/api/dashboard", tags=["dashboard"])
def dashboard(uid: str = Depends(current_user)):
    rows = db.list_sessions(uid)
    done = [_summary(s) for s in rows if s["status"] in ("awaiting_approval", "completed")]
    pots = [d["success_potential"] for d in done if d["success_potential"] is not None]
    mk = [d["market_size_usd_billion"] for d in done if d["market_size_usd_billion"] is not None]
    avg = round(sum(pots) / len(pots)) if pots else 0
    return {"total_ideas": len(rows), "market_opportunity_usd_billion": round(sum(mk), 1), "success_potential": avg,
            "investor_interest": "High" if avg >= 75 else "Medium" if avg >= 60 else ("Low" if pots else "-"),
            "recent": [_summary(s) for s in rows[:5]]}


# ---- serve the frontend when running locally (on Vercel the static files are served by the CDN) ----
_front = Path(__file__).resolve().parents[2] / "frontend"
if _front.exists() and not config.ON_VERCEL:
    app.mount("/", StaticFiles(directory=_front, html=True), name="frontend")
