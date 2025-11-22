# db/vector_store.py
import faiss
import numpy as np
import os
import pickle
from config import EMBEDDING_SIZE, FAISS_INDEX_PATH

META_PATH = FAISS_INDEX_PATH + ".meta.pkl"

class FaissStore:
    def __init__(self, dim=EMBEDDING_SIZE, path=FAISS_INDEX_PATH):
        self.dim = dim
        self.path = path
        if os.path.exists(path) and os.path.exists(META_PATH):
            try:
                self.index = faiss.read_index(path)
                with open(META_PATH, "rb") as f:
                    self.meta = pickle.load(f)
                self.next_id = max(self.meta.keys()) + 1 if self.meta else 0
            except Exception:
                # fallback recreate
                self.index = faiss.IndexFlatL2(dim)
                self.meta = {}
                self.next_id = 0
        else:
            self.index = faiss.IndexFlatL2(dim)
            self.meta = {}
            self.next_id = 0

    def add_embeddings(self, doc_id, embeddings, chunks):
        # embeddings: list of list[float], chunks: list[str], same len
        vecs = np.array(embeddings, dtype='float32')
        if vecs.ndim == 1:
            vecs = vecs.reshape(1, -1)
        n = vecs.shape[0]
        # add to index
        self.index.add(vecs)
        # map ids: we will assign incremental ids starting from next_id
        for i in range(n):
            idx = self.next_id + i
            self.meta[int(idx)] = {"doc_id": doc_id, "text": chunks[i]}
        self.next_id += n
        self._persist()

    def search_similar(self, query_embedding, top_k=3):
        q = np.array([query_embedding], dtype='float32')
        D, I = self.index.search(q, top_k)
        results = []
        for dist, idx in zip(D[0], I[0]):
            if int(idx) == -1:
                continue
            m = self.meta.get(int(idx), {})
            results.append({"score": float(dist), "doc_id": m.get("doc_id"), "text": m.get("text")})
        return results

    def _persist(self):
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        faiss.write_index(self.index, self.path)
        with open(META_PATH, "wb") as f:
            pickle.dump(self.meta, f)
