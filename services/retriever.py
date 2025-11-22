# services/retriever.py
from db.vector_store import FaissStore
from services.embedder import embed_text

_store = FaissStore()

def add_document_embeddings(doc_id: int, chunks: list, embeddings: list):
    _store.add_embeddings(doc_id, embeddings, chunks)

def retrieve_similar(query_text: str, top_k: int = 3):
    q_emb = embed_text(query_text)
    return _store.search_similar(q_emb, top_k=top_k)
