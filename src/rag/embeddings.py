from sentence_transformers import SentenceTransformer

def load_embedder(name):
    return SentenceTransformer(name)
