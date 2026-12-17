"""Live web research. Order: Tavily (if TAVILY_API_KEY) -> Wikipedia (always available).
Returns (text_for_the_LLM, sources[{title,url}]). Never raises: research is an enhancement, not a dependency."""
import logging
import os

import httpx

log = logging.getLogger("venturepilot.research")


def _tavily(q, n):
    r = httpx.post("https://api.tavily.com/search", timeout=12,
                   json={"api_key": os.getenv("TAVILY_API_KEY"), "query": q, "max_results": n, "search_depth": "basic"})
    r.raise_for_status()
    return [(h["title"], h["url"], h["content"]) for h in r.json().get("results", [])]


def _wiki(q, n):
    r = httpx.get("https://en.wikipedia.org/w/api.php", timeout=10, headers={"User-Agent": "VenturePilotAI/1.0 (https://github.com/scientistayat-engineer/VenturePilot-AI; student project)"},
                  params={"action": "query", "list": "search", "srsearch": q, "format": "json", "srlimit": n})
    r.raise_for_status()
    out = []
    for h in r.json()["query"]["search"]:
        snippet = h["snippet"].replace('<span class="searchmatch">', "").replace("</span>", "").replace("&quot;", '"')
        out.append((h["title"], "https://en.wikipedia.org/wiki/" + h["title"].replace(" ", "_"), snippet))
    return out


_STOP = set("a an the of for to and or in on with that helps help app using via by from into small big new ai powered based platform system tool".split())


def _keywords(text: str, n: int = 7) -> str:
    words = [w for w in "".join(c if c.isalnum() else " " for c in text).split() if w.lower() not in _STOP and len(w) > 2]
    return " ".join(words[:n])


def search(query: str, n: int = 5):
    query = _keywords(query) or query
    providers = ([_tavily] if os.getenv("TAVILY_API_KEY") else []) + [_wiki]
    for fn in providers:
        try:
            hits = fn(query, n)
            if hits:
                text = "\n".join(f"- {t}: {b[:300]} ({u})" for t, u, b in hits)
                return text, [{"title": t[:90], "url": u} for t, u, _ in hits]
        except Exception as e:
            log.info("research provider %s unavailable: %s", fn.__name__, type(e).__name__)
    return "", []