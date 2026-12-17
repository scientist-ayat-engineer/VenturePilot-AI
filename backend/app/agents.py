"""The 7 specialised agents. Each one is a LangGraph node that reads the shared state and writes its own section."""
import json
import logging
import operator
import time
from datetime import datetime, timezone
from typing import Annotated, TypedDict

from . import db, llm, rag, research
from .schemas import (BusinessModelOut, CompetitorAnalysis, FinancialAssumptions, IdeaValidation,
                      InvestorPitch, MarketResearch, Strategy)

log = logging.getLogger("venturepilot.agents")

AGENT_META = [
    ("validation", "Idea Validation", "Checking feasibility and potential..."),
    ("market", "Market Research", "Analyzing trends and TAM/SAM/SOM..."),
    ("competitors", "Competitor Analysis", "Studying competitors & finding opportunities..."),
    ("business_model", "Business Model", "Designing revenue model and pricing..."),
    ("financials", "Financial Planning", "Forecasting finances & analyzing ROI..."),
    ("strategy", "Strategy Synthesis", "Building SWOT and Business Model Canvas..."),
    ("pitch", "Investor Pitch", "Creating winning pitch strategy..."),
]
AGENT_KEYS = [k for k, _, _ in AGENT_META]
LABELS = {k: l for k, l, _ in AGENT_META}


class StartupState(TypedDict, total=False):
    """Shared state passed between agents."""
    session_id: str
    idea: str
    provider: str
    use_web: bool
    validation: dict
    market: dict
    competitors: dict
    business_model: dict
    financials: dict
    strategy: dict
    pitch: dict
    approved: bool
    feedback: str
    report: dict
    logs: Annotated[list, operator.add]


    logs: Annotated[list, operator.add]


_SKIP = ("forecast", "sources", "logs")


def _slim(o):
    ...


def _ctx(state, keys) -> str:
    return json.dumps({k: _slim(state[k]) for k in keys if k in state}, separators=(",", ":"), default=str)[:7000]


def _agent(key, schema, system, build_user, post=None, rag_on=False, web_query=None):
    def node(state: StartupState):
        sid = state["session_id"]
        t0 = time.time()
        db.set_agent_progress(sid, key, "running", 45)
        log.info("[%s] %s started", sid, key)
        try:
            sys_prompt = system
            if rag_on:
                kb = rag.retrieve(f"{state['idea']} {key}")
                if kb:
                    sys_prompt += "\n\nStartup knowledge base (use where relevant):\n" + kb
            user = build_user(state)
            sources = []
            if state.get("use_web") and web_query and state.get("provider") != "mock":
                text, sources = research.search(web_query(state))
                if text:
                    user += ("\n\nLIVE WEB RESEARCH (use these facts and real company names where relevant; do not invent "
                             "statistics that contradict them):\n" + text)
            if state.get("feedback") and key == "pitch":
                user += f"\n\nThe founder rejected the previous draft. Rewrite it addressing this feedback:\n{state['feedback']}"
            data = llm.generate(schema, sys_prompt, user, state.get("provider"), idea=state["idea"]).model_dump()
            if sources and "sources" in data:
                data["sources"] = sources
            if post:
                data = post(data)
        except Exception:
            db.set_agent_progress(sid, key, "failed", 0)
            log.exception("[%s] %s failed", sid, key)
            raise
        db.set_agent_progress(sid, key, "done", 100)
        log.info("[%s] %s done in %.1fs", sid, key, time.time() - t0)
        return {key: data, "logs": [f"{LABELS[key]} agent finished in {time.time() - t0:.1f}s"]}
    return node


# ---- numbers are computed in Python, not trusted from the LLM -------------------
def _score(d: dict) -> dict:
    s = {k: max(0, min(100, round(v))) for k, v in d["scores"].items()}
    d["scores"] = s
    pot = (0.30 * s["market_demand"] + 0.25 * s["feasibility"] + 0.20 * s["differentiation"]
           + 0.15 * s["monetization"] + 0.10 * (100 - s["execution_risk"]))
    d["success_potential"] = round(max(0, min(100, pot)))
    d["verdict"] = "Strong" if pot >= 75 else "Promising" if pot >= 60 else "Needs work"
    return d


def _financials(a: dict) -> dict:
    a["initial_customers"] = max(1, round(a["initial_customers"]))
    a["monthly_growth_rate"] = max(0.0, min(1.0, a["monthly_growth_rate"]))
    startup = sum(c["amount"] for c in a["startup_costs"])
    margin = a["price_per_customer_monthly"] - a["variable_cost_per_customer"]
    rows, cust, cum, profit_month, payback, lowest = [], float(a["initial_customers"]), -startup, None, None, -startup
    for m in range(1, 25):
        if m > 1:
            cust *= 1 + a["monthly_growth_rate"]
        revenue = cust * a["price_per_customer_monthly"]
        expenses = a["monthly_fixed_costs"] + cust * a["variable_cost_per_customer"]
        profit = revenue - expenses
        cum += profit
        lowest = min(lowest, cum)
        if profit_month is None and profit >= 0:
            profit_month = m
        if payback is None and cum >= 0:
            payback = m
        rows.append({"month": m, "customers": round(cust), "revenue": round(revenue), "expenses": round(expenses),
                     "profit": round(profit), "cumulative": round(cum)})
    a.update({
        "forecast": rows, "total_startup_cost": round(startup),
        "break_even_customers": round(a["monthly_fixed_costs"] / margin) if margin > 0 else None,
        "break_even_month": profit_month, "payback_month": payback, "funding_needed": round(-lowest),
        "year1_revenue": sum(r["revenue"] for r in rows[:12]),
    })
    return a


