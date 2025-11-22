# services/embedder.py
import requests
from config import EMBEDDING_BASE_URL, EMBEDDING_MODEL
from typing import List

def embed_text(text: str):
    payload = {"model": EMBEDDING_MODEL, "input": text}
    resp = requests.post(EMBEDDING_BASE_URL, json=payload, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    # supports {"data":[{"embedding": [...]}, ...]} or {"embedding": [...]}
    if isinstance(data, dict) and "data" in data and isinstance(data["data"], list):
        return data["data"][0]["embedding"]
    if isinstance(data, dict) and "embedding" in data:
        return data["embedding"]
    raise RuntimeError(f"Unexpected embedding response shape: {data}")

def embed_many(texts: List[str]):
    # Try batch if backend supports array input
    try:
        payload = {"model": EMBEDDING_MODEL, "input": texts}
        resp = requests.post(EMBEDDING_BASE_URL, json=payload, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, dict) and "data" in data and isinstance(data["data"], list):
            return [item["embedding"] for item in data["data"]]
        # If response not batch, fallback to single calls
    except Exception:
        # fallback logging omitted for brevity
        pass

    # fallback to per-item call
    embeddings = []
    for t in texts:
        embeddings.append(embed_text(t))
    return embeddings
