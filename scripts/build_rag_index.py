from pathlib import Path
from src.utils.config import load_config
from src.rag.ingestion import read_text_sources
from src.rag.embeddings import load_embedder
from src.rag.vector_store import SimpleVectorStore

def main():
    cfg=load_config()
    root=Path(cfg["_root"])
    source_dir=root/"data/knowledge_base"
    records=read_text_sources(source_dir)
    if not records:
        raise SystemExit("No .txt/.md knowledge sources found.")
    model=load_embedder(cfg["rag"]["embedding_model"])
    embeddings=model.encode([r["text"] for r in records], convert_to_numpy=True, show_progress_bar=True)
    store=SimpleVectorStore(root/cfg["rag"]["index_dir"])
    store.build(embeddings,records)
    print(f"Built RAG index with {len(records)} chunks.")

if __name__=="__main__":
    main()