SYS = ("You are a senior startup consultant on a multi-agent team advising a real founder. Be specific, realistic and concrete: "
       "use numbers, name real existing companies only when you are confident they exist, and adapt to the founder's country and "
       "market (infer it from the idea; default to a global view). Each list item must be one concrete sentence (12-30 words), "
       "never generic filler. ")

validation = _agent("validation", IdeaValidation,
    SYS + "ROLE: Startup Idea Validation Agent. Understand the idea, identify 3 target audience segments, define the problem statement, "
          "suggest 4 improvements, assess feasibility honestly (scores 0-100; do not inflate), and list 4 real risks with mitigations.",
    lambda s: f"Startup idea: {s['idea']}", post=_score)

market = _agent("market", MarketResearch,
    SYS + "ROLE: Market Research Agent. Estimate market size with transparent reasoning (TAM/SAM/SOM with the assumption behind each), "
          "give the growth rate, 5 current trends, 4 customer needs and 4 opportunities.",
    lambda s: f"Startup idea: {s['idea']}\nValidation so far: {_ctx(s, ['validation'])}", rag_on=True,
    web_query=lambda s: f"{s['idea'][:120]} market size trends")

competitors = _agent("competitors", CompetitorAnalysis,
    SYS + "ROLE: Competitor Analysis Agent. Name 4-5 real direct and indirect competitors (include the status-quo alternative), compare "
          "features, strengths and weaknesses, and give 4 differentiation strategies.",
    lambda s: f"Startup idea: {s['idea']}\nContext: {_ctx(s, ['validation', 'market'])}",
    web_query=lambda s: f"{s['idea'][:120]} competitors alternatives")

business_model = _agent("business_model", BusinessModelOut,
    SYS + "ROLE: Business Model Agent. Recommend a business model, 3-4 revenue streams, 3 pricing tiers priced in the founder's local "
          "currency and realistic for that market, and 4 customer acquisition channels.",
    lambda s: f"Startup idea: {s['idea']}\nContext: {_ctx(s, ['validation', 'market', 'competitors'])}", rag_on=True)

financials = _agent("financials", FinancialAssumptions,
    SYS + "ROLE: Financial Planning Agent. Choose the founder's local currency (ISO code and symbol) and give realistic assumptions in it: "
          "4-6 startup cost items, monthly fixed costs, variable cost and price per customer per month, initial paying customers and a "
          "believable monthly growth rate (usually 8-25%). The system computes the forecast and break-even from your assumptions.",
    lambda s: f"Startup idea: {s['idea']}\nContext: {_ctx(s, ['market', 'business_model'])}", post=_financials, rag_on=True)

strategy = _agent("strategy", Strategy,
    SYS + "ROLE: Strategy Synthesis Agent. Produce a startup SWOT (3 items each) and a complete Business Model Canvas (3-4 items per block), "
          "consistent with all earlier findings.",
    lambda s: f"Startup idea: {s['idea']}\nContext: {_ctx(s, ['validation', 'market', 'competitors', 'business_model', 'financials'])}")

pitch = _agent("pitch", InvestorPitch,
    SYS + "ROLE: Investor Pitch Agent. Write an investor-ready executive summary, value proposition, business strategy, go-to-market plan and "
          "funding recommendation (funding_ask in the founder's local currency, sized to the financial plan), plus a 10-slide pitch deck "
          "outline (title + 2-4 bullets per slide).",
    lambda s: f"Startup idea: {s['idea']}\nFull analysis: {_ctx(s, AGENT_KEYS[:-1])}", rag_on=True)


def finalize(state: StartupState):
    """Runs only after human approval: assembles the final report summary."""
    v, m, f = state["validation"], state["market"], state["financials"]
    pot = v["success_potential"]
    report = {"idea": state["idea"], "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "success_potential": pot, "verdict": v["verdict"], "market_size_usd_billion": m["market_size_usd_billion"],
              "investor_interest": "High" if pot >= 75 else "Medium" if pot >= 60 else "Low",
              "break_even_month": f["break_even_month"], "funding_needed": f["funding_needed"],
              "currency_symbol": f.get("currency_symbol", "$")}
    return {"report": report, "logs": ["Final report generated after human approval"]}


NODES = [("validation", validation), ("market", market), ("competitors", competitors),
         ("business_model", business_model), ("financials", financials), ("strategy", strategy),
         ("pitch", pitch), ("finalize", finalize)]
NODE_FN = dict(NODES)
