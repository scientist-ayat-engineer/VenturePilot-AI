"""Startup knowledge base retrieval. Uses ChromaDB when installed, else a simple keyword scorer."""
import logging
import re

from .config import BASE_DIR, KB_DIR

log = logging.getLogger("venturepilot.rag")
_docs: list[tuple[str, str]] = []
_collection = None


def _load():
    global _docs, _collection
    if _docs:
        return
    for f in sorted(KB_DIR.glob("*.md")):
        for i, chunk in enumerate(re.split(r"\n(?=## )", f.read_text(encoding="utf-8"))):
            if chunk.strip():
                _docs.append((f"{f.stem}-{i}", chunk.strip()))
    try:
        import chromadb
        client = chromadb.PersistentClient(path=str(BASE_DIR / "chroma_db"))
        _collection = client.get_or_create_collection("startup_kb")
        if _collection.count() == 0:
            _collection.add(ids=[d[0] for d in _docs], documents=[d[1] for d in _docs])
        log.info("RAG: ChromaDB ready with %d chunks", len(_docs))
    except Exception as e:  # chromadb missing or model download blocked
        _collection = None
        log.info("RAG: using keyword fallback (%s)", type(e).__name__)


def retrieve(query: str, k: int = 2) -> str:
    _load()
    if not _docs:
        return ""
    if _collection is not None:
        try:
            res = _collection.query(query_texts=[query], n_results=min(k, len(_docs)))
            return "\n\n".join(res["documents"][0])
        except Exception as e:
            log.warning("Chroma query failed, falling back: %s", e)
    words = set(re.findall(r"[a-z]{4,}", query.lower()))
    scored = sorted(_docs, key=lambda d: -len(words & set(re.findall(r"[a-z]{4,}", d[1].lower()))))
    return "\n\n".join(d[1] for d in scored[:k])
