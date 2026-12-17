"""LLM client for OpenAI and Groq: structured (Pydantic-validated) output, retries, provider fallback and
automatic model discovery (if a configured model name is retired, the provider's model list is queried)."""
import json
import logging
import os
import re
import time

import httpx
from pydantic import BaseModel, ValidationError

from . import config

log = logging.getLogger("venturepilot.llm")
OPENAI_URL = "https://api.openai.com/v1"
GROQ_URL = "https://api.groq.com/openai/v1"
_discovered: dict[str, str] = {}
_bad_until: dict[str, float] = {}   # providers with no credits / bad key are skipped for a while
_mock = None  # (fill, chat_answer) - registered by the test-suite only


class LLMError(Exception):
    pass


def register_mock(fill, chat_answer):
    """Used by tests to run the whole pipeline without calling a real model."""
    global _mock
    _mock = (fill, chat_answer)


def _extract_json(text: str) -> str:
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    start, end = text.find("{"), text.rfind("}")
    return text[start:end + 1] if start != -1 else text


def _describe(e: Exception) -> str:
    """Short, key-free description of an error (never includes request URLs or headers)."""
    if isinstance(e, httpx.HTTPStatusError):
        try:
            body = e.response.json().get("error", {})
            body = body.get("message", "") if isinstance(body, dict) else str(body)
        except Exception:
            body = e.response.text[:160]
        return f"HTTP {e.response.status_code}: {str(body)[:200]}"
    return type(e).__name__


def _compact(schema: dict):
    """Drop 'title' keys from a JSON schema to save prompt tokens."""
    if isinstance(schema, dict):
        return {k: _compact(v) for k, v in schema.items() if k != "title"}
    if isinstance(schema, list):
        return [_compact(v) for v in schema]
    return schema


def _retry_after(e: httpx.HTTPStatusError):
    """Seconds the provider asks us to wait ('Please try again in 7.3s' / '1m3.5s' / 450ms / Retry-After header)."""
    m = re.search(r"try again in (?:(\d+)m)?(\d+(?:\.\d+)?)(ms|s)", e.response.text)
    if m:
        secs = float(m.group(2)) / (1000 if m.group(3) == "ms" else 1)
        return secs + (int(m.group(1)) * 60 if m.group(1) else 0)
    try:
        return float(e.response.headers.get("retry-after"))
    except (TypeError, ValueError):
        return None


def _is_fatal(e: httpx.HTTPStatusError) -> bool:
    """Errors that retrying cannot fix: bad key, or no credits / quota left."""
    t = e.response.text.lower()
    return e.response.status_code in (401, 403) or "no credits" in t or "insufficient_quota" in t or "billing" in t


def _base(provider: str) -> tuple[str, str]:
    return (OPENAI_URL, os.getenv("OPENAI_API_KEY", "")) if provider == "openai" else (GROQ_URL, os.getenv("GROQ_API_KEY", ""))


def _model(provider: str) -> str:
    return _discovered.get(provider) or (config.openai_model() if provider == "openai" else config.groq_model())


def _discover(provider: str) -> str:
    """Ask the provider which models exist and pick the best fast chat model."""
    url, key = _base(provider)
    r = httpx.get(f"{url}/models", headers={"Authorization": f"Bearer {key}"}, timeout=15)
    r.raise_for_status()
    ids = [m["id"] for m in r.json().get("data", [])]
    if provider == "openai":
        for pref in ("gpt-4.1-mini", "gpt-4o-mini", "gpt-4.1", "gpt-4o"):
            if pref in ids:
                best = pref
                break
        else:
            minis = [i for i in ids if re.fullmatch(r"gpt-[\d.]+o?-mini", i)]
            best = max(minis, default=None) or next((i for i in ids if re.fullmatch(r"gpt-[\d.]+o?", i)), None)
    else:
        order = [r"llama-3\.3-70b", r"llama-4-maverick", r"kimi-k2", r"llama-4-scout", r"llama-3\.1-70b", r"gpt-oss-120b", r"llama-3\.1-8b", r"gpt-oss-20b"]

        def score(n):
            if re.search(r"whisper|guard|tts|orpheus|playai|embed|vision|safeguard|compound|allam|distil", n):
                return -1
            for i, pat in enumerate(order):
                if re.search(pat, n):
                    return 100 - i * 5
            return 10 if "llama" in n else 1
        best = max(ids, key=score, default=None)
        best = best if best and score(best) >= 0 else None
    if not best:
        raise LLMError(f"No usable {provider} chat model found for this API key")
    log.info("Using %s model '%s' (auto-detected)", provider, best)
    return best


