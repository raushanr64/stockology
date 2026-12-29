"""Gyaan ko database mein rakhna aur sawal se milta hissa dhoondhna."""
from functools import lru_cache
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

DB_DIR = str(Path(__file__).parent / "chroma_db")
# Multilingual model: Hindi, Hinglish aur English ke liye
EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


@lru_cache
def embedder():
    return SentenceTransformer(EMBED_MODEL)


@lru_cache
def collection():
    client = chromadb.PersistentClient(path=DB_DIR)
    return client.get_or_create_collection("knowledge", metadata={"hnsw:space": "cosine"})


def embed(texts):
    return embedder().encode(texts, normalize_embeddings=True).tolist()


def search(question, k=4):
    col = collection()
    if col.count() == 0:
        return []
    res = col.query(query_embeddings=embed([question]), n_results=min(k, col.count()))
    return [
        {"text": doc, "source": meta["source"]}
        for doc, meta in zip(res["documents"][0], res["metadatas"][0])
    ]
