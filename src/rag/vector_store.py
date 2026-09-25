from pathlib import Path
import json
import numpy as np

class SimpleVectorStore:
    """FAISS-backed store with JSON metadata."""
    def __init__(self, index_dir):
        self.index_dir = Path(index_dir)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.index = None
        self.records = []

    def build(self, embeddings, records):
        import faiss
        arr = np.asarray(embeddings, dtype="float32")
        faiss.normalize_L2(arr)
        self.index = faiss.IndexFlatIP(arr.shape[1])
        self.index.add(arr)
        faiss.write_index(self.index, str(self.index_dir / "index.faiss"))
        with open(self.index_dir / "records.json", "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
        self.records = records

    def load(self):
        import faiss
        index_path = self.index_dir / "index.faiss"
        records_path = self.index_dir / "records.json"
        if not index_path.exists() or not records_path.exists():
            return False
        self.index = faiss.read_index(str(index_path))
        self.records = json.loads(records_path.read_text(encoding="utf-8"))
        return True

    def search(self, query_embedding, top_k=5):
        import faiss
        q = np.asarray(query_embedding, dtype="float32").reshape(1, -1)
        faiss.normalize_L2(q)
        scores, ids = self.index.search(q, top_k)
        out = []
        for score, idx in zip(scores[0], ids[0]):
            if idx >= 0:
                record = dict(self.records[idx])
                record["score"] = float(score)
                out.append(record)
        return out
