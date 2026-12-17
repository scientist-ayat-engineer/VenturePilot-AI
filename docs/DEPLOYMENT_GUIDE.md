# Deployment guide — GitHub → Firebase → Vercel

The project is two deployable parts: **`backend/`** (FastAPI API) and **`frontend/`** (static website), both on **Vercel**.
**Firebase** provides sign-in (Google + Email) and the database (Firestore).

## 1. Publish on GitHub
1. GitHub → **New repository** → name `VenturePilot-AI`, **Public**. Do **not** add README / .gitignore / license (they already exist).
2. In the project folder:
```bash
git init
git add .
git status            # check: no .env, no service-account .json, no .venv in the list
git commit -m "feat: VenturePilot AI - multi-agent startup strategy advisor"
git branch -M main
git remote add origin https://github.com/scientistayat-engineer/VenturePilot-AI.git
git push -u origin main
```
3. Repo page → **About ⚙**
   - **Description:** `🚀 AI Startup Strategy Advisor — a multi-agent LangGraph system (7 AI agents) that turns a startup idea into market research, competitor analysis, financial forecast, SWOT, Business Model Canvas & an investor pitch, with human approval and PDF export. FastAPI • OpenAI • Groq • Firebase • Vercel`
   - **Topics:** `ai` `ai-agents` `multi-agent` `langgraph` `llm` `generative-ai` `openai` `groq` `fastapi` `python` `pydantic` `rag` `firebase` `firestore` `vercel` `startup` `business-plan` `pitch-deck` `capstone-project`
   - **Website:** your frontend Vercel URL (after step 5). Settings → Social preview: upload `docs/social-preview.png`.
4. Pin the repo on your profile and create a release `v1.0.0`.

## 2. Firebase (≈10 minutes)
1. https://console.firebase.google.com → **Add project**.
2. **Build → Authentication → Sign-in method:** enable **Email/Password** and **Google**.
3. **Build → Firestore Database → Create database** (production mode, nearest region).
   - **Rules** tab → paste `backend/firestore.rules` → Publish (blocks all direct browser access).
   - **Indexes** tab → add two composite indexes on collection `sessions`: (`user_id` ↑, `created` ↓) and (`user_id` ↑, `created` ↑). If you skip this, the first request returns an error containing a link — click it to create the index.
4. **Project settings → General → Your apps → Web (</>)** → register → copy the config into **`frontend/firebase-config.js`** (public values, safe to commit).
5. **Project settings → Service accounts → Generate new private key** → a JSON downloads (**never commit it**). Make it one line of base64:
   - Mac/Linux: `base64 -w0 service-account.json` (Mac: `base64 -i service-account.json`)
   - Windows PowerShell: `[Convert]::ToBase64String([IO.File]::ReadAllBytes("service-account.json"))`

## 3. AI keys
- **OpenAI:** https://platform.openai.com/api-keys (needs billing credit).
- **Groq:** https://console.groq.com/keys (free tier). Having both gives automatic fallback.
- Optional **Tavily** (better web research): https://tavily.com

## 4. Deploy the backend (Vercel project #1)
1. https://vercel.com → **Add New → Project** → import the GitHub repo.
2. **Root Directory:** `backend` · Framework preset: **Other**.
3. **Environment Variables:**

| Name | Value |
|---|---|
| `FIREBASE_SERVICE_ACCOUNT` | base64 string from step 2.5 |
| `OPENAI_API_KEY` | your OpenAI key |
| `GROQ_API_KEY` | your Groq key |
| `SECRET_KEY` | any long random text |
| `TAVILY_API_KEY` | optional |
| `MAX_ANALYSES_PER_DAY` | optional (default 10) |

4. Deploy. Open `https://<backend>.vercel.app/api/health` → it must show `"auth_mode":"firebase","store":"firestore"` and your providers.

## 5. Deploy the frontend (Vercel project #2)
1. Edit **`frontend/config.js`**: `window.VP_API_BASE = "https://<backend>.vercel.app";` then commit and push.
2. Vercel → **Add New → Project** → same repo → **Root Directory:** `frontend` · Framework preset: **Other** · no build command. Deploy.
3. Firebase → **Authentication → Settings → Authorized domains → Add domain:** your frontend domain `<frontend>.vercel.app`.
4. Put the frontend URL in the README **Live Demo** link and the GitHub **Website** field.

## 6. Test checklist
- [ ] Open the site → sign-in screen → Google and Email sign-up work.
- [ ] **Start Strategy Analysis** → agents turn green one by one (5–20 s each with a real model).
- [ ] Investor Pitch → **Request changes** with feedback → pitch re-runs → **Approve** → **Download PDF**.
- [ ] Reports → SWOT, Canvas, Roadmap, Chat, Compare · Financial Studio sliders.
- [ ] A second account must not see the first account's projects.
- [ ] Firebase console → Firestore → `sessions` shows the data.

## Troubleshooting
| Problem | Fix |
|---|---|
| `401 Please sign in` | Frontend domain missing in Firebase authorized domains, or `FIREBASE_SERVICE_ACCOUNT` belongs to a different project. |
| Browser CORS / network error | `VP_API_BASE` in `frontend/config.js` is empty or wrong. |
| Function timed out | One agent took >60 s: press **Retry** on the AI Agents page. |
| Firestore "requires an index" | Open the link inside the error once, or add the indexes (step 2.3). |
| `429` / quota errors | OpenAI billing/quota: add credit or rely on the Groq fallback. |
| If a secret is pushed by mistake | **Rotate the key immediately** in the provider console; deleting the commit is not enough. |
