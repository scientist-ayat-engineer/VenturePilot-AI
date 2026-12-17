"""LLM client: keys stay out of URLs/logs, retired model names are auto-detected, errors never leak secrets."""
import json

import httpx
import pytest

from app import llm
from app.schemas import NameIdeas

NAMES = {"names": [{"name": f"N{i}", "tagline": "t", "rationale": "r"} for i in range(6)]}
KEY = "sk-super-secret-key-123"


def resp(code, payload, url="https://x"):
    return httpx.Response(code, json=payload, request=httpx.Request("POST", url))


def test_openai_retired_model_is_auto_detected(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", KEY)
    monkeypatch.setenv("OPENAI_MODEL", "gpt-3.5-retired")        # stale name from an old .env
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setattr(llm, "_discovered", {})
    calls = []

    def post(url, **kw):
        calls.append((url, kw))
        if kw["json"]["model"] == "gpt-3.5-retired":
            return resp(404, {"error": {"message": "The model gpt-3.5-retired does not exist"}}, url)
        return resp(200, {"choices": [{"message": {"content": json.dumps(NAMES)}}]}, url)

    def get(url, **kw):
        calls.append((url, kw))
        return resp(200, {"data": [{"id": i} for i in ["whisper-1", "gpt-4o", "gpt-4o-mini", "gpt-4.1-mini", "gpt-4o-mini-2024-07-18", "text-embedding-3-small"]]}, url)

    monkeypatch.setattr(llm.httpx, "post", post)
    monkeypatch.setattr(llm.httpx, "get", get)
    out = llm.generate(NameIdeas, "sys", "user", "openai")
    assert len(out.names) == 6 and llm._discovered["openai"] == "gpt-4.1-mini"
    assert calls[-1][1]["json"]["model"] == "gpt-4.1-mini" and calls[-1][1]["json"]["response_format"] == {"type": "json_object"}
    for url, kw in calls:                                         # the key is only ever sent as a bearer header
        assert KEY not in url and kw["headers"]["Authorization"] == f"Bearer {KEY}"


def test_groq_discovery_and_errors_do_not_leak_key(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", KEY)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(llm, "_discovered", {})
    monkeypatch.setattr(llm.httpx, "get", lambda url, **kw: resp(200, {"data": [{"id": "whisper-large-v3"}, {"id": "llama-3.1-8b-instant"}, {"id": "llama-3.3-70b-versatile"}]}, url))
    monkeypatch.setattr(llm.httpx, "post", lambda url, **kw: resp(404, {"error": {"message": "model_not_found"}}, url))
    with pytest.raises(llm.LLMError) as e:
        llm.generate(NameIdeas, "sys", "user", "groq")
    assert KEY not in str(e.value) and llm._discovered["groq"] == "llama-3.3-70b-versatile"


def test_openai_falls_back_to_groq(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", KEY)
    monkeypatch.setenv("GROQ_API_KEY", "gsk-other")
    monkeypatch.setattr(llm, "_discovered", {"openai": "gpt-4o-mini", "groq": "llama-3.3-70b-versatile"})
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)

    def post(url, **kw):
        if "openai.com" in url:
            return resp(429, {"error": {"message": "You exceeded your current quota"}}, url)
        return resp(200, {"choices": [{"message": {"content": json.dumps(NAMES)}}]}, url)

    monkeypatch.setattr(llm.httpx, "post", post)
    assert len(llm.generate(NameIdeas, "sys", "user", "openai").names) == 6


def test_no_provider_configured(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    for k in ("OPENAI_API_KEY", "GROQ_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    with pytest.raises(llm.LLMError):
        llm.generate(NameIdeas, "s", "u", provider="")
