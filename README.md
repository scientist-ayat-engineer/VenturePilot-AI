<div align="center">

<img src="docs/social-preview.png" alt="VenturePilot AI" width="100%">

# 🚀 VenturePilot AI
### AI Startup Strategy Advisor — a Multi-Agent System

**Turn a startup idea into market research, competitor analysis, a financial forecast, SWOT, Business Model Canvas and an investor-ready pitch.**

<br>

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://langchain-ai.github.io/langgraph/)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT-412991?style=for-the-badge&logo=openai&logoColor=white)](https://platform.openai.com/)
[![Groq](https://img.shields.io/badge/Groq-Llama-F55036?style=for-the-badge&logoColor=white)](https://groq.com/)
[![Firebase](https://img.shields.io/badge/Firebase-FFCA28?style=for-the-badge&logo=firebase&logoColor=black)](https://firebase.google.com/)
[![Vercel](https://img.shields.io/badge/Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://vercel.com/)
[![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white)](https://docs.pydantic.dev/)

[![Tests](https://github.com/scientistayat-engineer/VenturePilot-AI/actions/workflows/tests.yml/badge.svg)](https://github.com/scientistayat-engineer/VenturePilot-AI/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-22c55e?style=flat-square)](LICENSE)
[![Stars](https://img.shields.io/github/stars/scientistayat-engineer/VenturePilot-AI?style=flat-square&color=8b5cf6&logo=github)](https://github.com/scientistayat-engineer/VenturePilot-AI/stargazers)
[![Forks](https://img.shields.io/github/forks/scientistayat-engineer/VenturePilot-AI?style=flat-square&color=3b82f6&logo=github)](https://github.com/scientistayat-engineer/VenturePilot-AI/network/members)
[![Issues](https://img.shields.io/github/issues/scientistayat-engineer/VenturePilot-AI?style=flat-square&color=f59e0b)](https://github.com/scientistayat-engineer/VenturePilot-AI/issues)
[![Agents](https://img.shields.io/badge/AI%20agents-7-a855f7?style=flat-square)](#-how-it-works)

[**🌐 Live Demo**](https://venturepilot-ai-frontend.vercel.app) · [**📖 Deployment Guide**](docs/DEPLOYMENT_GUIDE.md) · [**🐛 Report Bug**](https://github.com/scientistayat-engineer/VenturePilot-AI/issues)

</div>

---

## 🎯 Overview
Founders usually have an idea but no budget for market researchers, analysts and pitch writers. **VenturePilot AI** replaces that team with
**seven specialised AI agents** that collaborate through one shared state: they validate the idea, size the market, study competitors,
design the business model, forecast the finances, build a SWOT and Business Model Canvas, and write the investor pitch.
A **human approval gate** stops the system before the final report so the founder stays in control. The result can be exported as a
**PDF**, discussed in an **AI chat** that remembers the analysis, compared with other ideas, and expanded into a **12-month roadmap**.

## ✨ Key Features
| 🤖 Multi-agent AI | 🛡️ Reliable by design | 📊 Founder tools |
|---|---|---|
| 7 agents on a shared **LangGraph** state | **Pydantic** structured outputs with retries | Interactive **Financial Studio** (what-if sliders) |
| Idea scoring and risk assessment | **OpenAI ⇄ Groq** automatic fallback | Break-even, payback, funding — computed in Python |
| Live **web research** with source links | Numbers calculated in code, not hallucinated | **SWOT** + **Business Model Canvas** |
| **RAG** startup knowledge base | Per-user daily limits protect your API quota | 10-slide **pitch deck** outline |
| **Human approval** before the final report | Firebase token check on every request | **PDF export**, idea **comparison**, **roadmap** |
| Follow-up **chat** with session memory | Firestore rules block direct client access | Startup **name ideas** |

Also: Google & Email sign-in (Firebase) · saved projects · light/dark theme · responsive UI.

## 🖼️ Screenshots
<table>
<tr>
<td width="50%"><img src="docs/screenshots/01-dashboard.png" alt="Dashboard"><br><sub><b>Dashboard</b> — KPIs and the AI Agents Command Center</sub></td>
<td width="50%"><img src="docs/screenshots/02-agents-running.png" alt="Agents running"><br><sub><b>Live progress</b> — each agent runs and turns green</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/03-approval.png" alt="Human approval"><br><sub><b>Human approval</b> — approve or request changes</sub></td>
<td><img src="docs/screenshots/05-financial.png" alt="Financial Studio"><br><sub><b>Financial Studio</b> — forecast, break-even, what-if</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/04-market.png" alt="Market"><br><sub><b>Market Intelligence</b> — TAM / SAM / SOM</sub></td>
<td><img src="docs/screenshots/06-reports.png" alt="Reports"><br><sub><b>Reports</b> — scores, risks, SWOT, Canvas, roadmap, chat</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/07-light-theme.png" alt="Light theme"><br><sub><b>Light theme</b></sub></td>
<td align="center"><img src="docs/screenshots/08-mobile.png" alt="Mobile" height="360"><br><sub><b>Mobile</b></sub></td>
</tr>
</table>

## 🧠 How It Works
```mermaid
flowchart LR
  A([💡 Startup idea]) --> B[Idea Validation] --> C[Market Research] --> D[Competitor Analysis] --> E[Business Model]
  E --> F[Financial Planning] --> G[Strategy: SWOT + Canvas] --> H[Investor Pitch] --> I{{👤 Human approval}}
  I -- approve --> J([📄 Final report + PDF])
  I -- request changes --> H
```
<p align="center"><img src="docs/architecture.png" alt="Architecture" width="90%"></p>

- **Shared state** — all agents read and write one `StartupState` (LangGraph `StateGraph`).
- **Serverless-friendly** — on Vercel each agent runs in its own request (the browser drives the pipeline), which also gives live progress. The same nodes run as one LangGraph with a human-approval interrupt locally and in tests.
- **Structured outputs** — every agent returns a Pydantic-validated schema; invalid JSON is retried, then the other provider is used.
- **No hallucinated math** — forecast, break-even, payback and the success score are calculated in Python.

## 🛠️ Tech Stack
| Layer | Technology |
|---|---|
| **AI / Agents** | LangGraph, OpenAI (GPT), Groq (Llama), Pydantic, RAG knowledge base, Tavily / Wikipedia research |
| **Backend** | Python 3.12, FastAPI, ReportLab (PDF), httpx |
| **Auth & Database** | Firebase Authentication (Google + Email), Cloud Firestore (SQLite for local development) |
| **Frontend** | HTML5, CSS3 (grid, themes), vanilla JavaScript, inline SVG charts |
| **DevOps** | Vercel, GitHub Actions CI, pytest |

## ⚡ Run Locally
**Requirements:** Python **3.10+** (3.12 recommended) and an API key from **OpenAI** and/or **Groq**.

**1. Get the code and add your key**
```bash
git clone https://github.com/scientistayat-engineer/VenturePilot-AI.git
cd VenturePilot-AI
cp .env.example .env          # Windows: copy .env.example .env
# open .env and set OPENAI_API_KEY and/or GROQ_API_KEY
```

**2. Start the backend** — Windows (PowerShell)
```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1        # if blocked: Set-ExecutionPolicy -Scope Process Bypass
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Mac / Linux
```bash
cd backend && python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
**3. Open** http://localhost:8000 → **Start Strategy Analysis**. API docs: http://localhost:8000/docs

> The backend also serves the `frontend/` folder locally. If you open `frontend/index.html` with VS Code Live Server instead, keep the backend running — the page talks to `http://localhost:8000` automatically.

## 🔑 Environment Variables
| Variable | Required | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | one of the two | OpenAI (GPT) |
| `GROQ_API_KEY` | one of the two | Groq (Llama) — free tier available |
| `OPENAI_MODEL`, `GROQ_MODEL` | optional | Leave empty: a working model is picked automatically |
| `TAVILY_API_KEY` | optional | Better live web research (Wikipedia is used otherwise) |
| `FIREBASE_SERVICE_ACCOUNT` | production | Base64 service-account JSON → enables Firestore + Firebase Auth |
| `SECRET_KEY` | production | Signing key for local-mode tokens |
| `MAX_ANALYSES_PER_DAY` | optional | Per-user daily limit (default `10`) |

Never commit `.env` or service-account files (already in `.gitignore`).

## ☁️ Deployment
Deploy `backend/` and `frontend/` as two Vercel projects, with Firebase for sign-in and data.
Full step-by-step guide (Firebase, Vercel, GitHub About/topics): **[docs/DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md)**.

## 🧪 Testing
```bash
cd backend && pytest -q tests
```
Covers the full flow (create → 7 agents → approval → PDF → chat), the LangGraph interrupt pipeline, the OpenAI/Groq client (model auto-detection, fallback, no key leaks), the Firestore adapter, Firebase-token auth, user isolation and daily limits. CI runs on every push.

## 🔌 API
| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/analyze` | Create a project `{idea, provider?, web_research?}` |
| `POST` | `/api/sessions/{id}/step` | Run the next agent (repeat until `awaiting_approval`) |
| `POST` | `/api/sessions/{id}/decision` | Human approval `{approved, feedback}` |
| `GET` | `/api/sessions/{id}/report.pdf` | PDF export (after approval) |
| `POST` | `/api/sessions/{id}/chat` | Follow-up Q&A with session memory |
| `POST` | `/api/sessions/{id}/roadmap` | 12-month execution roadmap |
| `POST` | `/api/tools/names` | Startup name ideas |
| `GET` | `/api/compare?ids=a&ids=b` | Compare projects |
| `GET` | `/api/dashboard` | KPI cards + recent reports |
| `GET` | `/api/health` | Status, configured models, auth mode |

## 📁 Project Structure
```
VenturePilot-AI/
├── backend/
│   ├── app/              FastAPI app: agents, graph, engine, llm, research, rag, pdf, stores, auth
│   ├── kb/               RAG knowledge base (markdown)
│   ├── tests/            pytest suite
│   ├── api/index.py      Vercel serverless entry
│   ├── vercel.json  firestore.rules  firestore.indexes.json  requirements.txt
├── frontend/             index.html, styles.css, app.js, config.js, firebase-*.js, assets/
├── docs/                 DEPLOYMENT_GUIDE.md, architecture, presentation, screenshots
├── .github/workflows/    CI (tests)
├── .env.example  .gitignore  LICENSE  README.md
```

## ❓ Troubleshooting
| Problem | Fix |
|---|---|
| "No AI provider is configured" | Add `OPENAI_API_KEY` or `GROQ_API_KEY` to `.env`, then restart the backend. |
| `pip` says *Requires-Python >=3.11* | Old Python. Install Python 3.12 and recreate the venv. |
| PowerShell blocks `Activate.ps1` | `Set-ExecutionPolicy -Scope Process Bypass` |
| Dashboard shows `0` and "Guest" with Live Server | Start the backend; Live Server only serves the files. |
| Logs show `HTTP 404` / `429` from a provider | 404: the app auto-detects a working model. 429/quota: check billing or use the other provider's key. |
| An agent fails or times out | Press **Retry** on the AI Agents page. |
| `401 Please sign in` in production | Add your frontend domain in Firebase → Authentication → Settings → Authorized domains. |

## 📄 License · 👩‍💻 Author
Released under the **MIT License**. Built by **Anushay Ayat** — AI & Data Science student.

[![GitHub](https://img.shields.io/badge/GitHub-scientistayat--engineer-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/scientistayat-engineer)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/YOUR-LINKEDIN)

<div align="center">

### ⭐ If this project helped you, please give it a star!

</div>
