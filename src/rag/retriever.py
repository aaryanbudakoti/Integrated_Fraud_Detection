from pathlib import Path
from .embeddings import load_embedder
from .vector_store import SimpleVectorStore

class Retriever:
    def __init__(self, cfg):
        self.model_name = cfg["rag"]["embedding_model"]
        self.store = SimpleVectorStore(Path(cfg["_root"]) / cfg["rag"]["index_dir"])
        self.embedder = None
        self.ready = self.store.load()

    def _ensure_embedder(self):
        if self.embedder is None:
            self.embedder = load_embedder(self.model_name)

    def search(self, query, top_k=5):
        if not self.ready:
            return []
        self._ensure_embedder()
        q = self.embedder.encode([query], convert_to_numpy=True)
        return self.store.search(q, top_k=top_k)
