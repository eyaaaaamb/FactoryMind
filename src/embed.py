"""Turns text into vectors (numbers) with the embedding model.

Run directly (python src/embed.py) to embed every chunk and save vectors.npy.
Imported by other files for load_chunks() and embed_texts().
"""
import json
from functools import lru_cache
from pathlib import Path

import numpy as np

import config  # imported first: it sets offline mode before the model library loads


def load_chunks(path: str | Path) -> list[dict]:
    """Read chunks.jsonl (one JSON object per line) into a list of dicts."""
    chunks = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            chunks.append(json.loads(line))
    return chunks


@lru_cache(maxsize=1)
def get_model():
    """Load the embedding model once, on first use.

    lru_cache remembers the result, so later calls reuse the same model.
    Loading here (not at import) means build_db.py can import load_chunks
    without paying for a model it does not need.
    """
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(config.EMBED_MODEL)


def embed_texts(texts: list[str]) -> np.ndarray:
    """Return one vector per text: an array of shape (len(texts), 384)."""
    return get_model().encode(texts)


if __name__ == "__main__":
    chunks = load_chunks(config.CHUNKS_PATH)
    vectors = embed_texts([c["text"] for c in chunks])
    np.save(config.VECTORS_PATH, vectors)  # row i of vectors = chunk i
    print("saved", vectors.shape)