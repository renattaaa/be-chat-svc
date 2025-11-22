# services/llm_client.py
import requests
from config import LLM_BASE_URL, LLM_API_KEY, LLM_MODEL, LLM_TIMEOUT

def ask_llm(question: str, context: str, system_prompt: str = "You are a helpful assistant."):
    prompt = f"You are a document assistant. Use the context below to answer the user's question.\n\nContext:\n{context}\n\nQuestion:\n{question}"
    url = f"{LLM_BASE_URL.rstrip('/')}/chat/completions"
    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 512,
        "temperature": 0.0
    }
    headers = {"Content-Type": "application/json"}
    if LLM_API_KEY:
        headers["Authorization"] = f"Bearer {LLM_API_KEY}"
    resp = requests.post(url, json=payload, headers=headers, timeout=LLM_TIMEOUT)
    resp.raise_for_status()
    data = resp.json()
    # parse response
    if "choices" in data and len(data["choices"]) > 0:
        # common schema: choices[0].message.content
        message = data["choices"][0].get("message", {})
        return message.get("content") or message.get("text") or str(message)
    # fallback
    return data.get("text") or str(data)