def _send(provider: str, system: str, user: str, json_mode: bool, timeout: float, model: str) -> str:
    url, key = _base(provider)
    body = {"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    if provider == "groq":
        body["temperature"] = 0.5
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    r = httpx.post(f"{url}/chat/completions", json=body, timeout=timeout, headers={"Authorization": f"Bearer {key}"})
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def _post(provider: str, system: str, user: str, json_mode: bool, timeout: float) -> str:
    try:
        return _send(provider, system, user, json_mode, timeout, _model(provider))
    except httpx.HTTPStatusError as e:
        if json_mode and e.response.status_code == 400 and re.search(r"json|failed_generation", e.response.text.lower()):
            log.warning("%s: JSON mode rejected, retrying without it", provider)
            return _send(provider, system, user, False, timeout, _model(provider))
        if e.response.status_code not in (400, 404) or provider in _discovered:
            raise
        log.warning("%s model '%s' unavailable (%s) - detecting a working model", provider, _model(provider), _describe(e))
        try:
            _discovered[provider] = _discover(provider)
        except Exception as d:
            raise LLMError(f"{provider}: model unavailable and auto-detect failed ({_describe(d)}). Set {provider.upper()}_MODEL in .env") from None
        return _send(provider, system, user, json_mode, timeout, _discovered[provider])


def _chain(primary: str) -> list[str]:
    """Primary provider first, then the other configured provider as an automatic fallback."""
    chain = [primary] + [p for p in config.available_providers() if p not in (primary, "mock")]
    ok = [p for p in chain if _bad_until.get(p, 0) < time.time()]
    return ok or chain


def generate(schema: type[BaseModel], system: str, user: str, provider: str | None = None, idea: str = "") -> BaseModel:
    """Return a validated instance of `schema`. Retries on bad JSON / rate limits and falls back to another provider."""
    provider = provider or config.default_provider()
    if not provider:
        raise LLMError("No AI provider configured. Add OPENAI_API_KEY or GROQ_API_KEY to your .env file.")
    if provider == "mock":
        if _mock is None:
            raise LLMError("The mock provider is only available in the test-suite")
        time.sleep(0.05)
        return _mock[0](schema, idea)
    sys_prompt = (system + "\n\nReturn ONLY one valid JSON object (no markdown) that matches this JSON schema:\n" + json.dumps(_compact(schema.model_json_schema()), separators=(",", ":")))
    deadline = time.time() + config.llm_budget_seconds()
    last = "no attempt"
    for prov in _chain(provider):
        for attempt in range(3):
            left = deadline - time.time()
            if left < 6:
                raise LLMError(f"{schema.__name__}: time budget exhausted ({last})")
            try:
                return schema.model_validate_json(_extract_json(_post(prov, sys_prompt, user, True, min(40, left))))
            except (ValidationError, json.JSONDecodeError, KeyError) as e:
                last = f"{prov}: invalid JSON ({type(e).__name__})"
                log.warning("%s attempt %d: invalid JSON for %s", prov, attempt + 1, schema.__name__)
            except LLMError as e:
                last = f"{prov}: {e}"
                log.warning("%s: %s", prov, e)
                break
            except httpx.HTTPStatusError as e:
                last = f"{prov} {_describe(e)}"
                log.warning("%s attempt %d: %s", prov, attempt + 1, _describe(e))
                if _is_fatal(e):
                    _bad_until[prov] = time.time() + 900   # skip this provider for 15 minutes
                    break
                if e.response.status_code == 429:
                    wait, left = _retry_after(e), deadline - time.time()
                    if wait is not None and wait < left - 8:
                        log.info("%s rate-limited: waiting %.1fs", prov, wait)
                        time.sleep(wait + 0.3)
                        continue
                    break  # cannot wait that long: use the other provider
                time.sleep(1.2)
            except httpx.HTTPError as e:
                last = f"{prov}: network error ({type(e).__name__})"
                log.warning("%s attempt %d: network error %s", prov, attempt + 1, type(e).__name__)
    raise LLMError(f"{schema.__name__} failed on all providers: {last}")


def chat(system: str, user: str, provider: str | None = None, question: str = "") -> str:
    provider = provider or config.default_provider()
    if not provider:
        raise LLMError("No AI provider configured. Add OPENAI_API_KEY or GROQ_API_KEY to your .env file.")
    if provider == "mock":
        if _mock is None:
            raise LLMError("The mock provider is only available in the test-suite")
        return _mock[1](question or user)
    last = "no provider"
    for prov in _chain(provider):
        try:
            return _post(prov, system, user, False, 40).strip()
        except (httpx.HTTPError, LLMError) as e:
            last = f"{prov}: {_describe(e) if isinstance(e, httpx.HTTPError) else e}"
    raise LLMError(last)